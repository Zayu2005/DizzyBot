<template>
  <div class="headache-form-container">
    <t-affix :offset-top="0">
      <div class="form-header">
        <div class="header-top">
          <t-button variant="outline" size="small" @click="goHome">
            <template #icon>
              <t-icon name="chevron-left" />
            </template>
            返回首页
          </t-button>
          <h2>头痛问题收集表</h2>
        </div>
        <t-progress 
          :percentage="progress" 
          :show-info="true"
          theme="line"
          color="#0052d9"
        />
      </div>
    </t-affix>

    <t-form 
      v-if="questions.length > 0"
      @submit="submitForm" 
      class="questions-form"
      :prevent-submit-default="true"
    >
      <t-card 
        v-for="(question, questionIndex) in questions" 
        :key="question.id"
        class="question-card"
        :bordered="false"
        shadow
      >
        <template #header>
          <div class="question-header">
            <t-tag theme="primary" variant="light" size="small">
              {{ questionIndex + 1 }}
            </t-tag>
            <t-tag theme="success" variant="light" size="small">
              {{ question.category }}
            </t-tag>
          </div>
        </template>
        
        <h3 class="question-title">{{ question.question }}</h3>

        <t-radio-group 
          :value="answers[questionIndex]"
          @change="(value) => updateAnswer(questionIndex, value)"
          :name="`question_${question.id}`"
          class="answer-options"
        >
          <t-radio 
            v-for="(option, optionIndex) in question.keywords" 
            :key="optionIndex"
            :value="option"
            class="option-item"
          >
            {{ option }}
          </t-radio>
        </t-radio-group>
      </t-card>

      <div class="submit-section">
        <t-button 
          type="submit" 
          theme="primary"
          size="large"
          :disabled="!isFormComplete"
          :loading="submitting"
          block
        >
          提交问卷
        </t-button>
      </div>
    </t-form>

    <!-- 加载状态 -->
    <div v-else-if="loading" class="center-container">
      <t-loading size="large" text="加载问题中..." />
    </div>

    <!-- 错误状态 -->
    <div v-else-if="error" class="center-container">
      <t-empty>
        <template #image>
          <div class="error-icon-container">
            <t-icon name="close-circle" size="64px" style="color: #e34d59;" />
          </div>
        </template>
        <template #description>
          <div class="error-content">
            <h3>加载失败</h3>
            <p>{{ error }}</p>
          </div>
        </template>
        <template #action>
          <t-button theme="primary" @click="loadQuestions">重新加载</t-button>
        </template>
      </t-empty>
    </div>

    <!-- 空状态 -->
    <div v-else class="center-container">
      <t-empty image="default">
        <template #description>
          <div class="empty-content">
            <h3>暂无问题</h3>
            <p>当前没有可用的问题</p>
          </div>
        </template>
        <template #action>
          <t-button theme="primary" @click="loadQuestions">刷新</t-button>
        </template>
      </t-empty>
    </div>
	
	
	<!-- 温馨提示弹窗 -->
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
	        <p class="permission-text">为了给您带来更优质的问诊服务，我们需要收集您的个人信息。</p>
	        <p class="permission-text">您的个人信息仅用于医学相关参考，若您同意，请点击 “允许”，以便我们开展问诊信息收集工作。</p>
	    </div>
	    <template #footer>
	        <t-button variant="outline" @click="handlePermissionDeny">拒绝</t-button>
	        <t-button theme="primary" @click="handlePermissionAllow">允许</t-button>
	    </template>
	</t-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Button as TButton, 
  Progress as TProgress, 
  Form as TForm, 
  Card as TCard, 
  RadioGroup as TRadioGroup, 
  Radio as TRadio, 
  Tag as TTag, 
  Loading as TLoading, 
  Empty as TEmpty, 
  Affix as TAffix,
  Icon as TIcon,
  Dialog as TDialog,
  MessagePlugin 
} from 'tdesign-vue-next'
import { getQuestionService, submitFormQuestion ,getFormQuestionService} from '@/api/user/chat.js'
import '@/assets/style/form.css'

const router = useRouter()

// 响应式数据
const questions = ref([])
const answers = ref([])
const loading = ref(false)
const error = ref('')
const submitting = ref(false)

//温馨提示弹窗flag
const showPermissionModal = ref(true)

// 计算进度百分比
const progress = computed(() => {
  if (questions.value.length === 0) return 0
  const answeredCount = answers.value.filter(answer => answer !== null && answer !== undefined && answer !== '').length
  return Math.round((answeredCount / questions.value.length) * 100)
})

// 检查表单是否完整
const isFormComplete = computed(() => {
  return questions.value.length > 0 && 
         answers.value.length === questions.value.length &&
         answers.value.every(answer => answer !== null && answer !== undefined && answer !== '')
})


// 处理权限允许
const handlePermissionAllow = () => {
    showPermissionModal.value = false
	MessagePlugin.success('您已允许我们收集个人信息，我们会结合相关信息为您提供更精准的问诊服务')
}

// 处理权限拒绝
const handlePermissionDeny = () => {
    showPermissionModal.value = false
    MessagePlugin.info('您已拒绝个人信息收集，若后续问诊过程中需要更精准的建议，可以随时同意')
    router.push('/home')
}


// 主要处理问题逻辑方法
const loadQuestions = async () => {
  try {
    loading.value = true
    error.value = ''
    
    const response = await getFormQuestionService()
    console.log('API响应:', response)
    
    if (response.code === 200) {
      questions.value = response.data
      // 初始化答案数组，长度与问题数量相同
      answers.value = new Array(response.data.length).fill('')
      console.log('加载的问题数据:', questions.value)
      console.log('初始化答案数组:', answers.value)
    } else {
      error.value = response.msg || '加载问题失败'
      console.error('加载问题失败:', response)
    }
  } catch (err) {
    error.value = '网络错误，请稍后重试'
    console.error('加载问题出错:', err)
  } finally {
    loading.value = false
  }
}

const updateAnswer = (questionIndex, value) => {
  answers.value[questionIndex] = value
  console.log(`问题 ${questionIndex + 1} 答案更新:`, value)
  console.log('当前所有答案:', [...answers.value])
}

const submitForm = async () => {
  if (!isFormComplete.value) {
    MessagePlugin.warning('请完成所有问题后再提交')
    return
  }

  try {
    submitting.value = true
	const res = submitFormQuestion(answers.value)
	MessagePlugin.success('提交成功，稍后可查看问诊记录')
  router.push('/home')
  } catch (err) {
    MessagePlugin.error('提交失败，请重试')
    console.error('提交错误:', err)
  } finally {
    submitting.value = false
  }
}

const goHome = () => {
  router.push('/home')
}

// 生命周期
onMounted(() => {
  loadQuestions()
})

import '@/assets/style/form.css'
</script>

<style scoped>

</style>