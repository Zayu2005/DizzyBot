<template>
  <div class="admin-login-container">
    <div class="login-card">
      <div class="login-header">
        <div class="brand-logo">
          <t-icon name="user-setting" size="48px" />
        </div>
        <h1 class="login-title">
          <span class="title-highlight">Dizzy-Bot</span>
          <span class="title-text">管理端</span>
        </h1>
        <p class="login-subtitle">医生管理系统登录</p>
      </div>

      <div class="login-form">
        <t-form
          ref="formRef"
          :data="formData"
          :rules="rules"
          @submit="handleLogin"
          layout="vertical"
        >
          <t-form-item label="手机号" name="phone">
            <t-input
              v-model="formData.phone"
              placeholder="请输入手机号"
              size="large"
              clearable
            >
              <template #prefix-icon>
                <t-icon name="mobile" />
              </template>
            </t-input>
          </t-form-item>

          <t-form-item label="密码" name="password">
            <t-input
              v-model="formData.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              clearable
            >
              <template #prefix-icon>
                <t-icon name="lock-on" />
              </template>
            </t-input>
          </t-form-item>

          <t-form-item>
            <t-button
              theme="primary"
              type="submit"
              block
              size="large"
              :loading="loading"
              class="login-btn"
            >
              登录管理端
            </t-button>
          </t-form-item>
        </t-form>

        <div class="login-footer">
          <t-button variant="text" @click="goBack" class="back-btn">
            <template #icon>
              <t-icon name="chevron-left" />
            </template>
            返回用户端
          </t-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import { useTokenStore } from '@/stores/token'
import { adminLoginService } from '@/api/admin/admin'

const router = useRouter()
const tokenStore = useTokenStore()

// 表单数据
const formData = reactive({
  phone: '',
  password: ''
})

// 表单验证规则
const rules = {
  phone: [
    { required: true, message: '请输入手机号', type: 'error' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', type: 'error' }
  ],
  password: [
    { required: true, message: '请输入密码', type: 'error' },
    { min: 6, message: '密码长度不能少于6位', type: 'error' }
  ]
}

const loading = ref(false)
const formRef = ref()

// 处理登录
const handleLogin = async ({ validateResult }) => {
  if (validateResult === true) {
    loading.value = true
    try {
      const response = await adminLoginService(formData)
      if (response.code === 200) {
        // 保存token
        tokenStore.setToken(response.data.token)
        MessagePlugin.success('登录成功！')
        // 跳转到管理端主页
        router.push('/admin')
      } else {
        MessagePlugin.error(response.msg || '登录失败')
      }
    } catch (error) {
      console.error('登录失败:', error)
      MessagePlugin.error('网络错误，请稍后重试')
    } finally {
      loading.value = false
    }
  }
}

// 返回用户端
const goBack = () => {
  router.push('/home')
}
</script>

<style scoped>
.admin-login-container {
  min-height: 100vh;
  background: rgb(84, 227, 255,0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.login-card {
  background: white;
  border-radius: 1px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
  padding: 48px;
  width: 100%;
  max-width: 420px;
  position: relative;
  overflow: hidden;
}

.login-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #667eea, #764ba2);
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.brand-logo {
  margin-bottom: 16px;
}

.brand-logo .t-icon {
  color: #667eea;
}

.login-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 8px 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.title-highlight {
  color: #667eea;
  font-weight: 800;
}

.title-text {
  color: #1a1f36;
  font-weight: 700;
}

.login-subtitle {
  color: #5e6a7d;
  font-size: 16px;
  margin: 0;
}

.login-form {
  margin-top: 32px;
}

.login-btn {
  margin-top: 16px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  border: none;
  font-weight: 600;
}

.login-btn:hover {
  background: linear-gradient(135deg, #5a6fd8, #6a4190);
}

.login-footer {
  text-align: center;
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid #e7ebf3;
}

.back-btn {
  color: #5e6a7d;
  font-weight: 500;
}

.back-btn:hover {
  color: #667eea;
}

/* 表单项样式 */
:deep(.t-form-item__label) {
  font-weight: 600;
  color: #1a1f36;
}

:deep(.t-input) {
  border-radius: 0px;
}

:deep(.t-input:focus-within) {
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
}
</style>