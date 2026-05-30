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
                    <div class="dot-indicator"></div>
                    <span class="dot-label">语音回答</span>
                </div>
                <div class="status-dot-item" :class="{ active: isAsking, 'dot-blue': isAsking }">
                    <div class="dot-indicator"></div>
                    <span class="dot-label">DizzyBot</span>
                </div>
                <div class="status-dot-item" :class="{ active: isProcessing, 'dot-orange': isProcessing }">
                    <div class="dot-indicator"></div>
                    <span class="dot-label">智能分析</span>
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
                <t-button variant="outline" @click="handlePermissionDeny">取消</t-button>
                <t-button theme="primary" @click="handlePermissionAllow">允许</t-button>
            </template>
        </t-dialog>
    </div>
</template>

<script setup>
import { getQuestionService } from '@/api/user/chat.js'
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
let speechSynthesis = null
let speechRecognition = null
let currentUtterance = null
let isRecognitionActive = false
let hasRecognitionResult = false

onMounted(async () => {
    await getQuestion()
    initSpeechAPIs()
    // 锁定页面，防止滚动
    lockPage()
    // 不自动开始，等待用户授权
})

onBeforeUnmount(() => {
    // 清理语音资源
    if (currentUtterance) {
        speechSynthesis.cancel()
    }
    if (speechRecognition) {
        speechRecognition.stop()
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
const initSpeechAPIs = () => {
    // 初始化语音合成
    if ('speechSynthesis' in window) {
        speechSynthesis = window.speechSynthesis
    } else {
        console.error('浏览器不支持语音合成')
        return
    }
    
    // 初始化语音识别
    if ('webkitSpeechRecognition' in window) {
        speechRecognition = new webkitSpeechRecognition()
    } else if ('SpeechRecognition' in window) {
        speechRecognition = new SpeechRecognition()
    } else {
        console.error('浏览器不支持语音识别')
        return
    }
    
    // 配置语音识别
    speechRecognition.continuous = false
    speechRecognition.interimResults = false
    speechRecognition.lang = 'zh-CN'
    
    // 语音识别事件监听
    speechRecognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript
        console.log('用户回答:', transcript)
        
        // 立即停止识别并重置状态
        isRecognitionActive = false
        hasRecognitionResult = true
        try {
            speechRecognition.stop()
        } catch (e) {
            console.log('停止识别时出错:', e)
        }
        
        handleUserAnswer(transcript)
    }
    
    speechRecognition.onerror = (event) => {
        console.error('语音识别错误:', event.error)
        isRecognitionActive = false
        
        // 根据不同错误类型给出不同提示
        if (event.error === 'network') {
            MessagePlugin.error('网络连接异常，请检查网络后重试')
        } else if (event.error === 'not-allowed') {
            MessagePlugin.error('语音权限未打开，请允许麦克风权限')
        } else {
            MessagePlugin.error('语音识别出现问题，正在重试...')
        }
        
        // 重新开始监听
        setTimeout(() => {
            if (!isCompleted.value && isListening.value) {
                startListening()
            }
        }, 2000)
    }
    
    speechRecognition.onend = () => {
        isRecognitionActive = false
        console.log('语音识别结束，当前状态:', { 
            isListening: isListening.value, 
            isCompleted: isCompleted.value,
            hasResult: hasRecognitionResult 
        })
        
        // 如果已经获得了结果，就不重新启动
        if (hasRecognitionResult) {
            hasRecognitionResult = false
            return
        }
        
        if (isListening.value && !isCompleted.value) {
            // 如果还在监听状态但识别结束了，重新开始
            setTimeout(() => {
                if (isListening.value && !isCompleted.value) {
                    startListening()
                }
            }, 500)
        }
    }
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
const askCurrentQuestion = () => {
    if (currentQuestionIndex.value >= questions.value.length) {
        completeAllQuestions()
        return
    }
    
    currentQuestion.value = questions.value[currentQuestionIndex.value]
    isAsking.value = true
    isListening.value = false
    isProcessing.value = false
    
    // 创建语音播报
    currentUtterance = new SpeechSynthesisUtterance(currentQuestion.value.question)
    currentUtterance.lang = 'zh-CN'
    currentUtterance.rate = 0.8
    currentUtterance.pitch = 1
    
    currentUtterance.onend = () => {
        isAsking.value = false
        startListening()
    }
    
    currentUtterance.onerror = (event) => {
        console.error('语音播报错误:', event)
        isAsking.value = false
        startListening()
    }
    
    // 开始播报
    speechSynthesis.speak(currentUtterance)
}

// 开始监听用户回答
const startListening = () => {
    if (!speechRecognition) {
        console.error('语音识别不可用')
        return
    }
    
    // 检查是否已经在识别状态
    if (isRecognitionActive) {
        console.log('语音识别已在运行中，等待当前识别完成')
        return
    }
    
    isListening.value = true
    isAsking.value = false
    isProcessing.value = false
    hasRecognitionResult = false
    
    try {
        speechRecognition.start()
        isRecognitionActive = true
    } catch (error) {
        console.error('启动语音识别失败:', error)
        isRecognitionActive = false
    }
}

// 处理用户回答
const handleUserAnswer = (answer) => {
    isListening.value = false
    isRecognitionActive = false
    isProcessing.value = true
    
    // 保存用户回答
    userAnswers.value.push(answer)
    
    console.log(`问题 ${currentQuestionIndex.value + 1} 的回答:`, answer)
    
    // 短暂延迟后进入下一个问题
    setTimeout(() => {
        isProcessing.value = false
        currentQuestionIndex.value++
        askCurrentQuestion()
    }, 1000)
}

// 完成所有问题
const completeAllQuestions = () => {
    isCompleted.value = true
    isAsking.value = false
    isListening.value = false
    isProcessing.value = false
    
    console.log('所有问题已完成，用户回答:', userAnswers.value)
    
    // 播报完成提示
    const completionMessage = new SpeechSynthesisUtterance('所有问题已完成，谢谢您的配合！')
    completionMessage.lang = 'zh-CN'
    speechSynthesis.speak(completionMessage)
}

// 处理权限允许
const handlePermissionAllow = () => {
    showPermissionModal.value = false
    startQuestionFlow()
}

// 处理权限拒绝
const handlePermissionDeny = () => {
    showPermissionModal.value = false
    MessagePlugin.error('获取语音权限失败')
    router.push('/')
}

</script>

<style scoped>
</style>