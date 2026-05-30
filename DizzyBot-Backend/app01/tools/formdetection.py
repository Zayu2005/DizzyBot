# This file is used to define the form for user registration.

import re
from django import forms
from django.core.cache import cache
from app01.models import UserInfo
from app01.tools.encrypt import encrypt_password


class UserRegisterModelForm(forms.ModelForm):
    password_confirm = forms.CharField(label='确认密码')

    class Meta:
        model = UserInfo
        fields = ['phone', 'password', 'password_confirm']

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        pattern = r'^1[3-9]\d{9}$'
        if not re.fullmatch(pattern, phone):
            raise forms.ValidationError('手机号码格式错误')

        ret: bool = UserInfo.objects.filter(phone=phone).exists()
        if ret:
            raise forms.ValidationError('手机号码已被注册')

        return phone
    

    def clean_password(self):
        password = self.cleaned_data.get('password')

        pattern = r'^(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*[!@#$%^&*()_+{}\[\]:;<>,.?/~`-]).{8,12}$'
        if not re.fullmatch(pattern, password):
            raise forms.ValidationError('格式错误, 密码必须包含至少一个数字、一个小写字母、一个大写字母和一个特殊符号(如!@#$%^&*等)且长度为8-12位。')

        return encrypt_password(password)
    

    def clean_password_confirm(self):
        password = self.cleaned_data.get('password')
        password_confirm = self.cleaned_data.get('password_confirm')
        password_confirm = encrypt_password(password_confirm)

        if password != password_confirm:
            raise forms.ValidationError('两次输入的密码不一致')
        
        return password_confirm
    
