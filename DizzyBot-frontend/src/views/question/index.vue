<template>
    <div class="question-container">
        <!-- 医疗背景装饰 -->
        <div class="medical-background">
            <!-- 浮动装饰圆点 -->
            <div class="floating-dots">
                <div class="dot dot-1"></div>
                <div class="dot dot-2"></div>
                <div class="dot dot-3"></div>
            </div>
            
            <!-- 装饰粒子 -->
            <div class="particles">
                <div class="particle" v-for="i in 8" :key="i" :class="`particle-${i}`"></div>
            </div>
        </div>

        <!-- 问诊状态指示器 -->
        <div class="consultation-header">
            <!-- 状态圆点指示器 -->
            <div class="status-dots-header">
                <div class="status-dot-item" :class="{ active: isListening, 'dot-green': isListening }">
                    <div class="dot-indicator">
                        <div v-if="isListening" class="mini-recording-dot"></div>
                    </div>
                    <span class="dot-label">{{ isListening ? '正在录音' : '语音回答' }}</span>
                </div>
                <div class="status-dot-item" :class="{ active: isAsking, 'dot-blue': isAsking }">
                    <div class="dot-indicator">
                        <div v-if="isAsking" class="mini-sound-waves">
                            <div class="mini-wave" v-for="i in 3" :key="i"></div>
                        </div>
                    </div>
                    <span class="dot-label">{{ isAsking ? '播报问题' : 'DizzyBot' }}</span>
                </div>
                <div class="status-dot-item" :class="{ active: isProcessing, 'dot-orange': isProcessing }">
                    <div class="dot-indicator">
                        <div v-if="isProcessing" class="mini-spinner"></div>
                    </div>
                    <span class="dot-label">{{ isProcessing ? '识别中' : '智能分析' }}</span>
                </div>
            </div>
            
            <!-- TDesign 进度指示器 -->
            <div class="progress-indicator" v-if="questions.length > 0">
                <t-progress 
                    :percentage="Math.round((currentQuestionIndex / questions.length) * 100)"
                    :stroke-width="8"
                    :status="'active'"
                    color="#4080ff"
                    track-color="rgba(255, 255, 255, 0.3)"
                    :show-info="false"
                    size="medium"
                />
            </div>
        </div>

        <!-- Live2D数字人 -->
        <div class="live2d-container">
            <div class="live2d">
                <Live2d></Live2d>
            </div>
            <!-- 语音波形指示器
            <div class="voice-indicator" v-if="isAsking || isListening">
                <div class="wave-container">
                    <div class="wave" v-for="i in 5" :key="i" :class="`wave-${i}`"></div>
                </div>
            </div> -->
        </div>

        <!-- 问题内容区域 -->
        <div class="question-content">
            <div class="question-display">
                <div class="question-number">问题 {{ currentQuestionIndex + 1 }}</div>
                <div class="question-text">
                    <p v-if="currentQuestion">{{ currentQuestion.question }}</p>
                    <p v-else class="loading-text">正在加载问题...</p>
                </div>
            </div>
            
            <!-- 语音合成等待状态 -->
            <div class="processing-control" v-if="isAsking">
                <div class="processing-indicator">
                    <div class="sound-waves">
                        <div class="wave" v-for="i in 5" :key="i" :class="`wave-${i}`"></div>
                    </div>
                    <span class="processing-text">正在播报问题...</span>
                </div>
                <p class="processing-tip">请耐心等待问题播报完成</p>
            </div>

            <!-- 录音状态显示 -->
            <div class="recording-control" v-if="isListening">
                <div class="recording-indicator">
                    <div class="recording-dot"></div>
                    <span class="recording-text">正在录音中...</span>
                </div>
                <p class="recording-tip">请开始说话，说完后会自动停止录音</p>
            </div>

            <!-- 语音识别等待状态 -->
            <div class="processing-control" v-if="isProcessing">
                <div class="processing-indicator">
                    <div class="loading-spinner">
                        <div class="spinner-ring"></div>
                    </div>
                    <span class="processing-text">正在识别语音...</span>
                </div>
                <p class="processing-tip">正在分析您的回答，请稍候</p>
            </div>
            
            <!-- 状态圆点指示器 -->
            <div class="status-dots">
                <div class="status-dot" :class="{ active: isListening }"></div>
                <div class="status-dot" :class="{ active: isAsking }"></div>
                <div class="status-dot" :class="{ active: isProcessing }"></div>
            </div>
        </div>

        <!-- TDesign 语音权限弹窗 -->
        <t-dialog
            v-model:visible="showPermissionModal"
            header="温馨提示"
            :close-btn="false"
            :close-on-overlay-click="false"
            :close-on-esc-keydown="false"
            width="600px"
            placement="center"
            mode="modal"
            @confirm="handlePermissionAllow"
            @cancel="handlePermissionDeny"
        >
            <div class="permission-dialog-content">
                <p class="permission-text">为了提供更好的问诊体验，我们需要获取您的麦克风权限来进行语音交互。</p>
                <p class="permission-text">请点击"允许"来开始智能问诊。</p>
            </div>
            <template #footer>
                <t-button variant="outline" @click="handlePermissionDeny">拒绝</t-button>
                <t-button theme="primary" @click="handlePermissionAllow">允许</t-button>
            </template>
        </t-dialog>
    </div>
</template>

<script setup>
import { getQuestionService, submitTalkQuestion } from '@/api/user/chat.js'
import { playTTSAudio, speechToTextService } from '@/api/user/tts.js'
import { AudioRecorder } from '@/utils/audioRecorder.js'
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import Live2d from '@/components/login/Live2D.vue'
import { Dialog as TDialog, Button as TButton, Progress as TProgress } from 'tdesign-vue-next'
import { MessagePlugin } from 'tdesign-vue-next'
import '@/assets/style/question.css'
const questions = ref([])
const currentQuestionIndex = ref(0)
const currentQuestion = ref(null)
const userAnswers = ref([])
const router = useRouter()

// 状态管理
const isAsking = ref(false)
const isListening = ref(false)
const isProcessing = ref(false)
const isCompleted = ref(false)
const showPermissionModal = ref(true)

// 语音相关
let audioRecorder = null
let currentAudio = null
let isRecognitionActive = false
let hasRecognitionResult = false

onMounted(async () => {
    await getQuestion()
    await initSpeechAPIs()
    // 锁定页面，防止滚动
    lockPage()
    // 不自动开始，等待用户授权
})

onBeforeUnmount(() => {
    // 清理语音资源
    if (currentAudio) {
        currentAudio.pause()
        currentAudio = null
    }
    if (audioRecorder) {
        audioRecorder.cleanup()
        audioRecorder = null
        isRecognitionActive = false
    }
    // 解锁页面
    unlockPage()
})

// 锁定页面功能
const lockPage = () => {
    // 禁止页面滚动
    document.body.style.overflow = 'hidden'
    document.documentElement.style.overflow = 'hidden'
    
    // 禁止触摸滚动
    document.addEventListener('touchmove', preventScroll, { passive: false })
    
    // 禁止鼠标滚轮
    document.addEventListener('wheel', preventScroll, { passive: false })
    
    // 禁止键盘滚动
    document.addEventListener('keydown', preventKeyScroll, { passive: false })
}

// 解锁页面功能
const unlockPage = () => {
    // 恢复页面滚动
    document.body.style.overflow = ''
    document.documentElement.style.overflow = ''
    
    // 移除事件监听
    document.removeEventListener('touchmove', preventScroll)
    document.removeEventListener('wheel', preventScroll)
    document.removeEventListener('keydown', preventKeyScroll)
}

// 阻止滚动事件
const preventScroll = (e) => {
    e.preventDefault()
    e.stopPropagation()
    return false
}

// 阻止键盘滚动
const preventKeyScroll = (e) => {
    // 阻止空格键、方向键、Page Up/Down、Home/End等滚动键
    const scrollKeys = [32, 33, 34, 35, 36, 37, 38, 39, 40]
    if (scrollKeys.includes(e.keyCode)) {
        e.preventDefault()
        e.stopPropagation()
        return false
    }
}

// 获取问题数据
const getQuestion = async () => {
    try {
        let res = await getQuestionService()
        questions.value = res.data
        console.log('获取到的问题:', questions.value)
    } catch (error) {
        console.error('获取问题失败:', error)
    }
}

// 初始化语音API
const initSpeechAPIs = async () => {
    // 初始化录音器
    audioRecorder = new AudioRecorder()
    const initSuccess = await audioRecorder.init()
    
    if (!initSuccess) {
        console.error('录音器初始化失败')
        MessagePlugin.error('麦克风权限获取失败，请允许麦克风权限')
        return false
    }
    
    console.log('录音器初始化成功')
    return true
}

// 开始问题流程
const startQuestionFlow = () => {
    if (questions.value.length === 0) {
        console.error('没有问题数据')
        return
    }
    
    currentQuestionIndex.value = 0
    askCurrentQuestion()
}

// 播报当前问题
const askCurrentQuestion = async () => {
    if (currentQuestionIndex.value >= questions.value.length) {
        completeAllQuestions()
        return
    }
    
    currentQuestion.value = questions.value[currentQuestionIndex.value]
    isAsking.value = true
    isListening.value = false
    isProcessing.value = false
    
    try {
        // 使用阿里云TTS播报问题
        currentAudio = await playTTSAudio(currentQuestion.value.question)
        
        // 播报完成后开始监听
        isAsking.value = false
        startListening()
    } catch (error) {
        console.error('语音播报错误:', error)
        MessagePlugin.error('语音播报失败，请检查网络连接')
        
        // 播报失败也要继续流程
        isAsking.value = false
        startListening()
    }
}

// 开始监听用户回答
const startListening = async () => {
    if (!audioRecorder) {
        console.error('录音器不可用')
        return
    }
    
    // 检查是否已经在录音状态
    if (isRecognitionActive) {
        console.log('录音已在进行中，等待当前录音完成')
        return
    }
    
    isListening.value = true
    isAsking.value = false
    isProcessing.value = false
    hasRecognitionResult = false
    
    try {
        // 启动录音，并传入静音检测回调
        const startSuccess = await audioRecorder.startRecording(() => {
            // 检测到静音时自动停止录音并处理
            if (isRecognitionActive && isListening.value) {
                console.log('检测到静音，准备停止录音')
                stopListeningAndProcess()
            }
        })
        
        if (startSuccess) {
            isRecognitionActive = true
            console.log('开始录音，启用语音活动检测')
            
            // 设置最大录音时间（10秒后强制停止）
            setTimeout(async () => {
                if (isRecognitionActive && isListening.value) {
                    console.log('达到最大录音时间，强制停止')
                    await stopListeningAndProcess()
                }
            }, 10000)
        } else {
            console.error('启动录音失败')
            MessagePlugin.error('启动录音失败，请检查麦克风权限')
            isRecognitionActive = false
        }
    } catch (error) {
        console.error('启动录音失败:', error)
        MessagePlugin.error('启动录音失败')
        isRecognitionActive = false
    }
}

// 停止录音并处理语音识别
const stopListeningAndProcess = async () => {
    if (!audioRecorder || !isRecognitionActive) {
        return
    }
    
    try {
        console.log('停止录音并开始识别')
        isListening.value = false
        isProcessing.value = true
        
        // 停止录音并获取音频数据
        const audioBlob = await audioRecorder.stopRecording()
        isRecognitionActive = false
        
        console.log('录音完成，开始语音识别')
        
        // 调用阿里云ASR进行语音识别
        const recognizedText = await speechToTextService(audioBlob)
        
        console.log('识别结果:', recognizedText)
        hasRecognitionResult = true
        
        // 处理识别结果
        handleUserAnswer(recognizedText)
        
    } catch (error) {
        console.error('语音识别失败:', error)
        isRecognitionActive = false
        isProcessing.value = false
        
        // 根据错误类型给出不同提示
        if (error.message.includes('网络') || error.message.includes('timeout')) {
            MessagePlugin.error('网络连接异常，请检查网络后重试')
        } else if (error.message.includes('未检测到声音')) {
            // 如果是未检测到声音，不显示错误，直接跳过
            console.log('未检测到有效语音，跳过当前问题')
            handleUserAnswer(null) // 传入null表示无回答
            return
        } else {
            MessagePlugin.error('语音识别失败，正在重试...')
        }
        
        // 重新开始监听
        setTimeout(() => {
            if (!isCompleted.value) {
                startListening()
            }
        }, 2000)
    }
}

// 处理用户回答
const handleUserAnswer = (answer) => {
    isListening.value = false
    isRecognitionActive = false
    isProcessing.value = true
    
    // 保存用户回答
    if(answer === '' || answer === null || answer === undefined) {
        userAnswers.value.push(null)
        console.log(`问题 ${currentQuestionIndex.value + 1} 未检测到有效回答，记录为空`)
    } else {
        userAnswers.value.push(answer)
        console.log(`问题 ${currentQuestionIndex.value + 1} 的回答:`, answer)
    }
    
    // 短暂延迟后进入下一个问题
    setTimeout(() => {
        isProcessing.value = false
        currentQuestionIndex.value++
        askCurrentQuestion()
    }, 1000)
}

// 完成所有问题
const completeAllQuestions = async () => {  
    isCompleted.value = true
    isAsking.value = false
    isListening.value = false
    isProcessing.value = false
    
    console.log('所有问题已完成，用户回答:', userAnswers.value)
    try{
        await submitTalkQuestion(userAnswers.value)
        await playTTSAudio('所有问题已完成，谢谢您的配合！')
        MessagePlugin.success('智能问诊结束，请稍后查看报告')
    }catch(error){
         console.error('完成提示播报失败:', error)
         MessagePlugin.success('所有问题已完成，谢谢您的配合！')
    }
}

// 处理权限允许
const handlePermissionAllow = () => {
    showPermissionModal.value = false
    MessagePlugin.success('您已同意调用语音权限，我们会结合问答信息为您提供更精准的问诊服务')
    startQuestionFlow()
}

// 处理权限拒绝
const handlePermissionDeny = () => {
    showPermissionModal.value = false
    MessagePlugin.info('您已拒绝调用语音权限，若后续问诊过程中需要更精准的建议，可以随时同意')
    router.push('/home')
}

</script>

<style scoped>
.recording-control, .processing-control {
    text-align: center;
    margin: 20px 0;
    padding: 20px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 12px;
    backdrop-filter: blur(10px);
}

.recording-indicator, .processing-indicator {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 15px;
    margin-bottom: 10px;
}

.recording-dot {
    width: 12px;
    height: 12px;
    background: #ff4757;
    border-radius: 50%;
    animation: recordingPulse 1.5s infinite;
}

.recording-text, .processing-text {
    color: #333;
    font-size: 16px;
    font-weight: 500;
}

.recording-tip, .processing-tip {
    margin-top: 10px;
    color: #666;
    font-size: 14px;
    animation: pulse 2s infinite;
}

/* 声音波形动画 - 用于语音合成 */
.sound-waves {
    display: flex;
    align-items: center;
    gap: 3px;
}

.wave {
    width: 4px;
    background: #4080ff;
    border-radius: 2px;
    animation: soundWave 1.2s infinite ease-in-out;
}

.wave-1 { height: 20px; animation-delay: 0s; }
.wave-2 { height: 15px; animation-delay: 0.1s; }
.wave-3 { height: 25px; animation-delay: 0.2s; }
.wave-4 { height: 18px; animation-delay: 0.3s; }
.wave-5 { height: 22px; animation-delay: 0.4s; }

/* 加载旋转器 - 用于语音识别 */
.loading-spinner {
    position: relative;
    width: 24px;
    height: 24px;
}

.spinner-ring {
    width: 24px;
    height: 24px;
    border: 3px solid rgba(64, 128, 255, 0.2);
    border-top: 3px solid #4080ff;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

/* 动画定义 */
@keyframes recordingPulse {
    0%, 100% {
        opacity: 1;
        transform: scale(1);
    }
    50% {
        opacity: 0.5;
        transform: scale(1.2);
    }
}

@keyframes soundWave {
    0%, 100% {
        transform: scaleY(0.4);
        opacity: 0.7;
    }
    50% {
        transform: scaleY(1);
        opacity: 1;
    }
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

@keyframes pulse {
    0%, 100% {
        opacity: 0.6;
    }
    50% {
        opacity: 1;
    }
}

.question-content {
    position: relative;
}

/* 状态指示器中的迷你动画 */
.mini-recording-dot {
    width: 6px;
    height: 6px;
    background: #ff4757;
    border-radius: 50%;
    animation: recordingPulse 1.5s infinite;
}

.mini-sound-waves {
    display: flex;
    align-items: center;
    gap: 1px;
}

.mini-wave {
    width: 2px;
    height: 8px;
    background: #4080ff;
    border-radius: 1px;
    animation: soundWave 1.2s infinite ease-in-out;
}

.mini-wave:nth-child(1) { animation-delay: 0s; }
.mini-wave:nth-child(2) { animation-delay: 0.2s; }
.mini-wave:nth-child(3) { animation-delay: 0.4s; }

.mini-spinner {
    width: 8px;
    height: 8px;
    border: 1px solid rgba(255, 165, 0, 0.3);
    border-top: 1px solid #ffa500;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

.dot-indicator {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    min-width: 12px;
    min-height: 12px;
}
</style>