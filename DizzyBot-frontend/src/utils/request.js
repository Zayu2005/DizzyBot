
import axios from 'axios';
// 修改为直接使用目标服务器地址
const baseURL = '/api';
const instance = axios.create({baseURL})
import { MessagePlugin } from 'tdesign-vue-next'
import { useTokenStore } from '@/stores/token.js';
import router from '@/router';  

//添加请求拦截器
instance.interceptors.request.use(
    config=>{
        // 获取token的值
        const tokenStore = useTokenStore()
        const token = tokenStore.token
        if(token){
            config.headers.Authorization = `Bearer ${token}`
        }
        return config;
    },
    err=>{
        return Promise.reject(err);
    }
)
//添加响应拦截器
instance.interceptors.response.use(
    result=>{
        if(result.data.code === 200){
            return result.data;
        }
        //操作失败
        //异步操作的状态转换为失败
        return Promise.reject(result.data);
    },
    err=>{
        // 检查err.response是否存在
        if(err.response){
            if(err.response.status === 500){
                MessagePlugin.error('服务器错误，请联系管理员');
            }
            else if(err.response.status === 401){
                const tokenStore = useTokenStore()
                tokenStore.removeToken() 
                MessagePlugin.error('未登录或登录状态已过期，请重新登录');
                router.push('/login')
            }else{
                MessagePlugin.error(err.response.data?.msg || '请求失败');
            }
        } else {
            // 网络错误或其他没有response的错误
            MessagePlugin.error('网络连接失败，请检查网络设置');
        }
        return Promise.reject(err);//异步的状态转化成失败的状态
    }
)

export default instance;