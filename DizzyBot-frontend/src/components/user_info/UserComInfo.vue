<template>
  <div v-if="showDialog" class="user-info-overlay">
    <div class="user-info-dialog">
      <div class="dialog-header">
        <h3>完善个人信息</h3>
        <p class="dialog-subtitle">为了更好地为您服务，请完善以下必要信息</p>
      </div>
      
      <Form
        ref="formRef"
        :data="form"
        :rules="rules"
        label-width="80px"
        class="user-info-form"
        @submit.prevent="onSubmit"
      >
        <FormItem label="姓名" name="name">
          <Input 
            v-model="form.name" 
            size="large" 
            placeholder="请输入真实姓名"
            clearable
          />
        </FormItem>

        <FormItem label="年龄" name="age">
          <InputNumber 
            v-model="form.age" 
            size="large" 
            placeholder="请输入年龄"
            :min="1"
            :max="120"
            style="width: 100%"
          />
        </FormItem>

        <FormItem label="性别" name="gender">
          <RadioGroup v-model="form.gender" size="large">
            <Radio value="男">男</Radio>
            <Radio value="女">女</Radio>
          </RadioGroup>
        </FormItem>

        <FormItem label="身份证号" name="idnumber">
          <Input 
            v-model="form.idnumber" 
            size="large" 
            placeholder="请输入身份证号码"
            clearable
          />
        </FormItem>

        <FormItem label="地址" name="address">
          <Textarea 
            v-model="form.address" 
            size="large" 
            placeholder="请输入详细地址"
            :autosize="{ minRows: 2, maxRows: 4 }"
          />
        </FormItem>

        <div class="form-actions">
          <Button 
            theme="primary" 
            size="large" 
            block 
            :loading="submitting"
            @click="onSubmit"
          >
            {{ submitting ? '提交中...' : '完成' }}
          </Button>
        </div>
      </Form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, defineProps, defineEmits } from 'vue'
import { 
  Form, 
  FormItem, 
  Input, 
  InputNumber,
  Textarea,
  Button, 
  Radio,
  RadioGroup,
  MessagePlugin 
} from 'tdesign-vue-next'
import { completeUserInfoService } from '@/api/user/user.js'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:visible', 'success'])

const formRef = ref(null)
const submitting = ref(false)
const showDialog = ref(props.visible)

// 监听props变化
watch(() => props.visible, (newVal) => {
  showDialog.value = newVal
})

const form = ref({
  name: '',
  age: null,
  gender: '',
  idnumber: '',
  address: ''
})

const rules = {
  name: [
    { required: true, message: '请输入姓名', type: 'error' },
    { 
      min: 2, 
      max: 20, 
      message: '姓名长度应在2-20个字符之间', 
      type: 'error' 
    }
  ],
  age: [
    { required: true, message: '请输入年龄', type: 'error' },
    { 
      validator: (val) => {
        if (!val || val < 1 || val > 120) {
          return false;
        }
        return true;
      },
      message: '请输入有效的年龄(1-120岁)',
      type: 'error'
    }
  ],
  gender: [
    { required: true, message: '请选择性别', type: 'error' }
  ],
  idnumber: [
    { required: true, message: '请输入身份证号码', type: 'error' },
    { 
      validator: (val) => {
        const idReg = /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/;
        if (!idReg.test(val)) {
          return false;
        }
        return true;
      },
      message: '请输入正确的身份证号码',
      type: 'error'
    }
  ],
  address: [
    { required: true, message: '请输入地址', type: 'error' },
    { 
      min: 5, 
      max: 200, 
      message: '地址长度应在5-200个字符之间', 
      type: 'error' 
    }
  ]
}

const onSubmit = async () => {
  const result = await formRef.value?.validate?.()
  if (result === true) {
    submitting.value = true
    try {
      const res = await completeUserInfoService({
        name: form.value.name,
        age: form.value.age,
        gender: form.value.gender,
        idnumber: form.value.idnumber,
        address: form.value.address
      })
      
      MessagePlugin.success('信息补全成功！')
      showDialog.value = false
      emit('update:visible', false)
      emit('success')
    } catch (error) {
      console.error('信息补全失败:', error)
      MessagePlugin.error('信息补全失败，请重试')
    } finally {
      submitting.value = false
    }
  }
}
</script>

<style scoped>
.user-info-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(4px);
}

.user-info-dialog {
  background: white;
  border-radius: 12px;
  padding: 32px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.dialog-header {
  text-align: center;
  margin-bottom: 24px;
}

.dialog-header h3 {
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
}

.dialog-subtitle {
  margin: 0;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.5;
}

.user-info-form {
  margin-top: 24px;
}

.form-actions {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid #f3f4f6;
}

/* 表单项样式优化 */
:deep(.t-form-item) {
  margin-bottom: 20px;
}

:deep(.t-form-item__label) {
  font-weight: 500;
  color: #374151;
}

:deep(.t-input) {
  border-radius: 8px;
}

:deep(.t-textarea) {
  border-radius: 8px;
}

:deep(.t-radio-group) {
  display: flex;
  gap: 24px;
}

:deep(.t-radio) {
  margin-right: 0;
}

:deep(.t-button) {
  border-radius: 8px;
  font-weight: 500;
}

/* 响应式设计 */
@media (max-width: 640px) {
  .user-info-dialog {
    margin: 16px;
    padding: 24px;
    width: calc(100% - 32px);
  }
  
  .dialog-header h3 {
    font-size: 20px;
  }
}
</style>