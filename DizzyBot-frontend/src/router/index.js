import { defineAsyncComponent } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { useTokenStore } from '@/stores/token'

const router = createRouter(
    {
        history: createWebHistory(),
        routes: [
            {
                path: '/',
                redirect: '/login'
            },
            {
                path: '/login',
                name: '登录',
                component: () => import('@/views/login/index.vue'),
                meta: {
                    title: '登录',
                    hidden: false
                }
            },
            {
                path: '/register',
                name: '注册',
                component: () => import('@/views/register/index.vue'),
                meta: {
                    title: '注册',
                    hidden: false
                }
            },
            {
                path: '/home',
                name: '主页',
                component: () => import('@/views/home/index.vue'),
                meta: {
                    title: '主页',
                    hidden: false
                }
            },
            {
                path: '/question',
                name: '问诊',
                component: () => import('@/views/question/index.vue'),
                meta: {
                    title: '智能语音问诊',
                    hidden: false
                }
            },
            {
                path: '/form',
                name: '表单',
                component: () => import('@/views/form/index.vue'),
                meta: {
                    title: '问卷',
                    hidden: false
                }
            },
			{
				path: '/file',
				name: '文件',
				component: () => import('@/views/file/index.vue'),
				meta: {
					title: '问诊历史',
					hidden: false
				}
			},
			{
				path:'/registration',
				name: '挂号',
				component: () => import('@/views/registration/index.vue'),
				meta: {
					title: '挂号',
					hidden: false
				}
			},
            {
                path: '/test',
                name: '测试',
                component: () => import('@/views/test/index.vue'),
                meta: {
                    title: '测试',
                    hidden: false
                }
            },
            {
                path: '/admin/login',
                name: '管理员登录',
                component: () => import('@/views/admin/login.vue'),
                meta: {
                    title: '管理员登录',
                    hidden: false
                }
            },
            {
                path: '/admin',
                name: '管理员',
                component: () => import('@/views/admin/index.vue'),
                meta: {
                    title: '管理员后台',
                    hidden: false,
                    requiresAuth: true
                }
            },
            {
                path: '/404',
                name: '404',
                component: () => import('@/views/404/index.vue'),
                meta: {
                    title: '页面未找到',
                    hidden: true
                }
            },
            {
                path: '/:pathMatch(.*)*',
                redirect: '/404'
            }
        ]
    }
)
// 路由守卫，动态设置页面标题和权限验证
router.beforeEach((to, from, next) => {
    if (to.meta.title) {
        document.title = to.meta.title
    }
    
    // 检查是否需要管理员权限
    if (to.meta.requiresAuth) {
        const tokenStore = useTokenStore()
        if (!tokenStore.token) {
            // 没有token，跳转到管理员登录页
            next('/admin/login')
            return
        }
    }
    
    next()
})
export default router