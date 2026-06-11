import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/confirm-name', component: () => import('../views/ConfirmName.vue'), meta: { requiresAuth: true } },
  { path: '/instructions', component: () => import('../views/Instructions.vue'), meta: { requiresAuth: true } },
  { path: '/exam', component: () => import('../views/Exam.vue'), meta: { requiresAuth: true } },
  { path: '/submitted', component: () => import('../views/Submitted.vue'), meta: { requiresAuth: true } },
  { path: '/:pathMatch(.*)*', redirect: '/login' },
]

const router = createRouter({
  history: createWebHistory('/student/'),
  routes,
})

router.beforeEach((to) => {
  const token = localStorage.getItem('student_token')
  if (to.meta.requiresAuth && !token) return '/login'
})

export default router
