
import axios from 'axios'
import { useTokenStore } from '@/stores/token.js'

// 创建带有token验证的axios实例用于特殊请求（blob响应和文件上传）
const createAuthenticatedAxios = (config = {}) => {
  const instance = axios.create({
    baseURL: '/api',
    timeout: 30000,
    ...config
  })

  // 添加请求拦截器，自动添加token
  instance.interceptors.request.use(
    config => {
      const tokenStore = useTokenStore()
      const token = tokenStore.token
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
      return config
    },
    err => {
      return Promise.reject(err)
    }
  )

  return instance
}

/**
 * 调用阿里云TTS接口进行语音合成
 * @param {string} text - 要合成的文本
 * @returns {Promise<Blob>} - 返回音频文件的Blob对象
 */
export const textToSpeechService = async (text) => {
  try {
    // 创建带token验证的axios实例，设置响应类型为blob
    const ttsRequest = createAuthenticatedAxios({ responseType: 'blob' })
    
    const response = await ttsRequest.post('/user/tts/', {
      text: text
    })
    
    // 检查响应是否为音频文件
    if (response.data.type && response.data.type.startsWith('audio/')) {
      return response.data
    } else {
      throw new Error('返回的不是音频文件')
    }
  } catch (error) {
    console.error('TTS请求失败:', error)
    throw error
  }
}

/**
 * 播放TTS生成的音频
 * @param {string} text - 要播放的文本
 * @returns {Promise<HTMLAudioElement>} - 返回Audio元素，可用于控制播放
 */
export const playTTSAudio = async (text) => {
  try {
    const audioBlob = await textToSpeechService(text)
    const audioUrl = URL.createObjectURL(audioBlob)
    
    const audio = new Audio(audioUrl)
    
    // 返回Promise，在音频播放完成后resolve
    return new Promise((resolve, reject) => {
      audio.onended = () => {
        URL.revokeObjectURL(audioUrl) // 清理URL对象
        resolve(audio)
      }
      
      audio.onerror = (error) => {
        URL.revokeObjectURL(audioUrl)
        reject(error)
      }
      
      audio.play().catch(reject)
    })
  } catch (error) {
    console.error('播放TTS音频失败:', error)
    throw error
  }
}

/**
 * 测试TTS服务是否可用
 * @returns {Promise<boolean>} - 服务是否可用
 */
export const testTTSService = async () => {
  try {
    const response = await request.get('/tts/test')
    return response.code === 200
  } catch (error) {
    console.error('TTS服务测试失败:', error)
    return false
  }
}

/**
 * 调用阿里云ASR接口进行语音识别
 * @param {Blob} audioBlob - 音频文件的Blob对象
 * @returns {Promise<string>} - 返回识别的文本
 */
export const speechToTextService = async (audioBlob) => {
  try {
    const formData = new FormData()
    formData.append('audio', audioBlob, 'audio.wav')
    
    // 创建带token验证的axios实例用于文件上传
    const asrRequest = createAuthenticatedAxios()
    
    const response = await asrRequest.post('/user/asr/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    
    if (response.data.success) {
      return response.data.result
    } else {
      throw new Error(response.data.error || '语音识别失败')
    }
  } catch (error) {
    console.error('ASR请求失败:', error)
    throw error
  }
}

/**
 * 测试ASR服务是否可用
 * @returns {Promise<boolean>} - 服务是否可用
 */
export const testASRService = async () => {
  try {
    const response = await request.get('/asr/test')
    return response.code === 200
  } catch (error) {
    console.error('ASR服务测试失败:', error)
    return false
  }
}