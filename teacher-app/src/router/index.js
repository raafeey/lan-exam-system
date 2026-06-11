import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../components/layout/AppShell.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'students', component: () => import('../views/Students.vue') },
      { path: 'papers', component: () => import('../views/papers/PaperList.vue') },
      { path: 'papers/create', component: () => import('../views/papers/PaperCreate.vue') },
      { path: 'papers/:id/edit', component: () => import('../views/papers/PaperCreate.vue') },
      { path: 'papers/import', component: () => import('../views/papers/PaperImport.vue') },
      { path: 'papers/:id', component: () => import('../views/papers/PaperDetail.vue') },
      { path: 'exams', component: () => import('../views/exams/ExamList.vue') },
      { path: 'exams/create', component: () => import('../views/exams/ExamCreate.vue') },
      { path: 'monitor', component: () => import('../views/Monitor.vue') },
      { path: 'grading', component: () => import('../views/grading/GradingHub.vue') },
      { path: 'grading/:recordId', component: () => import('../views/grading/GradingStudent.vue') },
      { path: 'results', component: () => import('../views/Results.vue') },
      { path: 'teachers', component: () => import('../views/Teachers.vue') },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/dashboard' },
]

const router = createRouter({
  history: createWebHistory('/teacher/'),
  routes,
})

router.beforeEach((to) => {
  const token = localStorage.getItem('teacher_token')
  if (to.meta.requiresAuth && !token) return '/login'
  if (to.path === '/login' && token) return '/dashboard'
})

export default router
