import oss2
import base64
import io
import os
import uuid
import re
from urllib.parse import quote

class AliyunOSSBase64PDF:
    def __init__(self):
        self.access_key_id = os.getenv('OSS_ACCESS_KEY_ID')
        self.access_key_secret = os.getenv('OSS_ACCESS_KEY_SECRET')
        self.endpoint = os.getenv('OSS_ENDPOINT')  
        self.bucket_name = os.getenv('OSS_BUCKET_NAME')
        self.domain = os.getenv('OSS_DOMAIN')      
        self.doc_dir = 'docs'                      

        self.auth = oss2.Auth(self.access_key_id, self.access_key_secret)
        self.bucket = oss2.Bucket(self.auth, self.endpoint, self.bucket_name)


    def _generate_unique_filename(self, original_ext=".pdf", prefix=None):
        ext = original_ext if original_ext else ".pdf"
        if not ext.startswith('.'):
            ext = '.' + ext
        unique_id = uuid.uuid4().hex
        prefix = f"{prefix}_" if prefix else ""
        return f"{prefix}{unique_id}{ext}"

    def _ascii_fallback_name(self, filename, ext):
        base = os.path.basename(filename)
        name, _ = os.path.splitext(base)
        safe = re.sub(r'[^A-Za-z0-9._-]', '_', name) or 'file'
        if not ext.startswith('.'):
            ext = '.' + ext
        if not safe.lower().endswith(ext.lower()):
            safe = safe + ext
        return safe

    def _build_content_disposition(self, original_filename, ext):
        if not original_filename:
            return None
        fallback = self._ascii_fallback_name(original_filename, ext)
        utf8_encoded = quote(os.path.basename(original_filename))  # UTF-8 -> %xx
        return f'attachment; filename="{fallback}"; filename*=UTF-8\'\'{utf8_encoded}'

    def _parse_data_uri(self, base64_data):
        hinted_ext = None
        pure_b64 = base64_data
        if ';base64,' in base64_data:
            prefix, data = base64_data.split(';base64,', 1)
            pure_b64 = data
            if prefix.startswith('data:'):
                ct = prefix[5:]
                if ct.strip().lower().startswith('application/pdf'):
                    hinted_ext = 'pdf'
        return pure_b64, hinted_ext


    def decode_base64_to_pdf(self, base64_data):
        try:
            pure_b64, hinted_ext = self._parse_data_uri(base64_data)
            try:
                file_bytes = base64.b64decode(pure_b64)
            except Exception as e:
                return None, None, None, f"Base64 解码失败: {str(e)}"

            if not file_bytes or len(file_bytes) < 5:
                return None, None, None, "无效的 PDF 数据"

            if not file_bytes[:5] == b'%PDF-':

                pass

            ext = '.' + (hinted_ext or 'pdf')
            content_type = 'application/pdf'
            return file_bytes, ext, content_type, None

        except Exception as e:
            return None, None, None, f"Base64 解码异常: {str(e)}"

    def upload_base64_pdf(self, base64_data, folder=None, filename_prefix=None, original_filename=None):

        file_bytes, ext, content_type, error = self.decode_base64_to_pdf(base64_data)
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

            result = self.bucket.put_object(oss_key, io.BytesIO(file_bytes), headers=headers)
            if result.status != 200:
                return {'success': False, 'message': f'PDF 上传失败，状态码: {result.status}'}

            return {
                'success': True,
                'url': self.get_public_url(oss_key),
                'oss_key': oss_key,
                'content_type': content_type,
                'size': len(file_bytes),
            }

        except Exception as e:
            return {'success': False, 'message': f'PDF 上传异常: {str(e)}'}

    def get_public_url(self, oss_key):
        if self.domain:
            return f"https://{self.domain}/{oss_key}"
        else:
            return f"https://{self.bucket_name}.{self.endpoint.split('//')[1]}/{oss_key}"

    def delete_file(self, file_url):
        try:
            if self.domain and f"{self.domain}/" in file_url:
                oss_key = file_url.split(f"{self.domain}/", 1)[-1]
            else:
                host_part = self.endpoint.split('//')[1]
                marker = f"{self.bucket_name}.{host_part}/"
                oss_key = file_url.split(marker, 1)[-1]
            self.bucket.delete_object(oss_key)
            return True
        except Exception as e:
            print(f"文件删除异常: {str(e)}")
            return False


def send_pdf_to_oss():
    local_path = '/home/li/Python/src/Django/my_new_com/app01/reslut_template/result/医患交流信息.pdf'  

    with open(local_path, 'rb') as f:
        file_bytes = f.read()
        base64_data = base64.b64encode(file_bytes).decode('utf-8')  

    oss_client = AliyunOSSBase64PDF()
    resp = oss_client.upload_base64_pdf(
        base64_data=base64_data,
        folder="user_pdf/pdf_docs",
        filename_prefix="report",

    )
    return resp['url']


