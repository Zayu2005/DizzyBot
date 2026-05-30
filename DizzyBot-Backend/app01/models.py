from django.db import models
import uuid
from my_new_com import settings

# Create your models here.

USER_IMAGE_URL = 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/user.png'
ADMIN_IMAGE_URL = 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png'

class UserInfo(models.Model):
    user_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)

    username = models.CharField(max_length=20, default='用户')
    password = models.CharField(max_length=64)
    address = models.CharField(max_length=100, blank=True, null=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    age = models.IntegerField(blank=True, null=True)
    idnumber = models.CharField(max_length=18, blank=True, null=True, unique=True)
    phone = models.CharField(max_length=11, unique=True)
    status = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)



class UserImage(models.Model):
    image_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    user_id = models.ForeignKey(to='UserInfo', to_field='user_id', on_delete=models.CASCADE)
    image_url = models.URLField(
        max_length=512,
        default=USER_IMAGE_URL,
        verbose_name="头像URL"
    )
    status = models.BooleanField(default=False)
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")


class UserTalkAIHistory(models.Model):
    talk_history_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    user_id = models.ForeignKey(to='UserInfo', to_field='user_id', on_delete=models.CASCADE)
    talk_history_records = models.JSONField(verbose_name="对话历史记录", blank=True, null=True)


class UserAllPDFAndHistory(models.Model):
    user_pdf_store_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    user_id = models.ForeignKey(to='UserInfo', to_field='user_id', on_delete=models.CASCADE)
    pdf_file_url = models.URLField(max_length=512, verbose_name="PDF文件URL")
    talk_history_records = models.JSONField(verbose_name="对话历史记录", blank=True, null=True)
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")


class UserWordInfo(models.Model):
    user_word_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    user_id = models.ForeignKey(to='UserInfo', to_field='user_id', on_delete=models.CASCADE)
    word_url = models.URLField(max_length=512, verbose_name="word文件URL")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")


class DoctorInfo(models.Model):
    doctor_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    username = models.CharField(max_length=20, default='医生')
    password = models.CharField(max_length=64)
    age = models.IntegerField(blank=True, null=True)
    phone = models.CharField(max_length=11, unique=True)
    gender = models.CharField(max_length=10, blank=True, null=True)
    registrations = models.IntegerField(default=0)
    status = models.BooleanField(default=False)
    create_time = models.DateTimeField(auto_now_add=True)



class DoctorImage(models.Model):
    image_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    doctor_id = models.ForeignKey(to='DoctorInfo', to_field='doctor_id', on_delete=models.CASCADE)
    image_url = models.URLField(
        max_length=512,
        default=ADMIN_IMAGE_URL,
        verbose_name="头像URL"
    )
    status = models.BooleanField(default=False)
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")



class Blacklist(models.Model):
    expirable_token_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    token = models.CharField(max_length=512, unique=True)
    create_time = models.DateTimeField(auto_now_add=True)  # 添加时间
    


class UserToDoctor(models.Model):
    user_doctor_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, primary_key=True)
    user_id = models.ForeignKey(to='UserInfo', to_field='user_id', on_delete=models.CASCADE)
    doctor_id = models.ForeignKey(to='DoctorInfo', to_field='doctor_id', on_delete=models.CASCADE)
    create_time = models.DateTimeField(auto_now_add=True)  # 添加时间


