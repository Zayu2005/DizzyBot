<template>
  <div class="not-found-page">
    <!-- 医疗背景装饰 -->
    <div class="medical-background">
      <div class="floating-dots">
        <div class="dot dot-1"></div>
        <div class="dot dot-2"></div>
        <div class="dot dot-3"></div>
        <div class="dot dot-4"></div>
        <div class="dot dot-5"></div>
      </div>
    </div>

    <!-- 主要内容 -->
    <div class="not-found-content">
      <!-- 404图标 -->
      <div class="error-icon">
        <div class="number-404">
          <span class="four">4</span>
          <span class="zero">0</span>
          <span class="four">4</span>
        </div>
        <div class="medical-cross">
          <div class="cross-horizontal"></div>
          <div class="cross-vertical"></div>
        </div>
      </div>

      <!-- 错误信息 -->
      <div class="error-info">
        <h1 class="error-title">页面未找到</h1>
        <p class="error-description">
          抱歉，您访问的页面不存在或已被移除
        </p>
        <p class="error-suggestion">
          请检查网址是否正确，或返回首页继续使用
        </p>
      </div>

      <!-- 操作按钮 -->
      <div class="error-actions">
        <t-button 
          theme="primary" 
          size="large" 
          @click="goHome"
          class="home-button"
        >
          <template #icon>
            <span class="home-icon">🏠</span>
          </template>
          返回首页
        </t-button>
        
        <t-button 
          theme="default" 
          size="large" 
          @click="goBack"
          class="back-button"
        >
          <template #icon>
            <span class="back-icon">↩️</span>
          </template>
          返回上页
        </t-button>
      </div>

      <!-- 快捷导航 -->
      <div class="quick-nav">
        <h3 class="nav-title">快捷导航</h3>
        <div class="nav-links">
          <router-link to="/login" class="nav-link">
            <span class="nav-icon">🔐</span>
            <span class="nav-text">用户登录</span>
          </router-link>
          <router-link to="/register" class="nav-link">
            <span class="nav-icon">📝</span>
            <span class="nav-text">用户注册</span>
          </router-link>
          <router-link to="/question" class="nav-link">
            <span class="nav-icon">🤖</span>
            <span class="nav-text">智能问诊</span>
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { Button as TButton } from 'tdesign-vue-next'

const router = useRouter()

// 返回首页
const goHome = () => {
  router.push('/login')
}

// 返回上一页
const goBack = () => {
  if (window.history.length > 1) {
    router.go(-1)
  } else {
    router.push('/login')
  }
}
</script>

<style scoped>
/* 页面容器 */
.not-found-page {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #4080ff 0%, #1fc5ac 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

/* 医疗背景装饰 */
.medical-background {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.floating-dots {
  position: relative;
  width: 100%;
  height: 100%;
}

.dot {
  position: absolute;
  width: 12px;
  height: 12px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  animation: dotFloat 6s ease-in-out infinite;
}

.dot-1 {
  top: 20%;
  left: 10%;
  animation-delay: 0s;
}

.dot-2 {
  top: 60%;
  left: 20%;
  animation-delay: 1s;
}

.dot-3 {
  top: 30%;
  right: 15%;
  animation-delay: 2s;
}

.dot-4 {
  bottom: 40%;
  right: 25%;
  animation-delay: 3s;
}

.dot-5 {
  bottom: 20%;
  left: 30%;
  animation-delay: 4s;
}

/* 主要内容 */
.not-found-content {
  text-align: center;
  color: white;
  z-index: 1;
  max-width: 600px;
  padding: 40px 20px;
}

/* 404图标 */
.error-icon {
  position: relative;
  margin-bottom: 40px;
}

.number-404 {
  font-size: 120px;
  font-weight: bold;
  line-height: 1;
  margin-bottom: 20px;
  text-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
}

.number-404 .four,
.number-404 .zero {
  display: inline-block;
  animation: numberPulse 2s ease-in-out infinite;
}

.number-404 .four:first-child {
  animation-delay: 0s;
}

.number-404 .zero {
  animation-delay: 0.3s;
  color: #1fc5ac;
}

.number-404 .four:last-child {
  animation-delay: 0.6s;
}

/* 医疗十字 */
.medical-cross {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 40px;
  height: 40px;
}

.cross-horizontal,
.cross-vertical {
  position: absolute;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 2px;
}

.cross-horizontal {
  width: 40px;
  height: 8px;
  top: 50%;
  left: 0;
  transform: translateY(-50%);
}

.cross-vertical {
  width: 8px;
  height: 40px;
  left: 50%;
  top: 0;
  transform: translateX(-50%);
}

/* 错误信息 */
.error-info {
  margin-bottom: 40px;
}

.error-title {
  font-size: 32px;
  font-weight: bold;
  margin: 0 0 16px 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.error-description {
  font-size: 18px;
  margin: 0 0 12px 0;
  color: rgba(255, 255, 255, 0.9);
}

.error-suggestion {
  font-size: 16px;
  margin: 0;
  color: rgba(255, 255, 255, 0.8);
}

/* 操作按钮 */
.error-actions {
  display: flex;
  gap: 16px;
  justify-content: center;
  margin-bottom: 40px;
  flex-wrap: wrap;
}

.home-button,
.back-button {
  min-width: 140px;
}

.home-icon,
.back-icon {
  margin-right: 8px;
}

/* 快捷导航 */
.quick-nav {
  margin-top: 40px;
}

.nav-title {
  font-size: 20px;
  font-weight: bold;
  margin: 0 0 20px 0;
  color: rgba(255, 255, 255, 0.9);
}

.nav-links {
  display: flex;
  gap: 20px;
  justify-content: center;
  flex-wrap: wrap;
}

.nav-link {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 20px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 12px;
  text-decoration: none;
  color: white;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.2);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.nav-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.nav-text {
  font-size: 14px;
  font-weight: 500;
}

/* 动画效果 */
@keyframes dotFloat {
  0%, 100% {
    transform: translateY(0px);
    opacity: 0.2;
  }
  50% {
    transform: translateY(-20px);
    opacity: 0.8;
  }
}

@keyframes numberPulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.05);
    opacity: 0.8;
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .not-found-content {
    padding: 20px 16px;
  }
  
  .number-404 {
    font-size: 80px;
  }
  
  .error-title {
    font-size: 24px;
  }
  
  .error-description {
    font-size: 16px;
  }
  
  .error-suggestion {
    font-size: 14px;
  }
  
  .error-actions {
    flex-direction: column;
    align-items: center;
  }
  
  .home-button,
  .back-button {
    width: 200px;
  }
  
  .nav-links {
    flex-direction: column;
    align-items: center;
  }
  
  .nav-link {
    width: 200px;
  }
}

@media (max-width: 480px) {
  .number-404 {
    font-size: 60px;
  }
  
  .error-title {
    font-size: 20px;
  }
  
  .medical-cross {
    width: 30px;
    height: 30px;
  }
  
  .cross-horizontal {
    width: 30px;
    height: 6px;
  }
  
  .cross-vertical {
    width: 6px;
    height: 30px;
  }
}
</style>