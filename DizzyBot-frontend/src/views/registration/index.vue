<template>
  <div class="registration-container">


    <!-- 标题栏 -->
    <div class="registration-header">
      <div class="header-content">
        <div class="back-button-section">
          <t-button 
            variant="text" 
            @click="goHome"
            class="back-btn"
          >
            <template #icon>
              <t-icon name="chevron-left" />
            </template>
            返回首页
          </t-button>
        </div>
        <div class="brand-header">
          <h1 class="page-title">
            <span class="title-highlight">Dizzy-Bot</span>
            <span class="title-text">医生挂号预约</span>
          </h1>
          <div class="page-subtitle">为您提供专业的眩晕症状诊疗服务</div>
        </div>
        <div class="search-section">
          <t-input
            v-model="searchKeyword"
            placeholder="搜索医生姓名..."
            clearable
            size="large"
            @input="handleSearch"
          >
            <template #prefix-icon>
              <t-icon name="search" />
            </template>
          </t-input>
        </div>
      </div>
    </div>

    <!-- 统计信息 -->
    <div class="stats-section">
      <div class="stats-grid">
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalDoctors }}</div>
          <div class="stat-label">总医生数</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.availableRegistrations }}</div>
          <div class="stat-label">可挂号</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.myRegistrations }}</div>
          <div class="stat-label">已挂号</div>
        </div>
        <div class="stat-item">
          <div class="stat-number">{{ stats.totalRegistrations }}</div>
          <div class="stat-label">剩余号数</div>
        </div>
      </div>
    </div>

    <!-- 医生列表 -->
    <div class="doctors-section">
      <div class="doctors-grid">
        <div 
          v-for="doctor in filteredDoctors" 
          :key="doctor.doctor_id"
          class="doctor-card"
          :class="{ 'registered': doctor.status, 'no-registrations': doctor.registrations === 0 }"
        >
          <!-- 医生头像 -->
          <div class="doctor-avatar">
            <img :src="doctor.image_url" :alt="doctor.doctorname" />
            <div v-if="doctor.status" class="registered-badge">
              <t-icon name="check-circle-filled" />
            </div>
          </div>

          <!-- 医生信息 -->
          <div class="doctor-info">
            <h3 class="doctor-name">{{ doctor.doctorname }}</h3>
            <div class="doctor-details">
              <div class="detail-item">
                <t-icon name="user" />
                <span>{{ doctor.age }}岁 {{ doctor.gender }}</span>
              </div>
              <div class="detail-item registration-count">
                <t-icon name="time" />
                <span class="count-text">剩余号数: </span>
                <span class="count-number" :class="getRegistrationCountClass(doctor.registrations)">
                  {{ doctor.registrations }}个
                </span>
              </div>
            </div>
          </div>

          <!-- 挂号状态和操作 -->
          <div class="doctor-actions">
            <div v-if="doctor.status" class="status-registered">
              <t-icon name="check-circle-filled" />
              <span>已挂号</span>
            </div>
            <div v-else-if="doctor.registrations === 0" class="status-unavailable">
              <t-icon name="close-circle-filled" />
              <span>号已满</span>
            </div>
            <t-button
              v-else
              theme="primary"
              size="small"
              @click="handleRegistration(doctor)"
              :loading="loadingDoctorId === doctor.doctor_id"
            >
              <template #icon>
                <t-icon name="add" />
              </template>
              立即挂号
            </t-button>

            <!-- 取消挂号按钮 -->
            <t-button
              v-if="doctor.status"
              theme="default"
              variant="outline"
              size="small"
              @click="handleCancelRegistration(doctor)"
              :loading="cancelingDoctorId === doctor.doctor_id"
              class="cancel-btn"
            >
              <template #icon>
                <t-icon name="close" />
              </template>
              取消挂号
            </t-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="filteredDoctors.length === 0" class="empty-state">
        <t-icon name="user-clear" />
        <p>暂无医生信息</p>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <t-loading size="large" />
      <p>正在加载医生信息...</p>
    </div>
  </div>
</template>

<script setup>
import '@/assets/style/registration.css'
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin, DialogPlugin } from 'tdesign-vue-next'
import { 
  getAllDoctorInfoService, 
  submitRegistrationInfoService, 
  cancelRegistrationInfoService 
} from '@/api/user/registration'

// 路由
const router = useRouter()

// 响应式数据
const doctors = ref([])
const loading = ref(false)
const loadingDoctorId = ref(null)
const cancelingDoctorId = ref(null)
const searchKeyword = ref('')

// 统计数据
const stats = computed(() => {
  const totalDoctors = doctors.value.length
  const availableRegistrations = doctors.value.filter(d => d.registrations > 0 && !d.status).length
  const myRegistrations = doctors.value.filter(d => d.status).length
  const totalRegistrations = doctors.value.reduce((sum, d) => sum + d.registrations, 0)
  
  return {
    totalDoctors,
    availableRegistrations,
    myRegistrations,
    totalRegistrations
  }
})

// 过滤后的医生列表
const filteredDoctors = computed(() => {
  if (!searchKeyword.value.trim()) {
    return doctors.value
  }
  return doctors.value.filter(doctor => 
    doctor.doctorname.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
})

// 获取剩余号数的样式类
const getRegistrationCountClass = (count) => {
  if (count === 0) return 'count-zero'
  if (count <= 3) return 'count-low'
  if (count <= 8) return 'count-medium'
  return 'count-high'
}

// 获取所有医生信息
const fetchDoctors = async () => {
  loading.value = true
  try {
    const response = await getAllDoctorInfoService()
    if (response.code === 200) {
      doctors.value = response.data
      MessagePlugin.success('医生信息加载成功')
    } else {
      MessagePlugin.error(response.msg || '获取医生信息失败')
    }
  } catch (error) {
    console.error('获取医生信息失败:', error)
    MessagePlugin.error('网络错误，请稍后重试')
  } finally {
    loading.value = false
  }
}

// 处理挂号
const handleRegistration = async (doctor) => {
  const confirmDialog = DialogPlugin.confirm({
    header: '确认挂号',
    body: `确定要挂 ${doctor.doctorname} 医生的号吗？`,
    confirmBtn: '确认挂号',
    cancelBtn: '取消',
    onConfirm: async () => {
      loadingDoctorId.value = doctor.doctor_id
      try {
        const response = await submitRegistrationInfoService(doctor.doctor_id)
        if (response.code === 200) {
          MessagePlugin.success('挂号成功！')
          // 更新本地数据
          doctor.status = true
          doctor.registrations = Math.max(0, doctor.registrations - 1)
        } else {
          MessagePlugin.error(response.msg || '挂号失败')
        }
      } catch (error) {
        console.error('挂号失败:', error)
        MessagePlugin.error('网络错误，挂号失败')
      } finally {
        loadingDoctorId.value = null
        confirmDialog.destroy()
      }
    },
    onCancel: () => {
      confirmDialog.destroy()
    }
  })
}

// 处理取消挂号
const handleCancelRegistration = async (doctor) => {
  const confirmDialog = DialogPlugin.confirm({
    header: '取消挂号',
    body: `确定要取消 ${doctor.doctorname} 医生的挂号吗？`,
    confirmBtn: '确认取消',
    cancelBtn: '保留挂号',
    theme: 'warning',
    onConfirm: async () => {
      cancelingDoctorId.value = doctor.doctor_id
      try {
        const response = await cancelRegistrationInfoService(doctor.doctor_id)
        if (response.code === 200) {
          MessagePlugin.success('取消挂号成功！')
          // 更新本地数据
          doctor.status = false
          doctor.registrations = doctor.registrations + 1
        } else {
          MessagePlugin.error(response.msg || '取消挂号失败')
        }
      } catch (error) {
        console.error('取消挂号失败:', error)
        MessagePlugin.error('网络错误，取消挂号失败')
      } finally {
        cancelingDoctorId.value = null
        confirmDialog.destroy()
      }
    },
    onCancel: () => {
      confirmDialog.destroy()
    }
  })
}

// 处理搜索
const handleSearch = () => {
  // 搜索逻辑已在computed中处理
}

// 返回首页
const goHome = () => {
  router.push('/home')
}


// 组件挂载时获取数据
onMounted(() => {
  fetchDoctors()
})
</script>

<style scoped>
</style>