/**
 * 音频录制工具类
 * 用于录制用户语音并转换为WAV格式
 * 支持语音活动检测（VAD）
 */
import { MessagePlugin } from "tdesign-vue-next"
export class AudioRecorder {
  constructor() {
    this.mediaRecorder = null
    this.audioChunks = []
    this.stream = null
    this.isRecording = false
    this.audioContext = null
    this.analyser = null
    this.microphone = null
    this.dataArray = null
    this.silenceStart = null
    this.silenceThreshold = 15 // 进一步降低静音阈值
    this.silenceDuration = 1500 // 减少静音持续时间（毫秒）
    this.minRecordingTime = 500 // 最小录音时间（毫秒）
    this.recordingStartTime = null
    this.vadCheckInterval = null
    this.onSilenceDetected = null
    this.hasDetectedSpeech = false // 是否检测到过语音
    this.speechThreshold = 25 // 语音检测阈值
  }

  /**
   * 初始化录音器
   * @returns {Promise<boolean>} - 初始化是否成功
   */
  async init() {
    try {
      // 请求麦克风权限
      this.stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        }
      })

      // 创建AudioContext用于音频分析
      this.audioContext = new (window.AudioContext || window.webkitAudioContext)()
      this.analyser = this.audioContext.createAnalyser()
      this.microphone = this.audioContext.createMediaStreamSource(this.stream)
      
      // 配置分析器
      this.analyser.fftSize = 512
      this.analyser.smoothingTimeConstant = 0.3
      this.dataArray = new Uint8Array(this.analyser.frequencyBinCount)
      
      // 连接音频节点
      this.microphone.connect(this.analyser)

      // 创建MediaRecorder
      this.mediaRecorder = new MediaRecorder(this.stream, {
        mimeType: 'audio/webm;codecs=opus'
      })

      // 设置事件监听
      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.audioChunks.push(event.data)
        }
      }

      return true
    } catch (error) {
      console.error('初始化录音器失败:', error)
      return false
    }
  }

  /**
   * 开始录音
   * @param {Function} onSilenceCallback - 检测到静音时的回调函数
   * @returns {Promise<boolean>} - 开始录音是否成功
   */
  async startRecording(onSilenceCallback = null) {
    try {
      if (!this.mediaRecorder) {
        const initSuccess = await this.init()
        if (!initSuccess) {
          return false
        }
      }

      if (this.mediaRecorder.state === 'inactive') {
        this.audioChunks = [] // 清空之前的录音数据
        this.mediaRecorder.start()
        this.isRecording = true
        this.recordingStartTime = Date.now()
        this.silenceStart = null
        this.hasDetectedSpeech = false // 重置语音检测状态
        this.onSilenceDetected = onSilenceCallback
        
        // 开始语音活动检测
        this.startVoiceActivityDetection()
        
        console.log('开始录音，启用语音活动检测')
        return true
      }
      return false
    } catch (error) {
      console.error('开始录音失败:', error)
      return false
    }
  }

  /**
   * 开始语音活动检测
   */
  startVoiceActivityDetection() {
    if (!this.analyser) return
    
    this.vadCheckInterval = setInterval(() => {
      this.checkVoiceActivity()
    }, 100) // 每100ms检查一次
  }

  /**
   * 检查语音活动
   */
  checkVoiceActivity() {
    if (!this.analyser || !this.isRecording) return
    
    // 获取音频数据
    this.analyser.getByteFrequencyData(this.dataArray)
    
    // 计算音量（平均值）
    let sum = 0
    for (let i = 0; i < this.dataArray.length; i++) {
      sum += this.dataArray[i]
    }
    const average = sum / this.dataArray.length
    
    const currentTime = Date.now()
    const recordingDuration = currentTime - this.recordingStartTime
    
    // 检测是否有语音活动
    if (average > this.speechThreshold) {
      this.hasDetectedSpeech = true
      console.log(`检测到语音活动，音量: ${average.toFixed(2)}`)
    }
    
    // 输出调试信息（降低频率）
    if (Math.floor(recordingDuration / 500) !== Math.floor((recordingDuration - 100) / 500)) {
      console.log(`音量: ${average.toFixed(2)}, 语音阈值: ${this.speechThreshold}, 静音阈值: ${this.silenceThreshold}, 已检测到语音: ${this.hasDetectedSpeech}`)
    }
    
    // 检查是否超过最小录音时间
    if (recordingDuration < this.minRecordingTime) {
      return
    }
    
    // 检查是否为静音
    if (average < this.silenceThreshold) {
      if (this.silenceStart === null) {
        this.silenceStart = currentTime
        console.log(`检测到静音开始，当前音量: ${average.toFixed(2)}`)
      } else {
        const silenceDuration = currentTime - this.silenceStart
        
        // 只有在检测到过语音后，静音才会触发停止
        if (silenceDuration >= this.silenceDuration && this.hasDetectedSpeech) {
          console.log(`检测到语音后静音持续${silenceDuration}ms，自动停止录音`)
          this.stopVoiceActivityDetection()
          if (this.onSilenceDetected) {
            this.onSilenceDetected()
          }
        } else if (silenceDuration >= this.silenceDuration * 2) {
          // 如果一直没有检测到语音，等待更长时间后也停止
          console.log(`长时间未检测到语音(${silenceDuration}ms)，自动停止录音`)
          this.stopVoiceActivityDetection()
          if (this.onSilenceDetected) {
            this.onSilenceDetected()
          }
        }
      }
    } else {
      // 有声音，重置静音计时
      if (this.silenceStart !== null) {
        console.log(`检测到声音，音量: ${average.toFixed(2)}，重置静音计时`)
        this.silenceStart = null
      }
    }
  }

  /**
   * 停止语音活动检测
   */
  stopVoiceActivityDetection() {
    if (this.vadCheckInterval) {
      clearInterval(this.vadCheckInterval)
      this.vadCheckInterval = null
    }
    this.silenceStart = null
  }

  /**
   * 停止录音
   * @returns {Promise<Blob>} - 返回录音的Blob对象
   */
  async stopRecording() {
    return new Promise((resolve, reject) => {
      if (!this.mediaRecorder || this.mediaRecorder.state === 'inactive') {
        reject(new Error('录音器未启动'))
        return
      }

      // 停止语音活动检测
      this.stopVoiceActivityDetection()

      this.mediaRecorder.onstop = async () => {
        try {
          // 创建音频Blob
          const audioBlob = new Blob(this.audioChunks, { type: 'audio/webm' })
          
          // 转换为WAV格式
          const wavBlob = await this.convertToWav(audioBlob)
          
          this.isRecording = false
          console.log('录音结束，音频大小:', wavBlob.size)
          resolve(wavBlob)
        } catch (error) {
          reject(error)
        }
      }

      this.mediaRecorder.stop()
    })
  }

  /**
   * 将WebM格式转换为WAV格式
   * @param {Blob} webmBlob - WebM格式的音频Blob
   * @returns {Promise<Blob>} - WAV格式的音频Blob
   */
  async convertToWav(webmBlob) {
    try {
      // 创建AudioContext
      const audioContext = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 16000
      })

      // 将Blob转换为ArrayBuffer
      const arrayBuffer = await webmBlob.arrayBuffer()
      
      // 解码音频数据
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer)
      
      // 转换为WAV格式
      const wavBuffer = this.audioBufferToWav(audioBuffer)
      
      return new Blob([wavBuffer], { type: 'audio/wav' })
    } catch (error) {
      console.error('音频格式转换失败:', error)
      // 如果转换失败，返回原始Blob
      return webmBlob
    }
  }

  /**
   * 将AudioBuffer转换为WAV格式的ArrayBuffer
   * @param {AudioBuffer} buffer - AudioBuffer对象
   * @returns {ArrayBuffer} - WAV格式的ArrayBuffer
   */
  audioBufferToWav(buffer) {
    const length = buffer.length
    const sampleRate = buffer.sampleRate
    const arrayBuffer = new ArrayBuffer(44 + length * 2)
    const view = new DataView(arrayBuffer)
    const channels = buffer.numberOfChannels
    const sample = new Float32Array(length)
    
    // 混合多声道为单声道
    if (channels > 1) {
      for (let i = 0; i < length; i++) {
        let sum = 0
        for (let channel = 0; channel < channels; channel++) {
          sum += buffer.getChannelData(channel)[i]
        }
        sample[i] = sum / channels
      }
    } else {
      sample.set(buffer.getChannelData(0))
    }

    // WAV文件头
    const writeString = (offset, string) => {
      for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i))
      }
    }

    writeString(0, 'RIFF')
    view.setUint32(4, 36 + length * 2, true)
    writeString(8, 'WAVE')
    writeString(12, 'fmt ')
    view.setUint32(16, 16, true)
    view.setUint16(20, 1, true)
    view.setUint16(22, 1, true)
    view.setUint32(24, sampleRate, true)
    view.setUint32(28, sampleRate * 2, true)
    view.setUint16(32, 2, true)
    view.setUint16(34, 16, true)
    writeString(36, 'data')
    view.setUint32(40, length * 2, true)

    // 写入音频数据
    let offset = 44
    for (let i = 0; i < length; i++) {
      const s = Math.max(-1, Math.min(1, sample[i]))
      view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true)
      offset += 2
    }

    return arrayBuffer
  }

  /**
   * 清理资源
   */
  cleanup() {
    // 停止语音活动检测
    this.stopVoiceActivityDetection()
    
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop())
      this.stream = null
    }
    if (this.mediaRecorder) {
      this.mediaRecorder = null
    }
    if (this.audioContext) {
      this.audioContext.close()
      this.audioContext = null
    }
    if (this.microphone) {
      this.microphone.disconnect()
      this.microphone = null
    }
    if (this.analyser) {
      this.analyser = null
    }
    
    this.audioChunks = []
    this.isRecording = false
    this.dataArray = null
    this.silenceStart = null
    this.recordingStartTime = null
    this.onSilenceDetected = null
  }

  /**
   * 获取录音状态
   * @returns {boolean} - 是否正在录音
   */
  getRecordingState() {
    return this.isRecording
  }
}