<template>
  <div class="circular-menu-container">
    <!-- 背景遮罩 -->
    <div class="menu-backdrop" :class="{ active: props.isMenuOpen }"></div>
    
    <!-- 环形菜单项 -->
    <div class="circular-menu" :class="{ open: props.isMenuOpen }">
      <div 
        v-for="(item, index) in menuItems" 
        :key="index"
        class="menu-item"
        :style="getMenuItemStyle(index)"
        @click="props.isMenuOpen ? handleMenuClick(item) : null"
      >
        <div class="menu-item-content">
          <component :is="item.icon" class="menu-icon-svg" />
          <span class="tooltip">{{ item.label }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { 
  EditIcon, 
  ChatIcon, 
  FolderIcon 
} from 'tdesign-icons-vue-next'

const router = useRouter()

// 接收外部props
const props = defineProps({
  isMenuOpen: {
    type: Boolean,
    default: false
  }
})

// 定义emit事件
const emit = defineEmits(['close-menu'])

// 菜单项配置
const menuItems = [
  { icon: EditIcon, label: '头痛信息收集', action: 'form', route: '/form' },
  { icon: ChatIcon, label: '智能问诊', action: 'question', route: '/question' },
  { icon: FolderIcon, label: '历史诊断记录', action: 'file', route: '/file' }
]

// 计算菜单项位置 - 垂直排列
const getMenuItemStyle = (index) => {
  const spacing = 70 // 菜单项之间的间距
  const offsetY = (index - 1) * spacing // 中间项为基准点
  
  return {
    transform: `translateY(${offsetY}px)`,
    transitionDelay: `${index * 0.1}s`
  }
}

// 处理菜单点击
const handleMenuClick = (item) => {
  console.log('点击了菜单项:', item.action)
  
  // 路由跳转
  if (item.route) {
    router.push(item.route)
  }
  
  // 通知父组件关闭菜单
  emit('close-menu')
}
</script>

<style scoped>
.circular-menu-container {
  position: fixed;
  bottom: 200px;
  right: 200px;
  z-index: 1001; /* 确保在Live2D之上 */
  pointer-events: none; /* 让容器本身不阻挡点击事件 */
}

/* 背景遮罩 */
.menu-backdrop {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: radial-gradient(circle at 80% 80%, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 50%, transparent 70%);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: -1;
}

.menu-backdrop.active {
  opacity: 1;
}

/* 环形菜单 */
.circular-menu {
  position: relative;
  pointer-events: none; /* 默认禁用点击事件 */
}

.circular-menu.open {
  pointer-events: auto; /* 只有打开时才允许点击 */
}

.menu-item {
  position: absolute;
  width: 20px;
  height: 20px;
  background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(240, 248, 255, 0.9) 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.68, -0.55, 0.265, 1.55);
  transform: translateX(-100px) scale(0.8);
  opacity: 0;
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
  backdrop-filter: blur(15px);
  border: 2px solid rgba(102, 126, 234, 0.2);
  pointer-events: none; /* 默认禁用点击 */
}

.circular-menu.open .menu-item {
  transform: translateX(0) scale(1);
  opacity: 1;
  pointer-events: auto; /* 只有菜单打开时才允许点击 */
}

.menu-item:hover {
  background: linear-gradient(135deg, rgba(255, 255, 255, 1) 0%, rgba(102, 126, 234, 0.1) 100%);
  transform: translateX(10px) scale(1.1);
  box-shadow: 0 8px 30px rgba(102, 126, 234, 0.5);
  border-color: rgba(102, 126, 234, 0.6);
}

.menu-item-content {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.menu-icon-svg {
  font-size: 20px;
  color: #667eea;
  transition: color 0.3s ease;
}

.menu-item:hover .menu-icon-svg {
  color: #764ba2;
}

/* 工具提示 */
.tooltip {
  position: absolute;
  left: 70px;
  top: 50%;
  transform: translateY(-50%);
  background: rgba(0, 0, 0, 0.8);
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  white-space: nowrap;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s ease;
}

.tooltip::before {
  content: '';
  position: absolute;
  left: -5px;
  top: 50%;
  transform: translateY(-50%);
  border: 5px solid transparent;
  border-right-color: rgba(0, 0, 0, 0.8);
}

.menu-item:hover .tooltip {
  opacity: 1;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .circular-menu-container {
    bottom: 100px;
    right: 50px;
  }
  
  .menu-item {
    width: 45px;
    height: 45px;
  }
  
  .menu-icon-svg {
    font-size: 16px;
  }
  
  .tooltip {
    font-size: 10px;
    padding: 4px 8px;
  }
}
</style>