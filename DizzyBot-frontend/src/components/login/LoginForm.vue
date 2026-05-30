<template>
  <Form
    ref="formRef"
    :data="form"
    :rules="rules"
    label-width="0"
    class="login-form"
    @submit.prevent="onSubmit"
  >
    <FormItem name="phone">
      <Input v-model="form.phone" size="large" placeholder="手机号">
        <template #prefix>admin</template>
      </Input>
    </FormItem>

    <FormItem name="password">
      <Input v-model="form.password" type="password" size="large" placeholder="密码" />
    </FormItem>

    <div class="form-extras">
      <Checkbox v-model="form.rememberMe">记住我</Checkbox>
      <Link theme="primary" hover="color" @click="goToRegister">注册账号</Link>
    </div>

    <FormItem>
      <Button theme="primary" size="large" block @click="onSubmit">登录</Button>
    </FormItem>

    <div class="login-alt">
      <span class="muted">-AI生成仅供参考,具体情况请咨询专业医生-</span>
    </div>
  </Form>
</template>

<script setup>
import { ref } from 'vue'
import { Form, FormItem, Input, Button, Checkbox, Link, MessagePlugin } from 'tdesign-vue-next'
import { useRouter } from 'vue-router'

const formRef = ref(null)
const form = ref({
  phone: '',
  password: '',
  rememberMe: false,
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
  password: [{ required: true, message: '请输入密码', type: 'error' }],
}

const emit = defineEmits(['submit'])

const onSubmit = async () => {
  const result = await formRef.value?.validate?.()
  if (result === true) {
    emit('submit', { ...form.value })
  }
}

// 在 setup 中添加
const router = useRouter()

// 添加跳转方法
const goToRegister = () => {
  console.log("跳转注册")
  router.push('/register')
}
</script>