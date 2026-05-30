import request from '@/utils/request.js'


//完善用户信息
export const completeUserInfoService = (data) => {
    return request.post('user/complete_user_info/',{
		name: data.name,
		address: data.address,
		idnumber: data.idnumber,
		age: data.age,
		gender: data.gender
    })
}


//获取用户信息
export const getUserInfoService = () => {
	return request.get('user/home/get_all_user_info/')
}

//修改用户头像
export const updateUserAvatarService = (imageBase64)=>{
	return request.post('user/upload_image/',{
		image:imageBase64
	})
}

//修改用户年龄
export const updateUserAgeService = (age)=>{
	return request.post('user/change_age/',{
		age:age
	})
}
//修改用户地址
export const updateUserAddressService = (address)=>{
	return request.post('user/change_address/',{
		address:address
	})	
}