import request from '@/utils/request.js'

// 登录服务
export const userLoginService = (loginData) => {
    return request.post('/user/login/',{
        phone: loginData.phone,
        password: loginData.password
    })
}

// 注册服务
export const userRegisterService = (registerData) => {
    return request.post('/user/register/',{
        phone: registerData.phone,
        password: registerData.password,
        password_confirm: registerData.confirm_password,
    })
}

//退出
export const userLogoutService = () => {
    return request.post('/user/logout/')
}