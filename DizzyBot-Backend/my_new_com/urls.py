"""
URL configuration for my_new_com project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from app01 import views

urlpatterns = [
    ## user
    path('user/register/', views.user_register),
    path('user/login/', views.user_login),
    path('user/home/get_all_user_info/', views.get_all_user_info),

    path('user/tts/', views.text_to_speech),
    path('user/asr/', views.speech_to_text),

    path('user/user_talk_question_answer/', views.user_talk_question_answer),
    path('user/user_form_question_answer/', views.user_form_question_answer),

    path('user/complete_user_info/', views.complete_user_info),
    path('user/user_submit_talk_question/', views.user_submit_talk_question),
    path('user/user_form_question/', views.user_form_question),
    path('user/warehouse/get_user_pdf_url/', views.get_user_pdf_url),
    path('user/warehouse/get_user_word_url/', views.get_user_word_url),


    path('user/delete_user_pdf_file/', views.delete_user_pdf_file),
    path('user/delete_user_word_file/', views.delete_user_word_file),

    path('user/upload_image/', views.user_upload_image),
    path('user/change_address/', views.change_address),
    path('user/change_age/', views.change_age),

    path('user/ali_llm_talk_to_user/', views.ali_llm_talk_to_user),
    path('user/logout/', views.user_logout),


    ## doctor
    path('doctor/register/', views.doctor_register),            # 医生注册
    path('doctor/login/', views.doctor_login),                  # 医生登录
    path('doctor/complete_doctor_info/', views.complete_doctor_info),       #完善医生信息
    path('doctor/upload_image/', views.doctor_upload_image),        #上传医生头像

    path('doctor/get_all_doctor_info/', views.get_all_doctor_info),     # 获取医生所有信息
    path('doctor/doctor_logout/', views.doctor_logout),     # 医生退出


    ## user_to_doctor
    ## user

    path('user_to_doctor/check_all_doctors_registrations/', views.check_all_doctors_registrations),     # 查看所有医生挂号信息
    path('user_to_doctor/user_submit_registration/', views.user_submit_registration),   # 用户提交挂号信息
    path('user_to_doctor/user_cancel_registration/', views.user_cancel_registration),   # 用户取消挂号信息

    ## doctor
    path('user_to_doctor/doctor_set_registration_number/', views.doctor_set_registration_number),   # 医生设置挂号数量
    path('user_to_doctor/doctor_check_all_have_registrations_users/', views.doctor_check_all_have_registrations_users),   # 医生获取所有已经挂号用户的信息
    path('user_to_doctor/doctor_check_user_pdf_info/', views.doctor_check_user_pdf_info), # 医生查看用户病历信息 -[PDF]
    path('user_to_doctor/doctor_check_user_word_info/', views.doctor_check_user_word_info), # 医生查看用户表格自测信息 -[WORD]
    path('user_to_doctor/doctor_finish_registration/', views.doctor_finish_registration), # 医生结束本次挂号

    

]

