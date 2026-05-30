<template>
  <div class="file-actions-container">
    <!-- 文件信息展示 -->
    <div class="file-info">
      <div class="file-icon">
        <t-icon :name="fileIcon" size="48px" />
      </div>
      <div class="file-details">
        <h3 class="file-name">{{ fileName }}</h3>
        <p class="file-type">{{ fileTypeText }}</p>
      </div>
    </div>
    
    <!-- 操作按钮 -->
    <div class="action-buttons">
      <t-button theme="primary" @click="downloadFile" :loading="downloading">
        <t-icon name="download" />
        下载文件
      </t-button>
      <t-button theme="danger" variant="outline" @click="deleteFile" :loading="deleting">
        <t-icon name="delete" />
        删除文件
      </t-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { MessagePlugin } from 'tdesign-vue-next'

const props = defineProps({
  fileUrl: {
    type: String,
    required: true
  },
  fileType: {
    type: String,
    required: true,
    validator: (value) => ['pdf', 'word'].includes(value)
  },
  fileName: {
    type: String,
    default: '未知文件'
  },
  fileId: {
    type: [String, Number],
    required: true
  }
})

const emit = defineEmits(['delete'])

const downloading = ref(false)
const deleting = ref(false)

// 文件图标计算
const fileIcon = computed(() => {
  switch (props.fileType) {
    case 'pdf':
      return 'file-pdf'
    case 'word':
      return 'file-word'
    default:
      return 'file'
  }
})

// 文件类型文本
const fileTypeText = computed(() => {
  switch (props.fileType) {
    case 'pdf':
      return 'PDF 文档'
    case 'word':
      return 'Word 文档'
    default:
      return '未知类型'
  }
})

// 下载文件
const downloadFile = async () => {
  try {
    downloading.value = true
    
    const link = document.createElement('a')
    link.href = props.fileUrl
    link.download = props.fileName
    link.target = '_blank'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    
    MessagePlugin.success('开始下载文件')
  } catch (err) {
    console.error('下载失败:', err)
    MessagePlugin.error('下载失败，请稍后重试')
  } finally {
    downloading.value = false
  }
}

// 删除文件
const deleteFile = async () => {
  try {
    deleting.value = true
    
    // 触发删除事件，由父组件处理具体的删除逻辑
    emit('delete', props.fileId)
    
  } catch (err) {
    console.error('删除失败:', err)
    MessagePlugin.error('删除失败，请稍后重试')
  } finally {
    deleting.value = false
  }
}
</script>

<style scoped>
.file-actions-container {
  width: 100%;
  max-width: 500px;
  margin: 0 auto;
  padding: 32px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  border: 1px solid #e9ecef;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid #f1f3f4;
}

.file-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 80px;
  height: 80px;
  background: #f8f9fa;
  border-radius: 12px;
  color: #165dff;
  flex-shrink: 0;
}

.file-details {
  flex: 1;
  min-width: 0;
}

.file-name {
  margin: 0 0 8px 0;
  font-size: 20px;
  font-weight: 600;
  color: #1a1f36;
  word-break: break-word;
  line-height: 1.3;
}

.file-type {
  margin: 0;
  font-size: 14px;
  color: #6c757d;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  gap: 16px;
  justify-content: center;
}

.action-buttons .t-button {
  min-width: 120px;
  height: 44px;
  font-weight: 500;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.action-buttons .t-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .file-actions-container {
    padding: 24px;
    margin: 16px;
  }
  
  .file-info {
    gap: 16px;
    margin-bottom: 24px;
  }
  
  .file-icon {
    width: 60px;
    height: 60px;
  }
  
  .file-icon .t-icon {
    font-size: 36px !important;
  }
  
  .file-name {
    font-size: 18px;
  }
  
  .action-buttons {
    flex-direction: column;
    gap: 12px;
  }
  
  .action-buttons .t-button {
    width: 100%;
    min-width: auto;
  }
}

@media (max-width: 480px) {
  .file-actions-container {
    padding: 20px;
    margin: 12px;
  }
  
  .file-info {
    gap: 12px;
    margin-bottom: 20px;
  }
  
  .file-icon {
    width: 50px;
    height: 50px;
  }
  
  .file-icon .t-icon {
    font-size: 28px !important;
  }
  
  .file-name {
    font-size: 16px;
  }
  
  .file-type {
    font-size: 13px;
  }
}
</style>