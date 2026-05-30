<template>
  <Form
    ref="formRef"
    :data="form"
    :rules="rules"
    label-width="0"
    class="register-form"
    @submit.prevent="onSubmit"
  >
    <FormItem name="phone">
      <Input v-model="form.phone" size="large" placeholder="手机号">
        <template #suffix>
          <Button theme="primary" variant="text" :disabled="countdown > 0" @click="sendCode">{{ countdown > 0 ? `${countdown}秒后重试` : '获取验证码' }}</Button>
        </template>
      </Input>
    </FormItem>

    <FormItem name="code">
      <Input v-model="form.code" size="large" placeholder="验证码" />
    </FormItem>

    <FormItem name="password">
      <Input v-model="form.password" type="password" size="large" placeholder="密码" />
    </FormItem>

    <FormItem name="confirm_password">
      <Input v-model="form.confirm_password" type="password" size="large" placeholder="确认密码" />
    </FormItem>

    <FormItem>
      <Button theme="primary" size="large" block @click="onSubmit">注册</Button>
    </FormItem>

    <div class="form-extras">
      <span>已有账号？</span>
      <Link theme="primary" hover="color" @click="goToLogin">返回登录</Link>
    </div>
  </Form>
</template>

<script setup>
import { ref } from 'vue'
import { Form, FormItem, Input, Button, Link, MessagePlugin } from 'tdesign-vue-next'
import { userRegisterService } from '@/api/user/login.js'
import { useRouter } from 'vue-router'

const router = useRouter()
const formRef = ref(null)
const countdown = ref(0)
const form = ref({
  phone: '',
  code: '',
  password: '',
  confirm_password: '',
})

const rules = {
  phone: [
    { required: true, message: '请输入手机号', type: 'error' },
    { 
      validator: (val) => {
        const phoneReg = /^1[3-9]\d{9}$/;
        if (!phoneReg.test(val)) {
          return false;
        }
        return true;
      },
      message: '请输入正确的11位手机号码',
      type: 'error',
      trigger: 'blur'
    }
  ],
  code: [{ required: true, message: '请输入验证码', type: 'error' }],
  password: [{ required: true, message: '请输入密码', type: 'error' }],
  confirm_password: [
    { required: true, message: '请确认密码', type: 'error' },
    {
      validator: (val) => val === form.value.password,
      message: '两次输入的密码不一致',
      type: 'error',
      trigger: 'blur'
    }
  ],
}

// 发送验证码
const sendCode = async () => {
  // 验证手机号
  const phoneLength = form.value.phone.length
  if (phoneLength !== 11) {
    MessagePlugin.error('请输入正确的11位手机号码')
    return
  }

  // 这里应该调用发送验证码的接口
  // 模拟发送验证码
  MessagePlugin.success('验证码已发送')
  
  // 开始倒计时
  countdown.value = 60
  const timer = setInterval(() => {
    countdown.value--
    if (countdown.value <= 0) {
      clearInterval(timer)
    }
  }, 1000)
}

const onSubmit = async () => {
  const result = await formRef.value?.validate?.()
  if (result === true) {
    try {
      await userRegisterService(form.value)
      MessagePlugin.success('注册成功')
      router.push('/login')
    } catch (e) {
      MessagePlugin.error(e?.msg || e?.message || '注册失败，请重试')
    }
  }
}

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register-form {
  width: 100%;
}

.form-extras {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}
</style>