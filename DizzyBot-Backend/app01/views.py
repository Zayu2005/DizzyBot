from app01.tools import formdetection, encrypt, tokenjwt
import json
from django.http import JsonResponse

from app01.models import UserInfo, UserImage, UserTalkAIHistory, UserAllPDFAndHistory, UserWordInfo, Blacklist, DoctorInfo, DoctorImage, UserToDoctor

from app01.core_business.aliyun_speech import tts_synthesize, asr_recognize

import tempfile
from django.http import JsonResponse, HttpResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from app01.core_business.aliyun_speech import tts_synthesize, asr_recognize
from app01.core_business import user_talk_info

from app01.user_word_pdf import make_talk_pdf, make_word_form
from app01.core_business import ali_llm
from app01.oss import oss_send_pdf, oss_send_word, ali_delete_file, ossAli

from datetime import datetime
from app01.core_business import ali_llm

def user_register(request):
    if request.method == 'POST':
            json_data = json.loads(request.body)

            modelform = formdetection.UserRegisterModelForm(data=json_data)

            if not modelform.is_valid():
                error_dirt = {field: error[0] for field, error in modelform.errors.items()}
                send_json = {  
                    'code': 400,
                    'msg': '注册失败',
                    'data': error_dirt,
                    }
                return JsonResponse(data=send_json, status=400)

            user_obj = modelform.save()

            UserImage.objects.create(user_id=user_obj)

            send_json = {  
                'code': 200,
                'msg': '注册成功',
                'data': None,
                }
            return JsonResponse(data=send_json, status=200)



def user_login(request):
    if request.method == 'POST':
        # 接收前端数据
        try:
            data = json.loads(request.body)
            phone = data.get('phone')
            password = data.get('password')
        except json.JSONDecodeError:
            send_json = {  
                'code': 400, 
                'msg': 'json格式错误',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)
        
        # 用户信息查询  
        user_info = UserInfo.objects.filter(phone=phone).first()
        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        # 密码加密验证
        if encrypt.encrypt_password(password) == user_info.password:
            jwt_token = tokenjwt.generate_token(user_info.user_id)

            send_json = {  
                'code': 200, 
                'msg': '登录成功',  
                'data': {
                    'token': jwt_token,
                    'status': user_info.status,
                }
            }
                    
            return JsonResponse(data=send_json, status=200)
        
        # 密码错误
        else:
            send_json = {  
                'code': 401, 
                'msg': '密码错误',  
                'data': None,    
            }
            return JsonResponse(data=send_json, status=401)


def complete_user_info(request):
    if request.method == 'POST':
        # 接收前端数据
        data = json.loads(request.body)
        user_id = request.id
        name = data.get('name')
        age = data.get('age')
        gender = data.get('gender')
        address = data.get('address')
        idnumber = data.get('idnumber')
        print(user_id, name, age, gender, address, idnumber)

        # 更新用户信息

        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        user_obj.username = name
        user_obj.age = age
        user_obj.gender = gender
        user_obj.address = address
        user_obj.idnumber = idnumber
        user_obj.save()


        send_json = {
            'code': 200,
            'msg': '更新成功',
            'data': None,
        }
        return JsonResponse(data=send_json, status=200)



def text_to_speech(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"error": "请求数据不是有效JSON"}, status=400)

    text = (data or {}).get("text", "")
    try:
        audio_bytes, content_type = tts_synthesize(text)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=502)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    tmp.write(audio_bytes)
    tmp.flush(); tmp.close()

    fh = open(tmp.name, "rb")
    resp = FileResponse(fh, content_type=content_type or "audio/wav")
    resp["Content-Disposition"] = 'inline; filename="tts_audio.wav"'
    return resp



def speech_to_text(request):
    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    if "audio" not in request.FILES:
        return JsonResponse({"error": "没有音频文件"}, status=400)

    audio_file = request.FILES["audio"]
    audio_bytes = audio_file.read()

    try:
        result = asr_recognize(audio_bytes)
        return JsonResponse({"success": True, "result": result["text"], "status": result["status"]})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)



def get_all_user_info(request):
    if request.method == 'GET':
        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()
        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        user_image = UserImage.objects.filter(user_id=user_id).first()

        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': {
                'name': user_info.username,
                'age': user_info.age,
                'gender': user_info.gender,
                'address': user_info.address,
                'idnumber': user_info.idnumber,
                'phone': user_info.phone,
                'create_time': user_info.create_time.strftime('%Y-%m-%d'),
                'image_url': user_image.image_url,
            }
        }

        return JsonResponse(data=send_json, status=200)


def user_talk_question_answer(request):
    if request.method == 'GET':
        question = user_talk_info.get_user_talk_info()
        send_json = {
            'code': 200,
            'msg': '获取成功',
            'data': question,
        }
        return JsonResponse(data=send_json, status=200)


def user_form_question_answer(request):
    if request.method == 'GET':
        print("user_form_question")
        question = user_talk_info.get_user_form_info()
        send_json = {
            'code': 200,
            'msg': '获取成功',
            'data': question,
        }

        return JsonResponse(data=send_json, status=200)

        

def user_submit_talk_question(request):
    if request.method == 'POST':
        answer = json.loads(request.body)
        user_id = request.id
        question = user_talk_info.ret_question()
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        summary = ali_llm.ret_pdf_info_describe(question, answer)

        make_talk_pdf.build_pdf_with_outer_frame(question, answer, name=user_info.username, age=user_info.age, gender=user_info.gender, summary=summary)


        history_records = ali_llm.history_of_talk(question, answer)
        pdf_url = oss_send_pdf.send_pdf_to_oss()

        UserAllPDFAndHistory.objects.create(user_id=user_info, pdf_file_url=pdf_url, talk_history_records=history_records)




        send_json = {
            'code': 200,
            'msg': '提交成功',
            'data': None,
        }

        return JsonResponse(data=send_json, status=200)


def user_form_question(request):
    if request.method == 'POST':
        answer = json.loads(request.body)
        user_id = request.id

        user_info = UserInfo.objects.filter(user_id=user_id).first()

        user_name = user_info.username
        time = datetime.now().strftime('%Y-%m-%d')

        trunk = []
        trunk.append(user_name)
        trunk.append(time)

        for value in answer:
            trunk.append(value)

        make_word_form.create_word_form(trunk)

        word_url = oss_send_word.send_word_to_oss()



        UserWordInfo.objects.create(user_id=user_info, word_url=word_url)

        send_json = {
            'code': 200,
            'msg': '提交成功',
            'data': None,
        }

        return JsonResponse(data=send_json, status=200)



        

def get_user_pdf_url(request):
    if request.method == 'GET':
        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()
        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)


        user_pdf_info = UserAllPDFAndHistory.objects.filter(user_id=user_info)
        
        if not user_pdf_info:
            send_json = {  
                'code': 404, 
                'msg': '用户没有提交过任何信息',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        trunk = []
        for info in user_pdf_info:
            trunk.append({
                'pdf_id': info.user_pdf_store_id,
                'pdf_url': info.pdf_file_url,
                'pdf_create_time': info.create_time.strftime('%Y-%m-%d'),
            })
        
        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': trunk,

        }

        return JsonResponse(data=send_json, status=200)


def get_user_word_url(request):
    if request.method == 'GET':
        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()
        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)


        user_word_info = UserWordInfo.objects.filter(user_id=user_info)
        
        if not user_word_info:
            send_json = {  
                'code': 404, 
                'msg': '用户没有提交过任何信息',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        trunk = []
        for info in user_word_info:
            trunk.append({
                'word_id': info.user_word_id,
                'word_url': info.word_url,
                'word_create_time': info.create_time.strftime('%Y-%m-%d'),
            })
        
        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': trunk,
        }

        return JsonResponse(data=send_json, status=200)



def delete_user_pdf_file(request):
    if request.method == 'POST':
        user_id = request.id
        data = json.loads(request.body)
        pdf_id = data.get('pdf_id')
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        user_pdf_info = UserAllPDFAndHistory.objects.filter(user_id=user_info, user_pdf_store_id=pdf_id).first()
        if not user_pdf_info:
            send_json = {  
                'code': 404, 
                'msg': '用户没有提交过任何信息',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        ali_delete_file.delete_oss_object_by_url(user_pdf_info.pdf_file_url)
        user_pdf_info.delete()

        send_json = {  
            'code': 200, 
            'msg': '删除成功',  
            'data': None,
        }

        return JsonResponse(data=send_json, status=200)


def delete_user_word_file(request):
    if request.method == 'POST':
        user_id = request.id
        data = json.loads(request.body)
        word_id = data.get('word_id')
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        


        user_word_info = UserWordInfo.objects.filter(user_id=user_info, user_word_id=word_id).first()
        if not user_word_info:
            send_json = {  
                'code': 404, 
                'msg': '用户没有提交过任何信息',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)


        
        ali_delete_file.delete_oss_object_by_url(user_word_info.word_url)
        user_word_info.delete()

        send_json = {  
            'code': 200, 
            'msg': '删除成功',  
            'data': None,
        }
        return JsonResponse(data=send_json, status=200)

def user_upload_image(request):
    if request.method == 'POST':
        # 接收前端数据
        data = json.loads(request.body)
        image_date = data.get('image')

        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        # 图片上传
        oss_client = ossAli.AliyunOSSBase64(dir='pictures')
        image_obj = oss_client.upload_base64_image(base64_data=image_date, folder="user_pictures/profile_images")
        if not image_obj['success']:
            send_json = {  
                'code': 400, 
                'msg': '上传失败',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=500)
        

        image_url = image_obj.get('original_url')
        # 更新用户头像

        user_image_obj = UserImage.objects.filter(user_id=user_info).first()
        if not user_image_obj.status:
            pass
        else:
            oss_client.delete_image(user_image_obj.image_url)

        user_image_obj.image_url = image_url
        user_image_obj.status = True
        user_image_obj.save()
        

        send_json = {  
            'code': 200, 
            'msg': '上传成功',  
            'data': {
                'image_url': image_url,
            },   
        }
        return JsonResponse(data=send_json, status=200)

def change_address(request):
    if request.method == 'POST':
        # 接收前端数据
        data = json.loads(request.body)
        address = data.get('address')

        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        # 更新用户地址
        user_info.address = address
        user_info.save()

        send_json = {  
            'code': 200, 
            'msg': '更新成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)


def change_age(request):
    if request.method == 'POST':
        # 接收前端数据
        data = json.loads(request.body)
        age = data.get('age')

        user_id = request.id
        user_info = UserInfo.objects.filter(user_id=user_id).first()

        if not user_info:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        # 更新用户年龄
        user_info.age = age
        user_info.save()

        send_json = {  
            'code': 200, 
            'msg': '更新成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)


def user_logout(request):
    if request.method == 'POST':
        user_id = request.id
        token = request.token   

        Blacklist.objects.create(token=token)

        send_json = {  
            'code': 200, 
            'msg': '退出成功',  
            'data': None,   
        }

        return JsonResponse(data=send_json, status=200)

def ali_llm_talk_to_user(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        question = data.get('question')
        talk_id = data.get('talk_id')
        user_id = request.id
        user_obj = UserInfo.objects.filter(user_id=user_id).first()

        trunk = []

        if talk_id:
            talk_ai_obj = UserTalkAIHistory.objects.filter(talk_history_id=talk_id).first()

            for answer in talk_ai_obj.talk_history_records:
                trunk.append(answer)
        
        chat = ali_llm.LangChainChat(session_id="test_session")


        chat_history = {
            'conversation': trunk,
        }

        chat.load_conversation_history(session_id="test_session", history_data=chat_history)
        user_input = question + "回答为什么会这样(用一段话回答)"

        response = chat.run_chat(user_input)


        string_response = ''
        for word_part in response:
            string_response += word_part

        print(string_response)

        trunk.append(
            {"role": "user", "type": "text", "content": f"{question}"}
        )
        trunk.append(
            {"role": "system", "type": "text", "content": f"{string_response}"}
        )
        

        if talk_id:
            UserTalkAIHistory.objects.filter(talk_history_id=talk_id).update(talk_history_records=trunk)
        else:
            user_obj = UserTalkAIHistory.objects.create(user_id=user_obj, talk_history_records=trunk)
            talk_id = user_obj.talk_history_id
        


        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': {
                'talk_id': talk_id,
                'answer': string_response,
            },   
        }

        return JsonResponse(data=send_json, status=200)




# doctor 
def doctor_register(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        phone = data.get('phone')
        password = data.get('password')
        confirm_password = data.get('confirm_password')
        if password != confirm_password:
            send_json = {  
                'code': 400, 
                'msg': '密码不一致',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)



        final_password = encrypt.encrypt_password(password)

        doctor_obj = DoctorInfo.objects.create(phone=phone, password=final_password)
        DoctorImage.objects.create(doctor_id=doctor_obj)

        send_json = {  
            'code': 200, 
            'msg': '注册成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)


def doctor_login(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        phone = data.get('phone')
        password = data.get('password')

        doctor_obj = DoctorInfo.objects.filter(phone=phone).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        if encrypt.encrypt_password(password) != doctor_obj.password:
            send_json = {  
                'code': 400, 
                'msg': '密码错误',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)

        jwt_token = tokenjwt.generate_token(doctor_obj.doctor_id)
        send_json = {  
            'code': 200, 
            'msg': '登录成功',  
            'data': {
                'token': jwt_token,
                'status': doctor_obj.status,
            },  
        }
        return JsonResponse(data=send_json, status=200)



        

def complete_doctor_info(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        doctor_id = request.id
        username = data.get('username')
        age = data.get('age')
        gender = data.get('gender')


        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        doctor_obj.username = username
        doctor_obj.age = age
        doctor_obj.gender = gender
        doctor_obj.status = True
        doctor_obj.save()

        send_json = {  
            'code': 200, 
            'msg': '更新成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)




def doctor_upload_image(request):
    if request.method == 'POST':
        # 接收前端数据
        data = json.loads(request.body)
        image_date = data.get('image')
        doctor_id = request.id
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()

        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        # 图片上传
        oss_client = ossAli.AliyunOSSBase64(dir='pictures')
        image_obj = oss_client.upload_base64_image(base64_data=image_date, folder="doctor_pictures/profile_images")
        if not image_obj['success']:
            send_json = {  
                'code': 400, 
                'msg': '上传失败',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=500)
        
        image_url = image_obj.get('original_url')
        # 更新医生头像
        doctor_image_obj = DoctorImage.objects.filter(doctor_id=doctor_obj).first()
        if not doctor_image_obj.status:
            pass
        else:
            oss_client.delete_image(doctor_image_obj.image_url)


        doctor_image_obj.image_url = image_url
        doctor_image_obj.status = True
        doctor_image_obj.save()



        send_json = {  
            'code': 200, 
            'msg': '上传成功',  
            'data': {
                'image_url': image_url,
            },   
        }
        return JsonResponse(data=send_json, status=200)


def doctor_logout(request):
    if request.method == 'POST':
        doctor_id = request.id
        token = request.token   
        Blacklist.objects.create(token=token)

        send_json = {
            'code': 200,
            'msg': '退出成功',
            'data': None,
        }
        return JsonResponse(data=send_json, status=200)

    
def get_all_doctor_info(request):
    if request.method == 'GET':
        doctor_id = request.id
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        image_obj = DoctorImage.objects.filter(doctor_id=doctor_obj).first()

        doctor_info = {
            'doctor_id': doctor_obj.doctor_id,
            'doctorname': doctor_obj.username,
            'age': doctor_obj.age,
            'gender': doctor_obj.gender,
            'phone': doctor_obj.phone,
            'image_url': image_obj.image_url,
            'create_time': doctor_obj.create_time.strftime('%Y-%m-%d'),
            'registrations': doctor_obj.registrations,
        }

        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': doctor_info,   
        }
        return JsonResponse(data=send_json, status=200)




def set_doctor_registrations(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        doctor_id = request.id
        registrations = data.get('registrations')
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        doctor_obj.registrations = registrations
        doctor_obj.save()

        send_json = {
            'code': 200,
            'msg': '更新成功',
            'data': None,
        }
        return JsonResponse(data=send_json, status=200)



def check_all_doctors_registrations(request):
    if request.method == 'GET':
        doctor_obj = DoctorInfo.objects.all()
        user_id = request.id
        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        doctor_list = []
        for doctor in doctor_obj:
            image_obj = DoctorImage.objects.filter(doctor_id=doctor).first()
            record = UserToDoctor.objects.filter(doctor_id=doctor, user_id=user_obj).exists()

            status = None

            if record:
                status = True
            else:
                status = False

            doctor_list.append({
                'doctor_id': doctor.doctor_id,
                'doctorname': doctor.username,
                'age': doctor.age,
                'gender': doctor.gender,
                'image_url': image_obj.image_url,
                'registrations': doctor.registrations,
                'status': status,
            })

        send_json = {
            'code': 200,
            'msg': '获取成功',
            'data': doctor_list,
        }
        return JsonResponse(data=send_json, status=200)



def user_submit_registration(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = request.id
        doctor_id = data.get('doctor_id')

        user_obj = UserInfo.objects.filter(user_id=user_id).first()


        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '医生不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        if doctor_obj.registrations == 0:
            send_json = {  
                'code': 400, 
                'msg': '挂号满了',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)

        if UserToDoctor.objects.filter(user_id=user_obj, doctor_id=doctor_obj).exists():
            send_json = {  
                'code': 400, 
                'msg': '已挂号',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)

        UserToDoctor.objects.create(user_id=user_obj, doctor_id=doctor_obj)

        doctor_obj.registrations -= 1
        doctor_obj.save()

        send_json = {  
            'code': 200, 
            'msg': '挂号成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)




def user_cancel_registration(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = request.id
        doctor_id = data.get('doctor_id')
        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '医生不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        user_to_doctor_obj = UserToDoctor.objects.filter(user_id=user_obj, doctor_id=doctor_obj).first()

        if not user_to_doctor_obj:
            send_json = {  
                'code': 400, 
                'msg': '未挂号',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)
        
        user_to_doctor_obj.delete()
        

        doctor_obj.registrations += 1
        doctor_obj.save()

        send_json = {  
            'code': 200, 
            'msg': '取消挂号成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)



def doctor_check_all_have_registrations_users(request):
    if request.method == 'GET':
        doctor_id = request.id
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        user_to_doctor_obj = UserToDoctor.objects.filter(doctor_id=doctor_obj)
        user_list = []
        for user in user_to_doctor_obj:
            image_obj = UserImage.objects.filter(user_id=user.user_id).first()
            doctor_user_obj = UserToDoctor.objects.filter(user_id=user.user_id, doctor_id=doctor_obj).first()
            user_list.append({
                'user_id': user.user_id.user_id,
                'username': user.user_id.username,
                'age': user.user_id.age,
                'gender': user.user_id.gender,
                'image_url': image_obj.image_url,
                'create_time': doctor_user_obj.create_time.strftime('%Y-%m-%d'),
            })
            
        send_json = {
            'code': 200,
            'msg': '获取成功',
            'data': user_list,
        }
        return JsonResponse(data=send_json, status=200)


def doctor_set_registration_number(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        doctor_id = request.id
        registrations = data.get('registrations')
        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        doctor_obj.registrations = registrations
        doctor_obj.save()

        send_json = {  
            'code': 200, 
            'msg': '更新成功',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)
    


def doctor_check_user_pdf_info(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        doctor_id = request.id

        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        user_pdf_obj = UserAllPDFAndHistory.objects.filter(user_id=user_obj).order_by('-create_time').first()
        if not user_pdf_obj:
            send_json = {  
                'code': 400, 
                'msg': '无PDF',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)
        
        pdf_info = {
            'pdf_id': user_pdf_obj.user_pdf_store_id,
            'pdf_url': user_pdf_obj.pdf_file_url,
            'create_time': user_pdf_obj.create_time.strftime('%Y-%m-%d'),
        }

        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': pdf_info,   
        }
        return JsonResponse(data=send_json, status=200)
    

def doctor_check_user_word_info(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        doctor_id = request.id

        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)
        
        user_word_obj = UserWordInfo.objects.filter(user_id=user_obj).order_by('-create_time')[0:5]

        word_list = []
        for word in user_word_obj:
            word_list.append({
                'word_id': word.user_word_id,
                'word_url': word.word_url,
                'create_time': word.create_time.strftime('%Y-%m-%d'),
            })
        
        send_json = {  
            'code': 200, 
            'msg': '获取成功',  
            'data': word_list,   
        }

        return JsonResponse(data=send_json, status=200)
        


def doctor_finish_registration(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user_id = data.get('user_id')
        doctor_id = request.id

        user_obj = UserInfo.objects.filter(user_id=user_id).first()
        if not user_obj:
            send_json = {  
                'code': 404, 
                'msg': '用户不存在',  
                'data': None,   
            }

            return JsonResponse(data=send_json, status=404)

        doctor_obj = DoctorInfo.objects.filter(doctor_id=doctor_id).first()
        if not doctor_obj:
            send_json = {  
                'code': 404, 
                'msg': '医生不存在',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=404)

        
        user_to_doctor_obj = UserToDoctor.objects.filter(user_id=user_obj, doctor_id=doctor_obj).first()

        if not user_to_doctor_obj:
            send_json = {  
                'code': 400, 
                'msg': '未挂号',  
                'data': None,   
            }
            return JsonResponse(data=send_json, status=400)
        
        user_to_doctor_obj.delete()


        send_json = {  
            'code': 200, 
            'msg': '病人看病结束',  
            'data': None,   
        }
        return JsonResponse(data=send_json, status=200)
