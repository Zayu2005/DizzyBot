import request from '@/utils/request.js'



// 查看所有医生的信息
export const getAllDoctorInfoService = () => {
    return request.get('/user_to_doctor/check_all_doctors_registrations/')
}



// {
// 	"code": 200,
// 	"msg": "获取成功",
// 	"data": [
// 		{
// 			"doctor_id": "1af7f910-1cba-461e-8e9d-839285f7695f",
// 			"doctorname": "李芬芬",
// 			"age": 46,
// 			"gender": "女",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png",
// 			"registrations": 0,    //医生的剩余的挂号数量
// 			"status": false   //当前用户是否已经挂该医生的号
// 		},
// 		{
// 			"doctor_id": "7078afb7-e81a-40e6-9e53-f027e31b3171",
// 			"doctorname": "王平",
// 			"age": 36,
// 			"gender": "男",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png",
// 			"registrations": 0,
// 			"status": false
// 		},
// 		{
// 			"doctor_id": "730a483c-8ec1-41f3-af00-d4f2949f3b99",
// 			"doctorname": "李启明",
// 			"age": 59,
// 			"gender": "男",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png",
// 			"registrations": 0,
// 			"status": false
// 		},
// 		{
// 			"doctor_id": "d038288c-4d06-4b6b-85c5-c893bdfd99f1",
// 			"doctorname": "刘华淑",
// 			"age": 42,
// 			"gender": "女",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png",
// 			"registrations": 0,
// 			"status": false
// 		},
// 		{
// 			"doctor_id": "dbe6f2f0-c723-4a1a-930a-f9ad54f2261c",
// 			"doctorname": "龙建国",
// 			"age": 51,
// 			"gender": "男",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png",
// 			"registrations": 0,
// 			"status": false
// 		},
// 		{
// 			"doctor_id": "edd78b28-35fd-4635-8bff-7ea99c997155",
// 			"doctorname": "徐梓欣",
// 			"age": 34,
// 			"gender": "女",
// 			"image_url": "https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/pictures/doctor_pictures/profile_images/c0ee397495aa4bf1bb67d2414eba3d80.jpg",
// 			"registrations": 8,
// 			"status": false
// 		}
// 	]
// }
//提交用户挂号的信息
export const submitRegistrationInfoService = (doctor_id) => {
    return request.post('/user_to_doctor/user_submit_registration/', {
		doctor_id: doctor_id
	})
}

// 用户取消挂号信息
export const cancelRegistrationInfoService = (doctor_id) => {
    return request.post('/user_to_doctor/user_cancel_registration/', {
		doctor_id: doctor_id
	})
}