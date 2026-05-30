from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from app01.tools import tokenjwt
from app01.models import UserInfo
from app01.models import Blacklist
from app01.models import DoctorInfo


class JWTAuthMiddleware(MiddlewareMixin):
    def process_request(self, request):

        # 判断是否需要中间件拦截
        if request.path in ['/user/login/', '/user/register/', '/user/change_password/', '/doctor/register/', '/doctor/login/'] :
            return None
        
        
        # 自定义中间件逻辑
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header.startswith('Bearer '):
            data_json = {
                'code': 401,
                'msg': '未提供 Token',
                'data': None,
            }

            return JsonResponse(data_json, status=401)

        token = auth_header.split(' ')[1]

        # 验证 token
        payload = tokenjwt.verify_jwt(token)
        if not payload:
            data_json = {
                'code': 401,
                'msg': 'Token 无效或已过期',
                'data': None,
            }
            return JsonResponse(data_json, status=401)
        

        # 检验用户是否存在
        user_exist = UserInfo.objects.filter(user_id=payload.get('id')).exists()
        doctor_exist = DoctorInfo.objects.filter(doctor_id=payload.get('id')).exists()

        if not user_exist and not doctor_exist:
            data_json = {
                'code': 401,
                'msg': '用户不存在',
                'data': None,
            }
            return JsonResponse(data_json, status=401)
        
        # 验证 token 是否在黑名单中
        blacklisted = Blacklist.objects.filter(token=token).exists()
        if  blacklisted:
            data_json = {
                'code': 401,
                'msg': 'Token 已失效, 无法使用',
                'data': None,
            }
            return JsonResponse(data_json, status=401)
        

        request.id = payload.get('id')
        request.token = token
        return None




