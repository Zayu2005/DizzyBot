<template>
  <div class="admin-container">
    <!-- 顶部导航栏 -->
    <div class="admin-header">
      <div class="header-content">
        <div class="brand-section">
          <t-icon name="user-setting" size="32px" class="brand-icon" />
          <div class="title-section">
            <h1 class="page-title">
              <span class="title-highlight">Dizzy-Bot</span>
              <span class="title-text">管理端</span>
            </h1>
            <div v-if="adminInfo.username || adminInfo.doctorname" class="admin-welcome">
              欢迎，{{ adminInfo.username || adminInfo.doctorname }}医生
            </div>
          </div>
        </div>
        
        <div class="header-actions">
          <t-button variant="text" @click="openProfileModal">
            <template #icon>
              <t-icon name="user" />
            </template>
            个人信息
          </t-button>
          <t-button variant="text" @click="openRegistrationModal">
            <template #icon>
              <t-icon name="setting" />
            </template>
            挂号设置
          </t-button>
          <t-button variant="text" @click="refreshData" :loading="loading">
            <template #icon>
              <t-icon name="refresh" />
            </template>
            刷新数据
          </t-button>
          <t-button variant="text" @click="logout" class="logout-btn">
            <template #icon>
              <t-icon name="logout" />
            </template>
            退出登录
          </t-button>
        </div>
      </div>
    </div>

    <!-- 管理员信息卡片 -->
    <div class="admin-info-section" v-if="adminInfo.username || adminInfo.doctorname">
      <div class="admin-info-card">
        <div class="admin-avatar">
          <img :src="adminInfo.image_url || 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png'" :alt="adminInfo.username || adminInfo.doctorname" />
        </div>
        <div class="admin-details">
          <h2 class="admin-name">{{ adminInfo.username || adminInfo.doctorname }}</h2>
          <div class="admin-meta">
            <div class="meta-item" v-if="adminInfo.age">
              <t-icon name="user" />
              <span>{{ adminInfo.age }}岁</span>
            </div>
            <div class="meta-item" v-if="adminInfo.gender">
              <t-icon name="user-circle" />
              <span>{{ adminInfo.gender }}</span>
            </div>
            <div class="meta-item" v-if="adminInfo.phone">
              <t-icon name="mobile" />
              <span>{{ adminInfo.phone }}</span>
            </div>
          </div>
        </div>
        <div class="admin-stats">
          <div class="stat-item">
            <div class="stat-value">{{ adminInfo.registrations || 0 }}</div>
            <div class="stat-label">可挂号数</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon">
            <t-icon name="user" />
          </div>
          <div class="stat-content">
            <div class="stat-number">{{ stats.totalUsers }}</div>
            <div class="stat-label">挂号用户</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon pending">
            <t-icon name="time" />
          </div>
          <div class="stat-content">
            <div class="stat-number">{{ stats.pendingConsultations }}</div>
            <div class="stat-label">待会诊</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon completed">
            <t-icon name="check-circle" />
          </div>
          <div class="stat-content">
            <div class="stat-number">{{ stats.completedToday }}</div>
            <div class="stat-label">今日完成</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 用户列表 -->
    <div class="users-section">
      <div class="section-header">
        <h2 class="section-title">挂号用户列表</h2>
        <div class="section-actions">
          <t-input
            v-model="searchKeyword"
            placeholder="搜索用户姓名..."
            clearable
            @input="handleSearch"
          >
            <template #prefix-icon>
              <t-icon name="search" />
            </template>
          </t-input>
        </div>
      </div>

      <div class="users-grid">
        <div 
          v-for="user in filteredUsers" 
          :key="user.user_id"
          class="user-card"
        >
          <!-- 用户头像 -->
          <div class="user-avatar">
            <img :src="user.image_url" :alt="user.username" />
          </div>

          <!-- 用户信息 -->
          <div class="user-info">
            <h3 class="user-name">{{ user.username }}</h3>
            <div class="user-details">
              <div class="detail-item">
                <t-icon name="user" />
                <span>{{ user.age }}岁 {{ user.gender }}</span>
              </div>
              <div class="detail-item">
                <t-icon name="calendar" />
                <span>{{ user.create_time }}</span>
              </div>
            </div>
          </div>

          <!-- 操作按钮 -->
          <div class="user-actions">
            <t-button
              theme="primary"
              variant="outline"
              size="small"
              @click="downloadPdfFile(user)"
              :loading="loadingPdf === user.user_id"
            >
              <template #icon>
                <t-icon name="download" />
              </template>
              智能会诊表
            </t-button>
            
            <t-button
              theme="primary"
              variant="outline"
              size="small"
              @click="downloadWordFile(user)"
              :loading="loadingWord === user.user_id"
            >
              <template #icon>
                <t-icon name="download" />
              </template>
              头痛收集表
            </t-button>
            
            <t-button
              theme="success"
              size="small"
              @click="endConsultation(user)"
              :loading="loadingEnd === user.user_id"
            >
              <template #icon>
                <t-icon name="check" />
              </template>
              结束会诊
            </t-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="filteredUsers.length === 0 && !loading" class="empty-state">
        <t-icon name="user-clear" size="64px" />
        <p>暂无挂号用户</p>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <t-loading size="large" />
        <p>正在加载用户数据...</p>
      </div>
    </div>



    <!-- 个人信息对话框 -->
    <t-dialog
      v-model:visible="profileModalVisible"
      header="个人信息管理"
      width="500px"
      @confirm="updateProfile"
      @close="closeProfileModal"
    >
      <div class="profile-form">
        <div class="avatar-section">
          <div class="current-avatar">
            <img :src="adminInfo.image_url || 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/doctor.png'" alt="头像" />
          </div>
          <div class="avatar-upload">
            <input 
              ref="fileInput"
              type="file" 
              accept="image/*" 
              style="display: none"
              @change="handleFileSelect"
            />
            <t-button 
              variant="outline" 
              size="small"
              @click="triggerFileSelect"
            >
              <template #icon>
                <t-icon name="upload" />
              </template>
              更换头像
            </t-button>
          </div>
        </div>

        <t-form
          ref="profileFormRef"
          :data="profileForm"
          :rules="profileRules"
          layout="vertical"
        >
          <t-form-item label="姓名" name="username">
            <t-input v-model="profileForm.username" placeholder="请输入姓名" />
          </t-form-item>
          
          <t-form-item label="年龄" name="age">
            <t-input-number 
              v-model="profileForm.age" 
              placeholder="请输入年龄"
              :min="18"
              :max="100"
            />
          </t-form-item>
          
          <t-form-item label="性别" name="gender">
            <t-radio-group v-model="profileForm.gender">
              <t-radio value="男">男</t-radio>
              <t-radio value="女">女</t-radio>
            </t-radio-group>
          </t-form-item>
        </t-form>
      </div>
    </t-dialog>

    <!-- 挂号设置对话框 -->
    <t-dialog
      v-model:visible="registrationModalVisible"
      header="挂号数量设置"
      width="400px"
      @confirm="updateRegistrationNum"
      @close="closeRegistrationModal"
    >
      <div class="registration-form">
        <t-form
          ref="registrationFormRef"
          :data="registrationForm"
          :rules="registrationRules"
          layout="vertical"
        >
          <t-form-item label="当前挂号数量" name="registrations">
            <t-input-number 
              v-model="registrationForm.registrations" 
              placeholder="请输入挂号数量"
              :min="0"
              :max="50"
            />
          </t-form-item>
          <div class="form-tip">
            <t-icon name="info-circle" />
            <span>设置您今日可接受的挂号数量，建议根据实际情况合理设置</span>
          </div>
        </t-form>
      </div>
    </t-dialog>
  </div>
</template>

<script setup>
import '@/assets/style/admin.css'
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { useTokenStore } from '@/stores/token'
import {
  getAllUserRegistrationInfoService,
  getPatientPdfFileService,
  getPatientWordFileService,
  endConsultationService,
  getAdminInfoService,
  adminSubmitInfoService,
  adminUploadImage,
  updateDoctorRegistrationNumService
} from '@/api/admin/admin'

const router = useRouter()
const tokenStore = useTokenStore()

// 响应式数据
const users = ref([])
const loading = ref(false)
const loadingPdf = ref(null)
const loadingWord = ref(null)
const loadingEnd = ref(null)
const searchKeyword = ref('')



// 个人信息相关
const profileModalVisible = ref(false)
const adminInfo = ref({})
const profileForm = reactive({
  username: '',
  age: null,
  gender: ''
})
const avatarFiles = ref([])
const profileFormRef = ref()

// 挂号设置相关
const registrationModalVisible = ref(false)
const registrationForm = reactive({
  registrations: 0
})
const registrationFormRef = ref()

// 表单验证规则
const profileRules = {
  username: [
    { required: true, message: '请输入姓名', type: 'error' }
  ],
  age: [
    { required: true, message: '请输入年龄', type: 'error' }
  ],
  gender: [
    { required: true, message: '请选择性别', type: 'error' }
  ]
}

const registrationRules = {
  registrations: [
    { required: true, message: '请输入挂号数量', type: 'error' }
  ]
}

// 统计数据
const stats = computed(() => {
  const totalUsers = users.value.length
  const pendingConsultations = users.value.length // 所有挂号用户都是待会诊
  const completedToday = 0 // 这里可以根据实际需求计算
  
  return {
    totalUsers,
    pendingConsultations,
    completedToday
  }
})

// 过滤后的用户列表
const filteredUsers = computed(() => {
  if (!searchKeyword.value.trim()) {
    return users.value
  }
  return users.value.filter(user => 
    user.username.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

// 获取所有挂号用户信息
const fetchUsers = async () => {
  loading.value = true
  try {
    const response = await getAllUserRegistrationInfoService()
    if (response.code === 200) {
      users.value = response.data
      MessagePlugin.success('用户数据加载成功')
    } else {
      MessagePlugin.error(response.msg || '获取用户数据失败')
    }
  } catch (error) {
    console.error('获取用户数据失败:', error)
    MessagePlugin.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

// 下载PDF文件
const downloadPdfFile = async (user) => {
  loadingPdf.value = user.user_id
  try {
    const response = await getPatientPdfFileService(user.user_id)
    if (response.code === 200) {
      // 处理返回的数据，如果是数组则取第一个
      let pdfUrl = ''
      if (Array.isArray(response.data)) {
        if (response.data.length > 0) {
          pdfUrl = response.data[0].pdf_url || response.data[0].url || response.data[0]
        } else {
          MessagePlugin.error('没有找到PDF文件')
          return
        }
      } else {
        pdfUrl = response.data.pdf_url || response.data.url || response.data
      }
      
      // 直接下载文件
      if (pdfUrl) {
        const link = document.createElement('a')
        link.href = pdfUrl
        link.download = `${user.username}_智能会诊表.pdf`
        link.target = '_blank'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        MessagePlugin.success('开始下载智能会诊表')
      } else {
        MessagePlugin.error('文件链接无效')
      }
    } else {
      MessagePlugin.error(response.msg || '获取PDF文件失败')
    }
  } catch (error) {
    console.error('下载PDF文件失败:', error)
    MessagePlugin.error('网络错误，请稍后重试')
  } finally {
    loadingPdf.value = null
  }
}

// 下载Word文件
const downloadWordFile = async (user) => {
  loadingWord.value = user.user_id
  try {
    const response = await getPatientWordFileService(user.user_id)
    if (response.code === 200) {
      // 处理返回的数据，如果是数组则取第一个
      let wordUrl = ''
      if (Array.isArray(response.data)) {
        if (response.data.length > 0) {
          const firstItem = response.data[0]
          wordUrl = firstItem.word_url || firstItem.url || ''
        } else {
          MessagePlugin.error('没有找到Word文件')
          return
        }
      } else {
        wordUrl = response.data.word_url || response.data.url || ''
      }
      
      // 直接下载文件
      if (wordUrl) {
        const link = document.createElement('a')
        link.href = wordUrl
        link.download = `${user.username}_头痛收集表.docx`
        link.target = '_blank'
        document.body.appendChild(link)
        link.click()
        document.body.removeChild(link)
        MessagePlugin.success('开始下载头痛收集表')
      } else {
        MessagePlugin.error('文件链接无效')
      }
    } else {
      MessagePlugin.error(response.msg || '获取Word文件失败')
    }
  } catch (error) {
    console.error('下载Word文件失败:', error)
    MessagePlugin.error('网络错误，请稍后重试')
  } finally {
    loadingWord.value = null
  }
}

// 结束会诊
const endConsultation = async (user) => {
  const confirmDialog = DialogPlugin.confirm({
    header: '确认结束会诊',
    body: `确定要结束 ${user.username} 的会诊吗？`,
    confirmBtn: '确认结束',
    cancelBtn: '取消',
    theme: 'warning',
    onConfirm: async () => {
      loadingEnd.value = user.user_id
      try {
        const response = await endConsultationService(user.user_id)
        if (response.code === 200) {
          MessagePlugin.success('会诊已结束')
          // 从列表中移除该用户
          const index = users.value.findIndex(u => u.user_id === user.user_id)
          if (index > -1) {
            users.value.splice(index, 1)
          }
        } else {
          MessagePlugin.error(response.msg || '结束会诊失败')
        }
      } catch (error) {
        console.error('结束会诊失败:', error)
        MessagePlugin.error('网络错误，请稍后重试')
      } finally {
        loadingEnd.value = null
        confirmDialog.destroy()
      }
    },
    onCancel: () => {
      confirmDialog.destroy()
    }
  })
}



// 刷新数据
const refreshData = () => {
  fetchUsers()
  fetchAdminInfo()
}

// 处理搜索
const handleSearch = () => {
  // 搜索逻辑已在computed中处理
}

// 退出登录
const logout = () => {
  const confirmDialog = DialogPlugin.confirm({
    header: '确认退出',
    body: '确定要退出管理端吗？',
    confirmBtn: '确认退出',
    cancelBtn: '取消',
    onConfirm: () => {
      tokenStore.removeToken()
      MessagePlugin.success('已退出登录')
      router.push('/admin/login')
      confirmDialog.destroy()
    },
    onCancel: () => {
      confirmDialog.destroy()
    }
  })
}

// 检查登录状态
const checkAuth = () => {
  if (!tokenStore.token) {
    MessagePlugin.warning('请先登录')
    router.push('/admin/login')
    return false
  }
  return true
}

// 获取管理员个人信息
const fetchAdminInfo = async () => {
  console.log('开始获取管理员信息...')
  try {
    const response = await getAdminInfoService()
    console.log('管理员信息接口响应:', response)
    
    if (response.code === 200) {
      // 如果返回的是数组，取第一个元素；如果是对象，直接使用
      const data = Array.isArray(response.data) ? response.data[0] : response.data
      adminInfo.value = data || {}
      
      // 更新表单数据，支持多种字段名
      profileForm.username = data?.username || data?.doctorname || data?.name || ''
      profileForm.age = data?.age || null
      profileForm.gender = data?.gender || ''
      
      console.log('处理后的管理员信息:', adminInfo.value)
      
      if (!adminInfo.value.username && !adminInfo.value.doctorname && !adminInfo.value.name) {
        console.warn('管理员信息中没有找到用户名')
        MessagePlugin.warning('管理员信息不完整，请完善个人信息')
      }
    } else {
      console.error('获取管理员信息失败:', response)
      MessagePlugin.error(response.msg || '获取管理员信息失败')
    }
  } catch (error) {
    console.error('获取管理员信息网络错误:', error)
    MessagePlugin.error('网络错误，无法获取管理员信息')
  }
}

// 打开个人信息对话框
const openProfileModal = () => {
  fetchAdminInfo()
  profileModalVisible.value = true
}

// 关闭个人信息对话框
const closeProfileModal = () => {
  profileModalVisible.value = false
  selectedAvatarFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

// 文件输入引用
const fileInput = ref()

// 触发文件选择
const triggerFileSelect = () => {
  console.log('触发文件选择')
  if (fileInput.value) {
    fileInput.value.click()
  } else {
    console.error('文件输入元素未找到')
  }
}

// 处理文件选择
const handleFileSelect = (event) => {
  console.log('文件选择事件触发:', event)
  const files = event.target.files
  console.log('选择的文件:', files)
  
  if (files && files.length > 0) {
    const file = files[0]
    console.log('文件信息:', {
      name: file.name,
      size: file.size,
      type: file.type
    })
    
    // 验证文件类型
    if (!file.type.startsWith('image/')) {
      MessagePlugin.error('请选择图片文件')
      return
    }
    
    // 验证文件大小 (5MB)
    if (file.size > 5 * 1024 * 1024) {
      MessagePlugin.error('图片文件不能超过5MB')
      return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
      console.log('文件读取完成，结果长度:', e.target.result?.length)
      // 更新预览图片
      if (adminInfo.value) {
        adminInfo.value.image_url = e.target.result
        // 保存文件对象供上传使用
        selectedAvatarFile.value = file
        MessagePlugin.success('头像预览已更新，请点击确认保存')
      }
    }
    reader.onerror = (error) => {
      console.error('文件读取失败:', error)
      MessagePlugin.error('文件读取失败，请重试')
    }
    reader.readAsDataURL(file)
  }
}

// 选中的头像文件
const selectedAvatarFile = ref(null)

// 更新个人信息
const updateProfile = async () => {
  const valid = await profileFormRef.value?.validate()
  if (valid === true) {
    try {
      let avatarUploadSuccess = true
      
      // 如果有新头像，先上传头像
      if (selectedAvatarFile.value) {
        console.log('开始上传头像...')
        const file = selectedAvatarFile.value
        
        const reader = new FileReader()
        
        // 使用Promise包装FileReader
        const uploadAvatar = new Promise((resolve, reject) => {
          reader.onload = async (e) => {
            try {
              const base64 = e.target.result.split(',')[1]
              console.log('Base64长度:', base64.length)
              
              const uploadResponse = await adminUploadImage(base64)
              console.log('头像上传响应:', uploadResponse)
              
              if (uploadResponse.code === 200) {
                MessagePlugin.success('头像上传成功！')
                resolve(true)
              } else {
                MessagePlugin.error('头像上传失败：' + (uploadResponse.msg || '未知错误'))
                resolve(false)
              }
            } catch (uploadError) {
              console.error('头像上传失败:', uploadError)
              MessagePlugin.error('头像上传失败，请稍后重试')
              reject(uploadError)
            }
          }
          
          reader.onerror = (error) => {
            console.error('文件读取失败:', error)
            MessagePlugin.error('文件读取失败')
            reject(error)
          }
          
          reader.readAsDataURL(file)
        })
        
        try {
          avatarUploadSuccess = await uploadAvatar
        } catch (error) {
          avatarUploadSuccess = false
        }
      }

      // 更新基本信息
      console.log('开始更新基本信息...')
      const response = await adminSubmitInfoService(profileForm)
      console.log('基本信息更新响应:', response)
      
      if (response.code === 200) {
        MessagePlugin.success('个人信息更新成功！')
        closeProfileModal()
        fetchAdminInfo()
      } else {
        MessagePlugin.error(response.msg || '更新失败')
      }
    } catch (error) {
      console.error('更新个人信息失败:', error)
      MessagePlugin.error('网络错误，请稍后重试')
    }
  }
}

// 打开挂号设置对话框
const openRegistrationModal = () => {
  // 先获取最新的管理员信息，然后填充到表单中
  fetchAdminInfo().then(() => {
    registrationForm.registrations = adminInfo.value.registrations || 0
    console.log('当前挂号数:', registrationForm.registrations)
  })
  registrationModalVisible.value = true
}

// 关闭挂号设置对话框
const closeRegistrationModal = () => {
  registrationModalVisible.value = false
}

// 更新挂号数量
const updateRegistrationNum = async () => {
  const valid = await registrationFormRef.value?.validate()
  if (valid === true) {
    try {
      console.log('准备更新挂号数量:', registrationForm.registrations)
      const response = await updateDoctorRegistrationNumService(registrationForm.registrations)
      console.log('挂号数量更新响应:', response)
      
      if (response.code === 200) {
        MessagePlugin.success('挂号数量设置成功！')
        closeRegistrationModal()
        // 更新成功后重新获取管理员信息
        fetchAdminInfo()
      } else {
        MessagePlugin.error(response.msg || '设置失败')
      }
    } catch (error) {
      console.error('设置挂号数量失败:', error)
      MessagePlugin.error('网络错误，请稍后重试')
    }
  }
}

// 组件挂载时检查登录状态并获取数据
onMounted(() => {
  if (checkAuth()) {
    fetchUsers()
    fetchAdminInfo()
  }
})
</script>

<style scoped>
.admin-container {
  min-height: 100vh;
  background: #f8f9fa;
}

/* 顶部导航栏 */
.admin-header {
  background: white;
  border-bottom: 1px solid #e7ebf3;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 32px;
  height: 70px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.brand-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  color: #667eea;
}

.title-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.title-highlight {
  color: #667eea;
  font-weight: 700;
}

.title-text {
  color: #1a1f36;
  font-weight: 600;
}

.admin-welcome {
  font-size: 14px;
  color: #5e6a7d;
  font-weight: 500;
}

/* 管理员信息卡片 */
.admin-info-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px;
}

.admin-info-card {
  background: white;
  border-radius: 16px;
  padding: 32px;
  border: 1px solid #e7ebf3;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  gap: 32px;
}

.admin-avatar {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  border: 4px solid #667eea;
  flex-shrink: 0;
}

.admin-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.admin-details {
  flex: 1;
}

.admin-name {
  font-size: 28px;
  font-weight: 700;
  color: #1a1f36;
  margin: 0 0 16px 0;
}

.admin-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 16px;
  color: #5e6a7d;
}

.meta-item .t-icon {
  color: #667eea;
  font-size: 18px;
}

.admin-stats {
  text-align: center;
  padding: 24px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border-radius: 12px;
  color: white;
  min-width: 120px;
}

.admin-stats .stat-value {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 8px;
}

.admin-stats .stat-label {
  font-size: 14px;
  opacity: 1;
  color: white;
  font-weight: 500;
  margin-top: 4px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logout-btn {
  color: #e34d59;
}

.logout-btn:hover {
  color: #d73027;
  background-color: #fef2f2;
}

/* 统计卡片 */
.stats-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 32px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 24px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  border: 1px solid #e7ebf3;
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: #e6f4ff;
  color: #165dff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.pending {
  background: #fff7e6;
  color: #f2994a;
}

.stat-icon.completed {
  background: #f0f9ff;
  color: #27ae60;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 700;
  color: #1a1f36;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #5e6a7d;
}

/* 用户列表 */
.users-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 32px 32px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
  gap: 24px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #1a1f36;
  margin: 0;
}

.section-actions {
  flex-shrink: 0;
  width: 300px;
}

.users-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
}

.user-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  border: 1px solid #e7ebf3;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.user-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.user-avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  overflow: hidden;
  border: 3px solid #e7ebf3;
  margin: 0 auto 16px;
}

.user-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.user-info {
  text-align: center;
  margin-bottom: 20px;
}

.user-name {
  font-size: 18px;
  font-weight: 600;
  color: #1a1f36;
  margin: 0 0 12px 0;
}

.user-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  font-size: 14px;
  color: #5e6a7d;
}

.detail-item .t-icon {
  font-size: 16px;
  color: #8a94a6;
}

.user-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

/* 空状态和加载状态 */
.empty-state,
.loading-state {
  text-align: center;
  padding: 60px 20px;
  color: #5e6a7d;
}

.empty-state .t-icon,
.loading-state .t-icon {
  color: #8a94a6;
  margin-bottom: 16px;
}



/* 个人信息对话框样式 */
.profile-form {
  padding: 20px 0;
}

.avatar-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 24px;
  border-bottom: 1px solid #e7ebf3;
}

.current-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  overflow: hidden;
  border: 3px solid #e7ebf3;
}

.current-avatar img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

/* 挂号设置对话框样式 */
.registration-form {
  padding: 20px 0;
}

.form-tip {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-top: 16px;
  padding: 12px;
  background: #f0f7ff;
  border-radius: 8px;
  font-size: 14px;
  color: #5e6a7d;
}

.form-tip .t-icon {
  color: #165dff;
  margin-top: 2px;
  flex-shrink: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    padding: 0 16px;
    flex-direction: column;
    height: auto;
    padding-top: 16px;
    padding-bottom: 16px;
    gap: 16px;
  }

  .header-actions {
    flex-wrap: wrap;
    justify-content: center;
  }

  .stats-section,
  .users-section {
    padding-left: 16px;
    padding-right: 16px;
  }

  .section-header {
    flex-direction: column;
    align-items: stretch;
  }

  .section-actions {
    width: 100%;
  }

  .users-grid {
    grid-template-columns: 1fr;
  }
}
</style>