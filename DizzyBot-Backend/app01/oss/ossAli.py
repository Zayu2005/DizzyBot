import oss2
import base64
import io
from PIL import Image
from django.conf import settings
from datetime import datetime
import uuid
import os

class AliyunOSSBase64:
    """阿里云 OSS Base64 图片存储工具类"""
    
    def __init__(self, dir):
        """初始化 OSS 客户端"""
        self.access_key_id = os.getenv('OSS_ACCESS_KEY_ID')
        self.access_key_secret = os.getenv('OSS_ACCESS_KEY_SECRET')
        self.endpoint =os.getenv('OSS_ENDPOINT')
        self.bucket_name = os.getenv('OSS_BUCKET_NAME')
        self.domain = os.getenv('OSS_DOMAIN')
        self.image_dir = dir
        
        self.auth = oss2.Auth(self.access_key_id, self.access_key_secret)
        self.bucket = oss2.Bucket(self.auth, self.endpoint, self.bucket_name)
    
    def _generate_unique_filename(self, original_ext=None, prefix=None):
        """生成唯一文件名"""
        ext = original_ext or '.jpg'
        unique_id = uuid.uuid4().hex
        prefix = f"{prefix}_" if prefix else ""
        return f"{prefix}{unique_id}{ext}"
    
    def _optimize_image(self, image, quality=85):
        """优化图片（压缩、旋转校正）"""
        try:
            # 处理 EXIF 旋转信息
            if hasattr(image, '_getexif'):
                exif = image._getexif()
                if exif:
                    exif = dict(exif.items())
                    orientation = exif.get(0x0112)
                    if orientation == 3:
                        image = image.rotate(180, expand=True)
                    elif orientation == 6:
                        image = image.rotate(270, expand=True)
                    elif orientation == 8:
                        image = image.rotate(90, expand=True)
            
            buffer = io.BytesIO()
            
            if image.format == 'JPEG':
                image.save(buffer, format='JPEG', quality=quality, optimize=True)
            elif image.format == 'PNG':
                image.save(buffer, format='PNG', compress_level=9)
            elif image.format == 'WEBP':
                image.save(buffer, format='WEBP', quality=quality)
            else:
                image = image.convert('RGB')
                image.save(buffer, format='JPEG', quality=quality, optimize=True)
            
            buffer.seek(0)
            return buffer
        
        except Exception as e:
            print(f"图片优化异常: {str(e)}")
            return None
    
    def decode_base64_to_image(self, base64_data):
        """
        将 Base64 数据解码为图片对象
        
        Args:
            base64_data (str): Base64 编码的图片数据
        
        Returns:
            tuple: (image_data, image_format, error_message)
        """
        try:
            # 提取数据前缀和实际数据
            if ';base64,' in base64_data:
                prefix, data = base64_data.split(';base64,')
                # 提取图片格式
                image_format = prefix.split('/')[-1].lower()
                if image_format == 'jpeg':
                    image_format = 'jpg'
            else:
                data = base64_data
                image_format = 'jpg'  # 默认格式
            
            # 解码 Base64 数据
            image_data = base64.b64decode(data)
            
            # 验证图片有效性
            try:
                img = Image.open(io.BytesIO(image_data))
                img.verify()
            except Exception as e:
                return None, None, f"无效的图片数据: {str(e)}"
            
            return image_data, image_format, None
            
        except Exception as e:
            return None, None, f"Base64 解码异常: {str(e)}"
    
    def upload_base64_image(self, base64_data, folder, quality=85, generate_thumbnail=True):
        """
        上传 Base64 格式图片到 OSS
        
        Args:
            base64_data (str): Base64 编码的图片数据
            folder (str): 存储文件夹
            quality (int): 图片质量
            generate_thumbnail (bool): 是否生成缩略图
        
        Returns:
            dict: 包含图片URL和处理结果的字典
        """
        # 解码 Base64 数据
        image_data, image_format, error = self.decode_base64_to_image(base64_data)
        if error:
            return {'success': False, 'message': error}
        
        try:
            # 创建图片对象
            image = Image.open(io.BytesIO(image_data))
            
            # 生成存储路径
            folder_path = f"{self.image_dir}/{folder}" if folder else self.image_dir
            filename = self._generate_unique_filename(f".{image_format}")
            oss_key = f"{folder_path}/{filename}"
            
            # 优化图片
            optimized_buffer = self._optimize_image(image, quality)
            if not optimized_buffer:
                return {'success': False, 'message': '图片优化失败'}
            
            # 上传原图
            result = self.bucket.put_object(oss_key, optimized_buffer)
            if result.status != 200:
                return {'success': False, 'message': f'图片上传失败，状态码: {result.status}'}
            
            # 生成缩略图

            return {
                'success': True,
                'original_url': self.get_public_url(oss_key),
            }
            
        except Exception as e:
            return {'success': False, 'message': f'图片处理异常: {str(e)}'}
    

    def get_public_url(self, oss_key):
        """生成OSS对象的公共访问URL"""
        # 根据你的配置选择合适的URL格式
        if self.domain:
            return f"https://{self.domain}/{oss_key}"
        else:
            # 使用默认的OSS访问格式
            return f"https://{self.bucket_name}.{self.endpoint.split('//')[1]}/{oss_key}"


    def delete_image(self, image_url):
        """删除图片"""
        try:
            oss_key = image_url.split(f"{self.domain}/")[-1]
            self.bucket.delete_object(oss_key)
            
            return True
        except Exception as e:
            print(f"图片删除异常: {str(e)}")
            return False

    
if __name__ == '__main__':
    # 正确读取二进制图片并转换为Base64的方式
    with open('/home/li/DownloadWindows/1111.jpg', 'rb') as fd:
        image_data = fd.read()  # 直接读取二进制数据
        base64_data = base64.b64encode(image_data).decode('utf-8')  # 正确编码为Base64字符串
    
    oss_client = AliyunOSSBase64("nothing")
    image_obj = oss_client.upload_base64_image(
        base64_data=base64_data, 
        folder="test/inuse"
    )

    print(image_obj)

    