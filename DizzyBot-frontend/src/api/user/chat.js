import request from '@/utils/request.js'


//获得所有问题——tlak_question接口
export const getQuestionService = () => {
    return request.get('/user/user_talk_question_answer/')
}

//获得form——question接口
export const getFormQuestionService = () =>{
    return request.get('user/user_form_question_answer/')
}

//提交语音问题的答案
export const submitTalkQuestion = (data) => {
    return request.post('/user/user_submit_talk_question/', data)
}

//提交表单问题的答案
export const submitFormQuestion = (data) =>{
	return request.post('/user/user_form_question/', data)
}

//AI交流
export const aiChatLLMService =(data)=>{
    return request.post('user/ali_llm_talk_to_user/',{
        talk_id:data.talk_id,
        question: data.question
    })
}

