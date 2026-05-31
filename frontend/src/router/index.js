import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', redirect: '/chat' },
  { path: '/login', component: () => import('../views/LoginView.vue') },
  { path: '/register', component: () => import('../views/RegisterView.vue') },
  { path: '/chat', component: () => import('../views/ChatView.vue') },
  { path: '/ticket/new', component: () => import('../views/NewTicketView.vue') },
  {
    path: '/admin',
    component: () => import('../views/AdminLayout.vue'),
    meta: { requiresOperator: true },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', component: () => import('../views/admin/DashboardView.vue') },
      { path: 'tickets', component: () => import('../views/admin/TicketsView.vue') },
      { path: 'kb', component: () => import('../views/admin/KbView.vue') },
      { path: 'users', component: () => import('../views/admin/UsersView.vue'), meta: { requiresAdmin: true } },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (auth.token && !auth.user) {
    try { await auth.fetchMe() } catch { auth.logout() }
  }
  if (to.meta.requiresAdmin && !auth.isAdmin) return '/chat'
  if (to.meta.requiresOperator && !auth.isOperator) return '/login'
})

export default router
