import request from '@/utils/request.js'

//获得用户的所有pdf
export const getUserPdfUrlService=() =>{
    return request.get('user/warehouse/get_user_pdf_url/')
}
//获得用户的所有word

export const getUserWordUrlService=() =>{
    return request.get('user/warehouse/get_user_word_url/')
}


//删除用户的指定pdf
export const deleteUserPdfUrlService=(pdf_id) =>{
    return request.post('user/delete_user_pdf_file/',{
        pdf_id:pdf_id
    })
}

//删除用户的指定的word
export const deleteUserWordUrlService=(word_id) =>{
    return request.post('user/delete_user_word_file/',{
        word_id:word_id
    })
}
