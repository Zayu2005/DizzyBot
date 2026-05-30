import oss2
import base64
import io
import uuid
import os
from datetime import datetime
import re
from urllib.parse import quote



class AliyunOSSBase64Word:
    """阿里云 OSS Base64 Word 文档存储工具类 (.docx / .doc)"""

    def __init__(self):
        """初始化 OSS 客户端"""
        self.access_key_id = os.getenv('OSS_ACCESS_KEY_ID')
        self.access_key_secret = os.getenv('OSS_ACCESS_KEY_SECRET')
        self.endpoint = os.getenv('OSS_ENDPOINT')  # 例如: https://oss-cn-hangzhou.aliyuncs.com
        self.bucket_name = os.getenv('OSS_BUCKET_NAME')
        self.domain = os.getenv('OSS_DOMAIN')      # 自定义绑定域名(可选)
        self.doc_dir = 'docs'

        self.auth = oss2.Auth(self.access_key_id, self.access_key_secret)
        self.bucket = oss2.Bucket(self.auth, self.endpoint, self.bucket_name)

    # ---------------- 内部工具 ----------------
    def _ascii_fallback_name(self, filename, ext):
        base = os.path.basename(filename)
        name, _ = os.path.splitext(base)
        safe = re.sub(r'[^A-Za-z0-9._-]', '_', name) or 'file'
        # 统一扩展名
        if not ext.startswith('.'):
            ext = '.' + ext
        if not safe.lower().endswith(ext.lower()):
            safe = safe + ext
        return safe

    def _build_content_disposition(self, original_filename, ext):
        """RFC 5987 写法：ASCII 回退 + UTF-8 百分号编码"""
        if not original_filename:
            return None
        fallback = self._ascii_fallback_name(original_filename, ext)
        utf8_encoded = quote(os.path.basename(original_filename))  # UTF-8 -> %xx
        # 仅 ASCII，避免 latin-1 编码错误
        return f'attachment; filename="{fallback}"; filename*=UTF-8\'\'{utf8_encoded}'


    def _generate_unique_filename(self, original_ext=".docx", prefix=None):
        """生成唯一文件名"""
        ext = original_ext if original_ext else ".docx"
        unique_id = uuid.uuid4().hex
        prefix = f"{prefix}_" if prefix else ""
        return f"{prefix}{unique_id}{ext}"

    def _detect_word_format(self, file_bytes, hinted_ext=None, hinted_ct=None):
        """
        根据魔数或 hint 推断扩展名与 Content-Type
        Returns: (ext, content_type)
        """
        # 如果 data URI 已经给到明确类型，直接使用
        if hinted_ct:
            if 'officedocument.wordprocessingml.document' in hinted_ct or (hinted_ext and hinted_ext.lower() == 'docx'):
                return ('.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            if 'msword' in hinted_ct or (hinted_ext and hinted_ext.lower() == 'doc'):
                return ('.doc', 'application/msword')

        # 根据魔数判断
        if file_bytes.startswith(b'PK\x03\x04'):
            # ZIP 容器 -> .docx
            return ('.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        if file_bytes.startswith(b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'):
            # 复合文档格式 (OLE) -> .doc
            return ('.doc', 'application/msword')

        # 默认按 docx 处理
        return ('.docx', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')

    def _parse_data_uri(self, base64_data):
        """
        解析 data URI 前缀，提取 hinted_ext / hinted_content_type 与纯 base64 数据
        Returns: (pure_b64, hinted_ext, hinted_content_type)
        """
        hinted_ext = None
        hinted_ct = None
        pure_b64 = base64_data

        if ';base64,' in base64_data:
            prefix, data = base64_data.split(';base64,', 1)
            pure_b64 = data
            # 形如: data:application/vnd.openxmlformats-officedocument.wordprocessingml.document
            if prefix.startswith('data:'):
                hinted_ct = prefix[5:]
                if '/' in hinted_ct:
                    subtype = hinted_ct.split('/')[-1].lower()
                    if subtype.endswith('document'):
                        hinted_ext = 'docx'
                    elif subtype == 'msword':
                        hinted_ext = 'doc'

        return pure_b64, hinted_ext, hinted_ct

    # ---------------- Base64 解码 ----------------
    def decode_base64_to_word(self, base64_data):
        """
        将 Base64 数据解码为 Word 文档二进制
        Returns:
            tuple: (file_bytes, file_ext, content_type, error_message)
        """
        try:
            pure_b64, hinted_ext, hinted_ct = self._parse_data_uri(base64_data)

            try:
                file_bytes = base64.b64decode(pure_b64)
            except Exception as e:
                return None, None, None, f"Base64 解码失败: {str(e)}"

            if not file_bytes or len(file_bytes) < 4:
                return None, None, None, "无效的文档数据"

            ext, content_type = self._detect_word_format(file_bytes, hinted_ext, hinted_ct)
            return file_bytes, ext, content_type, None

        except Exception as e:
            return None, None, None, f"Base64 解码异常: {str(e)}"

    # ---------------- 上传 ----------------
    def upload_base64_word(self, base64_data, folder=None, filename_prefix=None, original_filename=None):
        """
        上传 Base64 编码的 Word 文档到 OSS

        Args:
            base64_data (str): Base64 编码的文档（可包含 data URI 前缀）
            folder (str): OSS 上的文件夹，如 "project_x/reports"
            filename_prefix (str): 可选的文件名前缀
            original_filename (str): 用于 Content-Disposition的原始文件名(可选)

        Returns:
            dict: {success, url, oss_key, content_type, size, message}
        """
        file_bytes, ext, content_type, error = self.decode_base64_to_word(base64_data)
        if error:
            return {'success': False, 'message': error}

        try:
            folder_path = f"{self.doc_dir}/{folder}" if folder else self.doc_dir
            filename = self._generate_unique_filename(ext, filename_prefix)
            oss_key = f"{folder_path}/{filename}"

            headers = {'Content-Type': content_type}
            if original_filename:
                cd = self._build_content_disposition(original_filename, ext)
                if cd:
                    headers['Content-Disposition'] = cd


            # 上传
            result = self.bucket.put_object(oss_key, io.BytesIO(file_bytes), headers=headers)
            if result.status != 200:
                return {'success': False, 'message': f'文档上传失败，状态码: {result.status}'}

            return {
                'success': True,
                'url': self.get_public_url(oss_key),
                'oss_key': oss_key,
                'content_type': content_type,
                'size': len(file_bytes),
            }
        except Exception as e:
            return {'success': False, 'message': f'文档上传异常: {str(e)}'}

    # ---------------- URL & 删除 ----------------
    def get_public_url(self, oss_key):
        """生成 OSS 对象的公共访问 URL"""
        if self.domain:
            return f"https://{self.domain}/{oss_key}"
        else:
            # https://<bucket>.<region-endpoint-host>/<key>
            return f"https://{self.bucket_name}.{self.endpoint.split('//')[1]}/{oss_key}"

    def delete_file(self, file_url):
        """根据 URL 删除对象"""
        try:
            # 兼容绑定域名与默认域名两种情况
            if self.domain and f"{self.domain}/" in file_url:
                oss_key = file_url.split(f"{self.domain}/", 1)[-1]
            else:
                # 例如: https://<bucket>.<endpoint-host>/<key>
                host_part = self.endpoint.split('//')[1]
                marker = f"{self.bucket_name}.{host_part}/"
                oss_key = file_url.split(marker, 1)[-1]
            self.bucket.delete_object(oss_key)
            return True
        except Exception as e:
            print(f"文件删除异常: {str(e)}")
            return False

def send_word_to_oss():
    local_path = '/home/li/Python/src/Django/my_new_com/app01/reslut_template/result/头痛日记.docx'  
    with open(local_path, 'rb') as f:
        file_bytes = f.read()
        base64_data = base64.b64encode(file_bytes).decode('utf-8')  

    oss_client = AliyunOSSBase64Word()
    resp = oss_client.upload_base64_word(
        base64_data=base64_data,
        folder="user_forms_word/word_docs",
        filename_prefix="report",
        original_filename=f"{uuid.uuid4()}.docx"
    )

    return resp['url']




