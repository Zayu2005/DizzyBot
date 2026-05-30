<template>
	<div class="login-page">
		<div class="login-left">
			<BrandHeader />
			<LoginForm @submit="handleSubmit" />
		</div>

		<div class="login-right">
			<!-- 浮动医疗图标 -->
			<div class="medical-icons">
				<div class="medical-icon icon-1">
					<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
						<path
							d="M19 14C20.49 12.54 22 10.79 22 8.5C22 5.42 19.58 3 16.5 3C14.74 3 13.19 3.82 12.27 5.1C11.35 3.82 9.8 3 8.05 3C4.97 3 2.55 5.42 2.55 8.5C2.55 10.79 4.06 12.54 5.55 14L12.27 20.5L19 14Z"
							stroke="currentColor" stroke-width="2" />
					</svg>
				</div>
				<div class="medical-icon icon-2">
					<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
						<circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2" />
						<path d="M12 1v6m0 6v6m11-7h-6m-6 0H1" stroke="currentColor" stroke-width="2" />
					</svg>
				</div>
				<div class="medical-icon icon-3">
					<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
						<path d="M22 12h-4l-3 9L9 3l-3 9H2" stroke="currentColor" stroke-width="2" fill="none" />
					</svg>
				</div>
				<div class="medical-icon icon-4">
					<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
						<path d="M9 12l2 2 4-4" stroke="currentColor" stroke-width="2" />
						<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2" />
					</svg>
				</div>
			</div>

			<!-- 主要内容区域 -->
			<div class="hero-bg">
				<div class="hero-content">
					<div class="hero-title">DizzyBot</div>
					<div class="hero-subtitle">智能眩晕问诊数字人</div>
				</div>

				<!-- 人体轮廓和医疗元素 -->
				<div class="medical-illustration">
					<div class="human-silhouette">
						<svg viewBox="0 0 200 300" fill="none" xmlns="http://www.w3.org/2000/svg">
							<!-- 人体轮廓 -->
							<path
								d="M100 20C110 20 118 28 118 38C118 48 110 56 100 56C90 56 82 48 82 38C82 28 90 20 100 20Z"
								fill="rgba(64, 128, 255, 0.2)" stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" />
							<!-- 颈部 -->
							<rect x="95" y="56" width="10" height="20" fill="rgba(64, 128, 255, 0.2)"
								stroke="rgba(64, 128, 255, 0.4)" stroke-width="2" />
							<!-- 身体 -->
							<ellipse cx="100" cy="140" rx="35" ry="65" fill="rgba(64, 128, 255, 0.1)"
								stroke="rgba(64, 128, 255, 0.3)" stroke-width="2" />
							<!-- 内耳结构突出显示 -->
							<circle cx="88" cy="35" r="4" fill="rgba(31, 201, 172, 0.6)"
								stroke="rgba(31, 201, 172, 0.8)" stroke-width="2" />
							<circle cx="112" cy="35" r="4" fill="rgba(31, 201, 172, 0.6)"
								stroke="rgba(31, 201, 172, 0.8)" stroke-width="2" />
							<!-- 神经连接线 -->
							<path d="M88 35 Q100 45 112 35" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"
								fill="none" />
						</svg>
					</div>

					<!-- 数据波形 -->
					<div class="data-waves">
						<svg viewBox="0 0 300 60" fill="none" xmlns="http://www.w3.org/2000/svg">
							<path d="M0 30 Q75 10 150 30 T300 30" stroke="rgba(64, 128, 255, 0.6)" stroke-width="2"
								fill="none" class="wave-1" />
							<path d="M0 35 Q75 15 150 35 T300 35" stroke="rgba(31, 201, 172, 0.6)" stroke-width="2"
								fill="none" class="wave-2" />
							<path d="M0 25 Q75 5 150 25 T300 25" stroke="rgba(64, 128, 255, 0.4)" stroke-width="1"
								fill="none" class="wave-3" />
						</svg>
					</div>
				</div>
			</div>

			<!-- 装饰性粒子 -->
			<div class="particles">
				<div class="particle particle-1"></div>
				<div class="particle particle-2"></div>
				<div class="particle particle-3"></div>
				<div class="particle particle-4"></div>
				<div class="particle particle-5"></div>
			</div>
		</div>
	</div>
</template>

<script setup>
	import BrandHeader from '@/components/login/BrandHeader.vue'
	import LoginForm from '@/components/login/LoginForm.vue'
	import LocaleSwitcher from '@/components/login/LocaleSwitcher.vue'
	import '@/assets/style/login.css'
	// 加载提示组件
	import {
		Loading,
		LoadingPlugin
	} from 'tdesign-vue-next';
	// 导入接口
	import {
		userLoginService
	} from '@/api/user/login.js'
	import {
		useRouter
	} from 'vue-router'
	import {
		MessagePlugin
	} from 'tdesign-vue-next'
	import {
		useTokenStore
	} from '@/stores/token.js'
	// 创建路由实例用于跳转
	const router = useRouter()
	const tokenStore = useTokenStore()
	// 调用登录接口
	const handleSubmit = async (payload) => {
		LoadingPlugin(true)
		console.log('开始登录，发送数据:', { phone: payload.phone, password: '***' })
		try {
			const res = await userLoginService({
				phone: payload.phone,
				password: payload.password,
			})
			console.log('登录响应:', res)
			console.log('响应中的token:', res.data?.token)
			console.log('响应中的status:', res.data?.status)
			LoadingPlugin(false)
			// 检查token是否存在
			if (res.data?.token) {
				tokenStore.setToken(res.data.token)
				console.log('✓ Token已存储:', tokenStore.token)
				MessagePlugin.success('登录成功')
				//status为是否信息补全，将status通过路由传递给home页面，如果信息未补全，则强制补全信息
				const status = res.data.status
				console.log('即将跳转到/home，status:', status)
				// 延迟500ms后跳转，确保消息显示
				await new Promise(resolve => setTimeout(resolve, 500))
				await router.push({
					path: '/home',
					query: { status: status }
				})
				console.log('✓ 路由跳转已完成')
			} else {
				console.error('✗ 服务器未返回token')
				console.error('完整响应对象:', res)
				MessagePlugin.error('登录失败：未获取到认证信息')
			}
		} catch (e) {
			LoadingPlugin(false)
			console.error('✗ 登录错误:', e)
			console.error('错误响应:', e.response)
			console.error('完整错误:', e)
		}
	}
</script>