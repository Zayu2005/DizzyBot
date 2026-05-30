import request from '@/utils/request.js'

//管理员登录接口
export const adminLoginService=(data) =>{
    return request.post('/doctor/login/',{
        phone:data.phone,
        password:data.password
    })
}
//医生更新自己的挂号数量
export const updateDoctorRegistrationNumService=(num)=>{
    return request.post('/user_to_doctor/doctor_set_registration_number/',{
            registrations:num,
    })
}

//管理员获取个人信息
export const getAdminInfoService=()=>{
    return request.get('/doctor/get_all_doctor_info/')
}

//管理员修改信息接口
export const adminSubmitInfoService=(data)=>{
    return request.post('/doctor/complete_doctor_info/',{
        username:data.username,
        age:data.age,
        gender:data.gender,    
    })
}

// //{
// 	"code": 200,
// 	"msg": "获取成功",
// 	"data": {
// 		"doctor_id": "edd78b28-35fd-4635-8bff-7ea99c997155",
// 		"doctorname": "徐梓欣",
// 		"age": 34,
// 		"gender": "女",
// 		"phone": "18191250150",
// 		"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/pictures/doctor_pictures/profile_images/c0ee397495aa4bf1bb67d2414eba3d80.jpg",
// 		"create_time": "2025-09-18",
// 		"registrations": 8
// 	}
// }

//修改管理员头像接口
export const adminUploadImage=(imageBase64) =>{
    return request.post('/doctor/upload_image/',{
        image:imageBase64
    })
}

//获得所有挂号用户的信息
export const getAllUserRegistrationInfoService=()=>{
    return request.get('/user_to_doctor/doctor_check_all_have_registrations_users/')
}

/**
 * {
	"code": 200,
	"msg": "获取成功",
	"data": [
		{
			"user_id": "7fa155ce-9e8e-44d3-8dce-7b35de800934",
			"username": "张三",
			"age": 100,
			"gender": "女",
			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/pictures/user_pictures/profile_images/48cc7d8db72b47d8905ec4c898fbd6e8.jpg",
			"create_time": "2025-09-19"
		}
	]
}
 */

//获得患者的智能会诊表
export const getPatientPdfFileService=(user_id)=>{
    return request.post('/user_to_doctor/doctor_check_user_pdf_info/',{
        user_id:user_id
    })
}
//获得患者的头痛收集表
export const getPatientWordFileService=(user_id)=>{
    return request.post('/user_to_doctor/doctor_check_user_word_info/',{
        user_id:user_id
    })
}

//结束会诊
export const endConsultationService=(user_id)=>{
    return request.post('/user_to_doctor/doctor_finish_registration/',{
        user_id:user_id
    })
}