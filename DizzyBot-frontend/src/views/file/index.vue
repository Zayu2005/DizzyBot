<template>
  <div class="file-management">
    <!-- 页面标题和导航 -->
    <div class="file-header">
      <div class="header-left">
        <t-button 
          theme="default" 
          variant="outline"
          @click="goHome"
          class="back-button"
        >
          <t-icon name="chevron-left" />
          返回主页
        </t-button>
      </div>
      <div class="header-center">
        <h1>问诊历史</h1>
      </div>
      <div class="header-right">
        <!-- 占位，保持布局平衡 -->
      </div>
    </div>

    <!-- 智能问诊表列表 -->
    <div class="section-container">
      <div class="section-title">
        <t-icon name="file-pdf" class="section-icon" />
        智能问诊表
        <span class="file-count">({{ pdfFileList.length }})</span>
      </div>
      
      <div v-if="pdfFileList.length > 0" class="file-list">
        <div class="file-list-header">
          <div>类型</div>
          <div>文件名</div>
          <div>创建时间</div>
          <div>操作</div>
        </div>
        
        <div
          v-for="file in pdfFileList"
          :key="file.id"
          class="file-list-item"
        >
          <div class="file-icon pdf">PDF</div>
          <div class="file-name" :title="file.name">{{ file.name }}</div>
          <div class="file-date">{{ file.createTime }}</div>
          <div class="file-actions">
            <t-button
              theme="primary"
              variant="text"
              size="small"
              @click="downloadFile(file)"
            >
              下载
            </t-button>
            <t-popconfirm
              content="确定要删除这个文件吗？"
              @confirm="deleteFile(file)"
            >
              <t-button
                theme="danger"
                variant="text"
                size="small"
              >
                删除
              </t-button>
            </t-popconfirm>
          </div>
        </div>
      </div>
      
      <div v-else class="empty-state">
        <div class="empty-state-icon">📄</div>
        <div>暂无智能问诊表记录</div>
      </div>
    </div>

    <!-- 问诊收集表列表 -->
    <div class="section-container">
      <div class="section-title">
        <t-icon name="file-word" class="section-icon" />
        问诊收集表
        <span class="file-count">({{ wordFileList.length }})</span>
      </div>
      
      <div v-if="wordFileList.length > 0" class="file-list">
        <div class="file-list-header">
          <div>类型</div>
          <div>文件名</div>
          <div>创建时间</div>
          <div>操作</div>
        </div>
        
        <div
          v-for="file in wordFileList"
          :key="file.id"
          class="file-list-item"
        >
          <div class="file-icon word">DOC</div>
          <div class="file-name" :title="file.name">{{ file.name }}</div>
          <div class="file-date">{{ file.createTime }}</div>
          <div class="file-actions">
            <t-button
              theme="primary"
              variant="text"
              size="small"
              @click="downloadFile(file)"
            >
              下载
            </t-button>
            <t-popconfirm
              content="确定要删除这个文件吗？"
              @confirm="deleteFile(file)"
            >
              <t-button
                theme="danger"
                variant="text"
                size="small"
              >
                删除
              </t-button>
            </t-popconfirm>
          </div>
        </div>
      </div>
      
      <div v-else class="empty-state">
        <div class="empty-state-icon">📝</div>
        <div>暂无问诊收集表记录</div>
      </div>
    </div>


  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { MessagePlugin } from 'tdesign-vue-next'
import { getUserPdfUrlService, getUserWordUrlService, deleteUserPdfUrlService, deleteUserWordUrlService } from '@/api/user/file'

// 路由
const router = useRouter()

// 响应式数据
const pdfFiles = ref([])
const wordFiles = ref([])
const loading = ref(false)
const isFirstLoad = ref(true) // 标记是否首次加载

// 计算属性
const pdfFileList = computed(() => {
  return pdfFiles.value.map(item => ({
    id: item.pdf_id,
    name: extractFileName(item.pdf_url),
    url: item.pdf_url,
    createTime: item.pdf_create_time,
    type: 'pdf'
  })).sort((a, b) => new Date(b.createTime) - new Date(a.createTime))
})

const wordFileList = computed(() => {
  return wordFiles.value.map(item => ({
    id: item.word_id,
    name: extractFileName(item.word_url),
    url: item.word_url,
    createTime: item.word_create_time,
    type: 'word'
  })).sort((a, b) => new Date(b.createTime) - new Date(a.createTime))
})



// 方法
const extractFileName = (url) => {
  try {
    const urlObj = new URL(url)
    const pathname = urlObj.pathname
    const fileName = pathname.split('/').pop()
    return fileName || '未知文件'
  } catch {
    return '未知文件'
  }
}





const loadFiles = async () => {
	
  loading.value = true
  try {
    console.log('开始加载文件...')
    const [pdfRes, wordRes] = await Promise.all([
      getUserPdfUrlService(),
      getUserWordUrlService()
    ])
    
    console.log('PDF响应:', pdfRes)
    console.log('Word响应:', wordRes)
    
    if (pdfRes.code === 200) {
      pdfFiles.value = pdfRes.data || []
    }
    
    if (wordRes.code === 200) {
      wordFiles.value = wordRes.data || []
    }
  } catch (error) {
    console.error('加载文件失败:', error)
    MessagePlugin.error('加载文件失败，请稍后重试')
  } finally {
    loading.value = false
  }
}



const downloadFile = (file) => {
  console.log('下载文件:', file)
  try {
    const link = document.createElement('a')
    link.href = file.url
    link.download = file.name
    link.target = '_blank'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    MessagePlugin.success('开始下载文件')
  } catch (error) {
    console.error('下载失败:', error)
    MessagePlugin.error('下载失败，请手动下载')
  }
}

const deleteFile = async (file) => {
  try {
    let result
    if (file.type === 'pdf') {
      result = await deleteUserPdfUrlService(file.id)
    } else {
      result = await deleteUserWordUrlService(file.id)
    }
    
    if (result.code === 200) {
      MessagePlugin.success('文件删除成功')
      await loadFiles() // 重新加载文件列表
    } else {
      MessagePlugin.error(result.msg || '删除失败')
    }
  } catch (error) {
    console.error('删除文件失败:', error)
    MessagePlugin.error('删除文件失败，请稍后重试')
  }
}

const goHome = () => {
  router.push('/home')
}

// 生命周期
onMounted(async () => {
  // 检查是否是首次访问该页面
  const hasVisitedFilePage = sessionStorage.getItem('hasVisitedFilePage')
  
  if (!hasVisitedFilePage && isFirstLoad.value) {
    // 首次访问，标记已访问
    sessionStorage.setItem('hasVisitedFilePage', 'true')
    
    // 先加载数据
    await loadFiles()
    
    // 等待DOM更新完成后进行刷新
    await nextTick()
    
    // 延迟一小段时间确保样式完全加载
    setTimeout(() => {
      console.log('首次进入页面，执行自动刷新以修复排版问题')
      window.location.reload()
    }, 100)
  } else {
    // 非首次访问，正常加载
    isFirstLoad.value = false
    await loadFiles()
  }
})

// 页面卸载时清除标记，确保下次进入时重新触发首次加载逻辑
onUnmounted(() => {
  sessionStorage.removeItem('hasVisitedFilePage')
})

import '@/assets/style/file.css';

</script>

<style scoped>


</style>