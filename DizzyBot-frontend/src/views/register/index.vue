<template>
  <div class="register-page">
    <div class="register-left">
      <div class="brand-header">
        <div class="brand-title">
          注册
          <span class="brand-strong">DizzyBot - 智能眩晕问诊数字人</span>
        </div>
        <div class="brand-subtitle">面向眩晕患者的智能辅助问诊与康复建议平台</div>
      </div>
      <RegisterForm />
    </div>

    <div class="register-right">
      <!-- 浮动医疗图标 - 注册主题 -->
      <div class="medical-icons">
        <div class="medical-icon icon-1">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" stroke="currentColor" stroke-width="2"/>
            <circle cx="12" cy="7" r="4" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="medical-icon icon-2">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" stroke="currentColor" stroke-width="2"/>
            <polyline points="14,2 14,8 20,8" stroke="currentColor" stroke-width="2"/>
            <line x1="16" y1="13" x2="8" y2="13" stroke="currentColor" stroke-width="2"/>
            <line x1="16" y1="17" x2="8" y2="17" stroke="currentColor" stroke-width="2"/>
            <polyline points="10,9 9,9 8,9" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="medical-icon icon-3">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" stroke="currentColor" stroke-width="2"/>
            <polyline points="22,4 12,14.01 9,11.01" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="medical-icon icon-4">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <div class="medical-icon icon-5">
          <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <polyline points="12,6 12,12 16,14" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
      </div>

      <!-- 主要内容区域 -->
      <div class="hero-bg">
        <div class="hero-content">
          <div class="welcome-badge">
          </div>
          <div class="hero-title">DizzyBot</div>
          <div class="hero-subtitle">智能眩晕问诊数字人</div>
          <div class="register-features">
           
          </div>
        </div>
        
        <!-- 医疗网络连接图 -->
        <div class="medical-network">
          <svg viewBox="0 0 300 200" fill="none" xmlns="http://www.w3.org/2000/svg">
            <!-- 中心节点 -->
            <circle cx="150" cy="100" r="20" fill="rgba(64, 128, 255, 0.3)" stroke="rgba(64, 128, 255, 0.6)" stroke-width="2"/>
            <!-- 周围节点 -->
            <circle cx="80" cy="60" r="12" fill="rgba(31, 201, 172, 0.3)" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"/>
            <circle cx="220" cy="60" r="12" fill="rgba(31, 201, 172, 0.3)" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"/>
            <circle cx="80" cy="140" r="12" fill="rgba(31, 201, 172, 0.3)" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"/>
            <circle cx="220" cy="140" r="12" fill="rgba(31, 201, 172, 0.3)" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"/>
            <!-- 连接线 -->
            <line x1="150" y1="100" x2="80" y2="60" stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" class="network-line"/>
            <line x1="150" y1="100" x2="220" y2="60" stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" class="network-line"/>
            <line x1="150" y1="100" x2="80" y2="140" stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" class="network-line"/>
            <line x1="150" y1="100" x2="220" y2="140" stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" class="network-line"/>
          </svg>
        </div>
      </div>

      <!-- 装饰性粒子 -->
      <div class="particles">
        <div class="particle particle-1"></div>
        <div class="particle particle-2"></div>
        <div class="particle particle-3"></div>
        <div class="particle particle-4"></div>
        <div class="particle particle-5"></div>
        <div class="particle particle-6"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import RegisterForm from '@/components/login/RegisterForm.vue'
import '@/assets/style/login.css'
</script>

<style scoped>
.register-page {
  display: flex;
  min-height: 100vh;
  background: #f7f8fb;
  align-items: center;
}

.register-left {
  width: 520px;
  padding: 64px 56px;
  background: #fff;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06);
  z-index: 2;
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.register-right {
  flex: 1;
  position: relative;
  overflow: hidden;
  background: radial-gradient(1000px 600px at 70% 40%, rgba(64, 128, 255, 0.18), transparent 60%),
              radial-gradient(800px 500px at 40% 70%, rgba(31, 201, 172, 0.18), transparent 60%),
              #f5f7ff;
  align-self: stretch;
}

.brand-header .brand-title {
  font-size: 28px;
  color: #1a1f36;
  font-weight: 600;
}

.brand-header .brand-title .brand-strong {
  color: #165dff;
}

.brand-header .brand-subtitle {
  margin-top: 8px;
  color: #5e6a7d;
  font-size: 14px;
}

.hero-bg {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  gap: 30px;
}

.hero-content {
  z-index: 3;
}

.welcome-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.9);
  padding: 8px 16px;
  border-radius: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
  animation: welcomePulse 2s ease-in-out infinite;
}

.welcome-badge svg {
  width: 20px;
  height: 20px;
}

.welcome-badge span {
  font-size: 14px;
  font-weight: 600;
  color: #1a1f36;
}

.hero-title {
  font-size: 64px;
  font-weight: 800;
  letter-spacing: 1px;
  color: #1a1f36;
  text-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
  animation: titleGlow 3s ease-in-out infinite;
}

.hero-subtitle {
  margin-top: 8px;
  font-size: 18px;
  color: #5e6a7d;
}

.register-features {
  display: flex;
  gap: 24px;
  margin-top: 24px;
  justify-content: center;
}

.feature-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  animation: featureFloat 4s ease-in-out infinite;
}

.feature-item:nth-child(2) {
  animation-delay: 1s;
}

.feature-item:nth-child(3) {
  animation-delay: 2s;
}

.feature-icon {
  font-size: 24px;
}

.feature-item span {
  font-size: 12px;
  color: #5e6a7d;
  font-weight: 500;
}

/* 医疗图标装饰 - 注册主题 */
.medical-icons {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 1;
}

.medical-icon {
  position: absolute;
  width: 36px;
  height: 36px;
  color: rgba(64, 128, 255, 0.6);
  animation: registerFloat 8s ease-in-out infinite;
}

.medical-icon svg {
  width: 100%;
  height: 100%;
}

.medical-icon.icon-1 {
  top: 12%;
  left: 18%;
  animation-delay: 0s;
  color: rgba(31, 201, 172, 0.7);
}

.medical-icon.icon-2 {
  top: 18%;
  right: 22%;
  animation-delay: 1.6s;
  color: rgba(64, 128, 255, 0.7);
}

.medical-icon.icon-3 {
  bottom: 28%;
  left: 16%;
  animation-delay: 3.2s;
  color: rgba(31, 201, 172, 0.6);
}

.medical-icon.icon-4 {
  bottom: 22%;
  right: 18%;
  animation-delay: 4.8s;
  color: rgba(64, 128, 255, 0.6);
}

.medical-icon.icon-5 {
  top: 45%;
  left: 8%;
  animation-delay: 6.4s;
  color: rgba(31, 201, 172, 0.5);
}

/* 医疗网络图 */
.medical-network {
  width: 200px;
  height: 130px;
  z-index: 2;
}

.medical-network svg {
  width: 100%;
  height: 100%;
  filter: drop-shadow(0 2px 8px rgba(64, 128, 255, 0.2));
}

.network-line {
  animation: networkPulse 3s ease-in-out infinite;
}

/* 装饰性粒子 - 注册主题 */
.particles {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 1;
}

.particle {
  position: absolute;
  width: 3px;
  height: 3px;
  background: rgba(64, 128, 255, 0.4);
  border-radius: 50%;
  animation: registerParticleFloat 10s linear infinite;
}

.particle-1 {
  top: 8%;
  left: 28%;
  animation-delay: 0s;
  background: rgba(31, 201, 172, 0.5);
}

.particle-2 {
  top: 25%;
  right: 20%;
  animation-delay: 1.7s;
  background: rgba(64, 128, 255, 0.4);
}

.particle-3 {
  bottom: 35%;
  left: 22%;
  animation-delay: 3.4s;
  background: rgba(31, 201, 172, 0.3);
}

.particle-4 {
  bottom: 18%;
  right: 28%;
  animation-delay: 5.1s;
  background: rgba(64, 128, 255, 0.5);
}

.particle-5 {
  top: 55%;
  left: 45%;
  animation-delay: 6.8s;
  background: rgba(31, 201, 172, 0.4);
}

.particle-6 {
  top: 35%;
  right: 45%;
  animation-delay: 8.5s;
  background: rgba(64, 128, 255, 0.3);
}

/* 动画效果 - 注册主题 */
@keyframes registerFloat {
  0%, 100% {
    transform: translateY(0px) rotate(0deg) scale(1);
  }
  33% {
    transform: translateY(-15px) rotate(3deg) scale(1.05);
  }
  66% {
    transform: translateY(-8px) rotate(-2deg) scale(0.95);
  }
}

@keyframes welcomePulse {
  0%, 100% {
    transform: scale(1);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  }
  50% {
    transform: scale(1.05);
    box-shadow: 0 6px 20px rgba(31, 201, 172, 0.2);
  }
}

@keyframes titleGlow {
  0%, 100% {
    text-shadow: 0 6px 24px rgba(0, 0, 0, 0.08);
  }
  50% {
    text-shadow: 0 6px 24px rgba(64, 128, 255, 0.2), 0 0 30px rgba(31, 201, 172, 0.1);
  }
}

@keyframes featureFloat {
  0%, 100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-8px);
  }
}

@keyframes networkPulse {
  0%, 100% {
    stroke-opacity: 0.4;
    stroke-width: 2;
  }
  50% {
    stroke-opacity: 0.8;
    stroke-width: 3;
  }
}

@keyframes registerParticleFloat {
  0% {
    transform: translateY(0px) translateX(0px) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-120px) translateX(30px) rotate(180deg);
    opacity: 0;
  }
}

/* 响应式设计 */
@media (max-width: 960px) {
  .register-page {
    flex-direction: column;
    align-items: stretch;
  }
  
  .register-left {
    width: 100%;
    box-shadow: none;
  }
  
  .register-right {
    min-height: 40vh;
  }
  
  .register-features {
    flex-direction: column;
    gap: 12px;
  }
  
  .hero-title {
    font-size: 48px;
  }
  
  .medical-network {
    width: 150px;
    height: 100px;
  }
}
</style>