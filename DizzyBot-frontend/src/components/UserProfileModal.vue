    <template>
  <div class="modal-overlay" v-if="visible" @click="handleOverlayClick">
    <div class="modal-container" @click.stop>
      <div class="modal-header">
        <h3>个人信息</h3>
        <t-icon name="close" class="close-btn" @click="closeModal" />
      </div>
      
      <div class="modal-body">
        <!-- 用户头像区域 -->
        <div class="avatar-section">
          <div class="avatar-container">
            <img :src="localUserInfo.image_url || defaultAvatar" alt="用户头像" class="avatar-image" />
            <div class="avatar-overlay" @click="triggerFileInput">
              <t-icon name="camera" />
              <span>更换头像</span>
            </div>
          </div>
          <input 
            ref="fileInput" 
            type="file" 
            accept="image/*" 
            @change="handleAvatarChange" 
            style="display: none"
          />
        </div>

        <!-- 用户信息表单 -->
        <div class="form-section">
          <div class="form-group">
            <label>姓名</label>
            <t-input v-model="localUserInfo.name" disabled />
          </div>
          
          <div class="form-group">
            <label>手机号</label>
            <t-input v-model="localUserInfo.phone" disabled />
          </div>
          
          <div class="form-group">
            <label>身份证号</label>
            <t-input v-model="localUserInfo.idnumber" disabled />
          </div>
          
          <div class="form-group">
            <label>性别</label>
            <t-input v-model="localUserInfo.gender" disabled />
          </div>
          
          <div class="form-group">
            <label>年龄</label>
            <t-input 
              v-model="ageInput" 
              type="text"
              placeholder="请输入年龄（1-120岁）"
              @input="handleAgeInput"
              @blur="validateAge"
              :status="ageError ? 'error' : 'default'"
            />
            <div v-if="ageError" class="error-message">{{ ageError }}</div>
          </div>
          
          <div class="form-group">
            <label>地址</label>
            <t-textarea 
              v-model="localUserInfo.address" 
              placeholder="请输入详细地址"
              :maxlength="200"
            />
          </div>
        </div>
      </div>
      
      <div class="modal-footer">
        <t-button variant="outline" @click="closeModal">取消</t-button>
        <t-button theme="primary" @click="saveChanges" :loading="saving">保存</t-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import { MessagePlugin } from 'tdesign-vue-next'
import { updateUserAvatarService, updateUserAgeService, updateUserAddressService } from '@/api/user/user'

const props = defineProps({
  visible: {
    type: Boolean,
    default: false
  },
  userInfo: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:visible', 'refresh-user-info'])

const defaultAvatar = 'https://oss-lischolar-useinpicturestorage-cn-bejing.oss-cn-beijing.aliyuncs.com/default_avatar/user.png'
const fileInput = ref(null)
const saving = ref(false)
const localUserInfo = ref({})
const ageInput = ref('')
const ageError = ref('')

// 监听用户信息变化
watch(() => props.userInfo, (newVal) => {
  localUserInfo.value = { ...newVal }
  ageInput.value = newVal.age ? String(newVal.age) : ''
  ageError.value = ''
}, { immediate: true, deep: true })

// 关闭弹窗
const closeModal = () => {
  emit('update:visible', false)
}

// 点击遮罩关闭
const handleOverlayClick = () => {
  closeModal()
}

// 触发文件选择
const triggerFileInput = () => {
  fileInput.value?.click()
}

// 处理头像更改
const handleAvatarChange = (event) => {
  const file = event.target.files[0]
  if (!file) return

  // 检查文件类型
  if (!file.type.startsWith('image/')) {
    MessagePlugin.error('请选择图片文件')
    return
  }

  // 检查文件大小 (5MB)
  if (file.size > 5 * 1024 * 1024) {
    MessagePlugin.error('图片大小不能超过5MB')
    return
  }

  // 转换为base64
  const reader = new FileReader()
  reader.onload = (e) => {
    const base64 = e.target.result
    uploadAvatar(base64)
  }
  reader.readAsDataURL(file)
}

// 上传头像
const uploadAvatar = async (base64) => {
  try {
    const response = await updateUserAvatarService(base64)
    if (response.code === 200) {
      localUserInfo.value.image_url = response.data.image_url || base64
      MessagePlugin.success('头像更新成功')
      emit('refresh-user-info')
    } else {
      MessagePlugin.error(response.msg || '头像更新失败')
    }
  } catch (error) {
    console.error('头像更新失败:', error)
    MessagePlugin.error('头像更新失败')
  }
}

// 处理年龄输入
const handleAgeInput = (value) => {
  // 只允许输入数字
  const numericValue = value.replace(/[^0-9]/g, '')
  ageInput.value = numericValue
  
  // 清除之前的错误信息
  if (ageError.value) {
    ageError.value = ''
  }
  
  // 实时更新localUserInfo中的年龄
  if (numericValue) {
    const age = parseInt(numericValue)
    if (age >= 1 && age <= 120) {
      localUserInfo.value.age = age
    }
  } else {
    localUserInfo.value.age = null
  }
}

// 验证年龄
const validateAge = () => {
  const age = parseInt(ageInput.value)
  
  if (!ageInput.value) {
    ageError.value = '请输入年龄'
    return false
  }
  
  if (isNaN(age)) {
    ageError.value = '请输入有效的数字'
    return false
  }
  
  if (age < 1 || age > 120) {
    ageError.value = '年龄必须在1-120岁之间'
    return false
  }
  
  ageError.value = ''
  localUserInfo.value.age = age
  return true
}

// 保存更改
const saveChanges = async () => {
  // 验证年龄
  if (ageInput.value && !validateAge()) {
    return
  }
  
  saving.value = true
  
  try {
    const promises = []
    
    // 检查年龄是否有变化
    if (localUserInfo.value.age !== props.userInfo.age) {
      if (!localUserInfo.value.age) {
        MessagePlugin.error('请输入有效的年龄')
        saving.value = false
        return
      }
      promises.push(updateUserAgeService(localUserInfo.value.age))
    }
    
    // 检查地址是否有变化
    if (localUserInfo.value.address !== props.userInfo.address) {
      promises.push(updateUserAddressService(localUserInfo.value.address))
    }
    
    if (promises.length === 0) {
      MessagePlugin.info('没有需要保存的更改')
      saving.value = false
      return
    }
    
    // 并发执行所有更新请求
    const results = await Promise.all(promises)
    
    // 检查所有请求是否成功
    const allSuccess = results.every(result => result.code === 200)
    
    if (allSuccess) {
      MessagePlugin.success('信息更新成功')
      emit('refresh-user-info')
      closeModal()
    } else {
      MessagePlugin.error('部分信息更新失败，请重试')
    }
    
  } catch (error) {
    console.error('保存失败:', error)
    MessagePlugin.error('保存失败，请重试')
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  backdrop-filter: blur(4px);
}

.modal-container {
  background: #ffffff;
  border-radius: 0px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
  animation: modalSlideIn 0.3s ease-out;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(-20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid #e7ebf3;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1a1f36;
}

.close-btn {
  font-size: 20px;
  color: #5e6a7d;
  cursor: pointer;
  transition: color 0.2s ease;
}

.close-btn:hover {
  color: #1a1f36;
}

.modal-body {
  padding: 24px;
  max-height: 60vh;
  overflow-y: auto;
}

/* 头像区域 */
.avatar-section {
  display: flex;
  justify-content: center;
  margin-bottom: 32px;
}

.avatar-container {
  position: relative;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  cursor: pointer;
  border: 3px solid #e7ebf3;
  transition: border-color 0.3s ease;
}

.avatar-container:hover {
  border-color: #165dff;
}

.avatar-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
  color: white;
  font-size: 12px;
  gap: 4px;
}

.avatar-container:hover .avatar-overlay {
  opacity: 1;
}

/* 表单区域 */
.form-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-size: 14px;
  font-weight: 500;
  color: #1a1f36;
}

/* 错误信息样式 */
.error-message {
  font-size: 12px;
  color: #e34d59;
  margin-top: 4px;
  line-height: 1.4;
}

/* 弹窗底部 */
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid #e7ebf3;
  background: #f8f9fa;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .modal-container {
    width: 95%;
    margin: 20px;
  }
  
  .modal-body {
    padding: 20px;
  }
  
  .avatar-container {
    width: 80px;
    height: 80px;
  }
}
</style>