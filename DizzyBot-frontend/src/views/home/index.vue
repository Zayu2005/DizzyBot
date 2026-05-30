<template>
  <div class="home-container">
    <!-- Live2D形象 - 固定在右下角 -->
    <div class="live2d-wrapper">
      <Live2D @live2d-click="handleLive2DClick"></Live2D>
    </div>
    
    <!-- 标题栏 -->
    <div class="title-header">
      <h1 class="main-title">
        <span class="title-highlight">Dizzy-Bot</span>
        <span class="title-text">晕眩智能问诊数字平台</span>
      </h1>
      
      <!-- 功能按钮组 -->
      <div class="header-buttons">
        <div class="AiChat-button">
        <t-button 
          theme="primary" 
          variant="outline" 
          size="small"
          @click="toggleChat"
          class="header-btn"
        >
          <template #icon>
            <t-icon :name="isChatVisible ? 'chat-off' : 'chat-add'" />
          </template>
          {{ isChatVisible ? '隐藏对话' : 'AI助手' }}
        </t-button>
        </div>
		
		<div class="registration-button">
			<t-button
			  theme="primary" 
			  variant="outline" 
			  size="small"
			  @click="onRegistration"
			  class="header-btn"
			>
			  <template #icon>
			    <t-icon name="task-add" />
			  </template>
			  挂号预约
			</t-button>
		</div>

        <t-button 
          theme="primary" 
          variant="outline" 
          size="small"
          @click="openGuideButton"
          class="header-btn"
        >
          <template #icon>
            <t-icon name="lightbulb" />
          </template>
          功能引导
        </t-button>
      </div>

      <!-- 引导步骤 -->
      <t-guide
        v-model="current"
        :steps="steps"
        @change="handleChange"
        @prev-step-click="handlePrevStepClick"
        @next-step-click="handleNextStepClick"
        @finish="handleFinish"
        @skip="handleSkip"
      />
      
      <!-- 用户头像和下拉菜单 -->
      <div class="user-avatar-container" @mouseenter="showUserMenu" @mouseleave="hideUserMenu">
        <div class="user-avatar">
          <img :src="userInfo.image_url || defaultAvatar" :alt="userInfo.name || '用户'" />
        </div>
        
        <!-- 下拉菜单 -->
        <div class="user-dropdown" :class="{ show: isUserMenuVisible }">
          <div class="user-info-section">
            <div class="user-avatar-large">
              <img :src="userInfo.image_url || defaultAvatar" :alt="userInfo.name || '用户'" />
            </div>
            <div class="user-details">
              <div class="user-name">{{ userInfo.name || '用户' }}</div>
              <div class="user-phone">{{ userInfo.phone || '' }}</div>
            </div>
          </div>
          
          <div class="menu-divider"></div>
          
          <div class="menu-items">
            <div class="menu-item" @click="viewProfile">
              <t-icon name="user" />
              <span>个人信息</span>
            </div>
            <div class="menu-item logout" @click="logout">
              <t-icon name="logout" />
              <span>退出登录</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- AI聊天面板 -->
    <div class="chat-panel" :class="{ visible: isChatVisible }">
      <div class="chat-header">
        <div class="chat-title">
          <AiAvatar :size="20" />
          <span>AI智能助手</span>
        </div>
        <t-button 
          theme="default" 
          variant="text" 
          size="small"
          @click="clearChat"
          v-if="messages.length > 0"
        >
          清空对话
        </t-button>
      </div>
      
      <div class="chat-content">
        <div class="messages-container" ref="messagesContainer">
          <div v-if="messages.length === 0" class="welcome-message">
            <div class="welcome-avatar">
              <AiAvatar :size="32" />
            </div>
            <div class="welcome-text">
              <h4>您好！我是Dizzy-Bot智能助手</h4>
              <p>我可以帮助您了解眩晕相关问题，请随时向我提问。</p>
            </div>
          </div>
          
          <div 
            v-for="(message, index) in messages" 
            :key="index"
            class="message-item"
            :class="{ 'user-message': message.type === 'user', 'ai-message': message.type === 'ai' }"
          >
            <div class="message-avatar">
              <img v-if="message.type === 'user'" :src="userInfo.image_url || defaultAvatar" alt="用户" />
              <AiAvatar v-else :size="24" />
            </div>
            <div class="message-content">
              <div class="message-text">{{ message.content }}</div>
              <div class="message-time">{{ message.time }}</div>
            </div>
          </div>
          
          <!-- 加载中消息 -->
          <div v-if="isLoading" class="message-item ai-message">
            <div class="message-avatar">
              <AiAvatar :size="24" />
            </div>
            <div class="message-content">
              <div class="message-text loading">
                <t-loading size="small" />
                <span>AI正在思考中...</span>
              </div>
            </div>
          </div>
        </div>
        
        <div class="chat-input">
          <t-textarea
            v-model="inputMessage"
            placeholder="请输入您的问题..."
            :maxlength="500"
            :autosize="{ minRows: 1, maxRows: 3 }"
            @keydown.enter.prevent="handleEnterKey"
          />
          <t-button 
            theme="primary" 
            @click="sendMessage"
            :disabled="!inputMessage.trim() || isLoading"
            :loading="isLoading"
          >
            发送
          </t-button>
        </div>
      </div>
    </div>
    
    <!-- 主要内容区域 -->
    <div class="main-content" :class="{ 'chat-open': isChatVisible }">
      <!-- 欢迎横幅 -->
      <div class="welcome-banner">
        <div class="banner-content">
          <h2 class="banner-title">Dizzy-Bot 晕眩智能问诊数字平台</h2>
          <p class="banner-subtitle">基于人工智能技术，为您提供专业的晕眩症状分析与健康建议</p>
        </div>
      </div>
      
      <!-- 统计数据
      <div class="stats-section">
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-number">{{ stats.totalUsers }}</div>
            <div class="stat-label">累计用户</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ stats.totalConsultations }}</div>
            <div class="stat-label">问诊次数</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ stats.accuracyRate }}%</div>
            <div class="stat-label">诊断准确率</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ stats.avgResponseTime }}s</div>
            <div class="stat-label">平均响应时间</div>
          </div>
        </div>
      </div> -->
      
      <!-- 晕眩症知识卡片 -->
      <div class="knowledge-section">
        <h3 class="section-title">
          <t-icon name="book" />
          晕眩症知识库
        </h3>
        
        <div class="knowledge-grid">
          <!-- 症状识别 -->
          <div class="knowledge-card">
            <div class="card-header">
              <t-icon name="heart" class="card-icon symptoms" />
              <h4>常见症状</h4>
            </div>
            <div class="card-content">
              <div class="info-list">
                <div v-for="item in symptomsData" :key="item.name" class="info-item">
                  <div class="info-title">{{ item.name }}</div>
                  <div class="info-description">{{ item.description }}</div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 病因分析 -->
          <div class="knowledge-card">
            <div class="card-header">
              <t-icon name="search" class="card-icon causes" />
              <h4>常见病因</h4>
            </div>
            <div class="card-content">
              <div class="info-list">
                <div v-for="item in causesData" :key="item.name" class="info-item">
                  <div class="info-title">{{ item.name }}</div>
                  <div class="info-description">{{ item.description }}</div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 治疗方法 -->
          <div class="knowledge-card">
            <div class="card-header">
              <t-icon name="medical" class="card-icon treatment" />
              <h4>治疗方法</h4>
            </div>
            <div class="card-content">
              <div class="info-list">
                <div v-for="item in treatmentData" :key="item.name" class="info-item">
                  <div class="info-title">{{ item.name }}</div>
                  <div class="info-description">{{ item.description }}</div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 预防措施 -->
          <div class="knowledge-card">
            <div class="card-header">
              <t-icon name="shield" class="card-icon prevention" />
              <h4>预防措施</h4>
            </div>
            <div class="card-content">
              <div class="info-list">
                <div v-for="item in preventionData" :key="item.name" class="info-item">
                  <div class="info-title">{{ item.name }}</div>
                  <div class="info-description">{{ item.description }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 紧急情况提醒 -->
      <div class="emergency-section">
        <t-alert theme="error" title="紧急情况提醒" close>
          <div class="emergency-content">
            <p><strong>如出现以下症状，请立即就医：</strong></p>
            <ul class="emergency-list">
              <li v-for="item in emergencySymptoms" :key="item">{{ item }}</li>
            </ul>
            <p class="emergency-note">本平台仅提供健康咨询，不能替代专业医疗诊断</p>
          </div>
        </t-alert>
      </div>
      
    
    </div>
    
    <!-- 环形菜单 -->
    <CircularMenu :is-menu-open="isMenuOpen" @close-menu="closeMenu"></CircularMenu>
    
    <!-- 个人信息弹窗 -->
    <UserProfileModal 
      v-model:visible="isProfileModalVisible" 
      :user-info="userInfo"
      @refresh-user-info="fetchUserInfo"
    />
    
    <!-- 用户信息完善弹窗 -->
    <t-dialog
      v-model:visible="isCompleteInfoModalVisible"
      header="完善个人信息"
      :close-btn="false"
      :close-on-overlay-click="false"
      :close-on-esc-keydown="false"
      width="500px"
      placement="center"
    >
      <div class="complete-info-form">
        <t-form
          ref="completeInfoFormRef"
          :data="completeInfoForm"
          :rules="completeInfoRules"
          label-align="left"
          label-width="80px"
        >
          <t-form-item label="姓名" name="name">
            <t-input
              v-model="completeInfoForm.name"
              placeholder="请输入真实姓名"
              clearable
            />
          </t-form-item>
          
          <t-form-item label="年龄" name="age">
            <t-input-number
              v-model="completeInfoForm.age"
              :min="1"
              :max="120"
              placeholder="请输入年龄"
            />
          </t-form-item>
          
          <t-form-item label="性别" name="gender">
            <t-radio-group v-model="completeInfoForm.gender">
              <t-radio value="男">男</t-radio>
              <t-radio value="女">女</t-radio>
            </t-radio-group>
          </t-form-item>
          
          <t-form-item label="身份证号" name="idnumber">
            <t-input
              v-model="completeInfoForm.idnumber"
              placeholder="请输入身份证号"
              clearable
            />
          </t-form-item>
          
          <t-form-item label="地址" name="address">
            <t-textarea
              v-model="completeInfoForm.address"
              placeholder="请输入详细地址"
              :autosize="{ minRows: 2, maxRows: 4 }"
            />
          </t-form-item>
        </t-form>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <t-button
            theme="primary"
            @click="submitCompleteInfo"
            :loading="isSubmittingCompleteInfo"
          >
            提交
          </t-button>
        </div>
      </template>
    </t-dialog>
  </div>
</template>

<script setup>
import '@/assets/style/home.css'
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import Live2D from '@/components/login/Live2D-home.vue';
import CircularMenu from '@/components/CircularMenu.vue';
import UserProfileModal from '@/components/UserProfileModal.vue';
import { getUserInfoService, updateUserAvatarService, completeUserInfoService } from '@/api/user/user';
import { aiChatLLMService } from '@/api/user/chat';
import { useTokenStore } from '@/stores/token.js'
import AiAvatar from '@/components/AiAvatar.vue'
import { LightbulbIcon } from 'tdesign-icons-vue-next'
const router = useRouter()
const tokenStore = useTokenStore()

// 菜单状态管理
const isMenuOpen = ref(false)

// 用户信息管理
const userInfo = ref({})
const isUserMenuVisible = ref(false)
const isProfileModalVisible = ref(false)
const defaultAvatar = 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/user.png'

// 用户信息完善弹窗管理
const isCompleteInfoModalVisible = ref(false)
const isSubmittingCompleteInfo = ref(false)
const completeInfoFormRef = ref(null)

// 用户信息完善表单
const completeInfoForm = ref({
  name: '',
  age: null,
  gender: '',
  idnumber: '',
  address: ''
})

// 表单验证规则
const completeInfoRules = ref({
  name: [
    { required: true, message: '请输入姓名', type: 'error' },
    { min: 2, max: 10, message: '姓名长度应在2-10个字符之间', type: 'error' }
  ],
  age: [
    { required: true, message: '请输入年龄', type: 'error' },
    { validator: (val) => val >= 1 && val <= 120, message: '年龄应在1-120之间', type: 'error' }
  ],
  gender: [
    { required: true, message: '请选择性别', type: 'error' }
  ],
  idnumber: [
    { required: true, message: '请输入身份证号', type: 'error' },
    { pattern: /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/, message: '身份证号格式不正确', type: 'error' }
  ],
  address: [
    { required: true, message: '请输入地址', type: 'error' },
    { min: 5, max: 100, message: '地址长度应在5-100个字符之间', type: 'error' }
  ]
})

// AI聊天管理
const isChatVisible = ref(false)
const messages = ref([])
const inputMessage = ref('')
const isLoading = ref(false)
const currentTalkId = ref(null)
const messagesContainer = ref(null)

//引导教程
//开启引导教程
const openGuideButton = () => {
  isOpenGuide.value = true
  // 禁用页面滚动
  disableScroll()
  setTimeout(() => {
    current.value = 0;
  }, 800);
}

const handleChange = (current, { e, total }) => {
  console.log(current, e, total);
  // 如果引导教程结束（current为-1），恢复滚动
  if (current === -1) {
    enableScroll();
    isOpenGuide.value = false;
  }
};

const handlePrevStepClick = ({ e, prev, current, total }) => {
  console.log(e, prev, current, total);
};

const handleNextStepClick = ({ e, next, current, total }) => {
  console.log(e, next, current, total);
};

const handleFinish = ({ e, current, total }) => {
  isOpenGuide.value = false;
  // 恢复页面滚动
  enableScroll();
  console.log(e, current, total);
};

const handleSkip = ({ e, current, total }) => {
  isOpenGuide.value = false;
  // 恢复页面滚动
  enableScroll();
  console.log(e, current, total);
};
const isOpenGuide = ref(false)
const current = ref(-1)
  const steps = [
    {
      element: '.AiChat-button',
      title: 'AI助手',
      body: '点击按钮可以开启AI助手',
      placement: 'bottom-right',
      highlightPadding: 10,
    },
    {
      element: '.user-avatar-container',
      title: '个人信息',
      body: '点击查看修改个人信息',
      placement: 'bottom',
    },
	{
	  element: '.live2d-home-canvas',
	  title: '智能数字人',
	  body: '点击查看智能数字问诊功能',
	  placement: 'right',
	  highlightPadding: 0,
	},
	{
		element: '.registration-button',
		title: '挂号预约',
		body: '请完善个人信息并提交智能数字问诊后，再进行挂号预约',
		placement: 'bottom',
		highlightPadding: 10,
	},

];
// 统计数据
const stats = ref({
  totalUsers: '50,000+',
  totalConsultations: '120,000+',
  accuracyRate: 95,
  avgResponseTime: 2.3
})


//跳转预约挂号页面
const onRegistration=()=>{
	console.log('Navigating to registration page...');
	try {
		router.push('/registration').then(() => {
			console.log('Successfully navigated to registration page');
		}).catch(err => {
			console.error('Navigation failed:', err);
		});
	} catch (error) {
		console.error('Error during navigation:', error);
	}
}
// 症状数据
const symptomsData = ref([
  { name: '眩晕感', description: '感觉自身或周围环境在旋转' },
  { name: '头晕', description: '头部昏沉、不清醒的感觉' },
  { name: '恶心呕吐', description: '伴随眩晕出现的胃肠道反应' },
  { name: '平衡失调', description: '行走不稳、站立困难' },
  { name: '听力异常', description: '耳鸣、听力下降等症状' }
])

// 病因数据
const causesData = ref([
  { name: '良性阵发性位置性眩晕', description: '最常见的周围性眩晕疾病' },
  { name: '梅尼埃病', description: '内耳膜迷路积水引起的疾病' },
  { name: '前庭神经炎', description: '病毒感染引起的前庭功能障碍' },
  { name: '偏头痛性眩晕', description: '与偏头痛相关的眩晕症状' },
  { name: '药物性眩晕', description: '某些药物的副作用引起' }
])

// 治疗方法数据
const treatmentData = ref([
  { name: '手法复位', description: '针对耳石症的物理治疗方法' },
  { name: '药物治疗', description: '抗眩晕、止吐等对症治疗' },
  { name: '前庭康复训练', description: '改善平衡功能的专业训练' },
  { name: '生活方式调整', description: '规律作息、减少诱发因素' },
  { name: '手术治疗', description: '严重病例的外科干预' }
])

// 预防措施数据
const preventionData = ref([
  { name: '避免突然体位改变', description: '缓慢起身，避免快速转头' },
  { name: '保持充足睡眠', description: '规律作息，避免过度疲劳' },
  { name: '合理饮食', description: '低盐饮食，避免刺激性食物' },
  { name: '适度运动', description: '增强体质，改善血液循环' },
  { name: '定期体检', description: '及早发现和治疗相关疾病' }
])

// 紧急症状数据
const emergencySymptoms = ref([
  '突发剧烈头痛伴眩晕',
  '意识障碍或昏迷',
  '肢体麻木、无力或瘫痪',
  '言语不清或吞咽困难',
  '高热伴严重眩晕',
  '胸痛、呼吸困难'
])

// 专家团队数据
const expertsData = ref([
  {
    id: 1,
    name: '张明华',
    title: '主任医师、教授',
    hospital: '北京协和医院耳鼻喉科',
    avatar: 'https://images.unsplash.com/photo-1612349317150-e413f6a5b16d?w=150&h=150&fit=crop&crop=face',
    specialties: ['眩晕诊治', '耳石症', '梅尼埃病']
  },
  {
    id: 2,
    name: '李晓雯',
    title: '副主任医师',
    hospital: '上海华山医院神经内科',
    avatar: 'https://images.unsplash.com/photo-1594824475317-8b7b0c8b8b8b?w=150&h=150&fit=crop&crop=face',
    specialties: ['前庭疾病', '偏头痛性眩晕', '神经性眩晕']
  },
  {
    id: 3,
    name: '王建国',
    title: '主治医师',
    hospital: '广州中山大学附属第一医院',
    avatar: 'https://images.unsplash.com/photo-1582750433449-648ed127bb54?w=150&h=150&fit=crop&crop=face',
    specialties: ['前庭康复', '平衡功能训练', '康复医学']
  }
])

// 处理Live2D点击事件
const handleLive2DClick = () => {
  isMenuOpen.value = !isMenuOpen.value
}

// 关闭菜单
const closeMenu = () => {
  isMenuOpen.value = false
}

// 禁用/恢复页面滚动
const disableScroll = () => {
  document.body.style.overflow = 'hidden'
  document.documentElement.style.overflow = 'hidden'
}

const enableScroll = () => {
  document.body.style.overflow = ''
  document.documentElement.style.overflow = ''
}

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const response = await getUserInfoService()
    if (response.code === 200) {
      userInfo.value = response.data
    }
  } catch (error) {
    console.error('获取用户信息失败:', error)
    MessagePlugin.error('获取用户信息失败')
  }
}

// 显示用户菜单
const showUserMenu = () => {
  isUserMenuVisible.value = true
}

// 隐藏用户菜单
const hideUserMenu = () => {
  isUserMenuVisible.value = false
}

// 查看个人信息
const viewProfile = () => {
  hideUserMenu()
  isProfileModalVisible.value = true
}

// 退出登录
const logout = () => {
  hideUserMenu()
  // 清除token
  tokenStore.removeToken()
  // 跳转到登录页
  router.push('/login')
  MessagePlugin.success('已退出登录')
}

// AI聊天相关方法
// 切换聊天面板
const toggleChat = () => {
  isChatVisible.value = !isChatVisible.value
}



// 格式化时间
const formatTime = () => {
  const now = new Date()
  return now.toLocaleTimeString('zh-CN', { 
    hour: '2-digit', 
    minute: '2-digit' 
  })
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
    }
  })
}

// 发送消息
const sendMessage = async () => {
  if (!inputMessage.value.trim() || isLoading.value) return
  
  const userMessage = {
    type: 'user',
    content: inputMessage.value.trim(),
    time: formatTime()
  }
  
  messages.value.push(userMessage)
  const question = inputMessage.value.trim()
  inputMessage.value = ''
  isLoading.value = true
  
  scrollToBottom()
  
  try {
    const requestData = {
      question: question
    }
    
    // 如果有talk_id，则传入进行多轮对话
    if (currentTalkId.value) {
      requestData.talk_id = currentTalkId.value
    }
    
    const response = await aiChatLLMService(requestData)
    
    if (response.code === 200) {
      // 保存talk_id用于后续对话
      if (response.data.talk_id) {
        currentTalkId.value = response.data.talk_id
      }
      
      const aiMessage = {
        type: 'ai',
        content: response.data.answer,
        time: formatTime()
      }
      
      messages.value.push(aiMessage)
    } else {
      MessagePlugin.error(response.msg || 'AI回复失败')
      const errorMessage = {
        type: 'ai',
        content: '抱歉，我暂时无法回答您的问题，请稍后再试。',
        time: formatTime()
      }
      messages.value.push(errorMessage)
    }
  } catch (error) {
    console.error('AI聊天失败:', error)
    MessagePlugin.error('网络错误，请检查网络连接')
    const errorMessage = {
      type: 'ai',
      content: '网络连接异常，请检查网络后重试。',
      time: formatTime()
    }
    messages.value.push(errorMessage)
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

// 处理回车键
const handleEnterKey = (event) => {
  if (!event.shiftKey) {
    sendMessage()
  }
}

// 清空对话
const clearChat = () => {
  messages.value = []
  currentTalkId.value = null
  MessagePlugin.success('对话已清空')
}

// 提交用户信息完善
const submitCompleteInfo = async () => {
  try {
    // 表单验证
    const validateResult = await completeInfoFormRef.value.validate()
    if (validateResult !== true) {
      return
    }
    
    isSubmittingCompleteInfo.value = true
    
    const response = await completeUserInfoService(completeInfoForm.value)
    
    if (response.code === 200) {
      MessagePlugin.success('信息完善成功')
      isCompleteInfoModalVisible.value = false
      // 重新获取用户信息
      await fetchUserInfo()
    } else {
      MessagePlugin.error(response.msg || '信息完善失败')
    }
  } catch (error) {
    console.error('完善用户信息失败:', error)
    MessagePlugin.error('网络错误，请稍后重试')
  } finally {
    isSubmittingCompleteInfo.value = false
  }
}

// 检查用户信息完善状态
const checkUserInfoStatus = () => {
  const route = router.currentRoute.value
  const status = route.query.status
  
  // 如果status为'false'字符串或false布尔值，表示用户信息未完善
  if (status === 'false' || status === false) {
    isCompleteInfoModalVisible.value = true
  }
}

// 组件挂载时获取用户信息并检查完善状态
onMounted(() => {
  fetchUserInfo()
  checkUserInfoStatus()
})

// 组件卸载时的清理工作
onUnmounted(() => {
  // 恢复页面滚动，防止用户在引导教程中离开页面
  enableScroll()
})
</script>

<style scoped>
</style>