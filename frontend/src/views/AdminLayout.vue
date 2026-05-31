<template>
  <el-container style="height:100vh">
    <el-aside width="220px" class="admin-aside">
      <div class="sidebar-logo">
        <div class="logo-icon">
          <svg width="26" height="26" viewBox="0 0 36 36" fill="none">
            <rect width="36" height="36" rx="8" fill="#1677ff"/>
            <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div>
          <div class="logo-name">OM-DA</div>
          <div class="logo-sub">管理控制台</div>
        </div>
      </div>

      <el-menu
        router
        background-color="transparent"
        text-color="#A0A0A0"
        active-text-color="#FFFFFF"
        :default-active="$route.path"
        class="admin-menu"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataAnalysis /></el-icon><span>概览仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/admin/tickets">
          <el-icon><Tickets /></el-icon><span>工单管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/kb">
          <el-icon><Reading /></el-icon><span>高级知识库</span>
        </el-menu-item>
        <el-menu-item index="/admin/users" v-if="auth.isAdmin">
          <el-icon><Lock /></el-icon><span>账号安全</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <span class="sys-dot"></span>
        <span class="sys-label">系统运行中</span>
      </div>
    </el-aside>

    <el-container>
      <el-header class="admin-header">
        <span class="welcome-text">
          <el-icon><UserFilled /></el-icon>
          &nbsp;{{ auth.user?.full_name || auth.user?.username }}
          <el-tag
            size="small"
            :type="auth.isAdmin ? 'danger' : 'warning'"
            style="margin-left:10px"
          >{{ auth.isAdmin ? '管理员' : '运维人员' }}</el-tag>
        </span>
        <div style="display:flex;gap:8px;align-items:center">
          <el-tooltip :content="isDark ? '切换亮色模式' : '切换暗色模式'" placement="bottom">
            <el-button size="small" class="theme-btn" @click="toggleTheme">
              <span style="font-size:15px">{{ isDark ? '☀️' : '🌙' }}</span>
            </el-button>
          </el-tooltip>
          <el-button size="small" class="header-btn" @click="$router.push('/chat')">
            <el-icon><ChatDotRound /></el-icon>&nbsp;前台问答
          </el-button>
          <el-button size="small" class="header-btn" @click="logout">退出</el-button>
        </div>
      </el-header>
      <el-main class="admin-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '../stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()
const isDark = ref(true)

function toggleTheme() {
  isDark.value = !isDark.value
  document.body.classList.toggle('light-mode', !isDark.value)
}

function logout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.admin-aside {
  background: #060e20;
  border-right: 1px solid rgba(22,119,255,0.14);
  display: flex;
  flex-direction: column;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 20px 16px;
  border-bottom: 1px solid rgba(22,119,255,0.12);
}

.logo-name {
  font-size: 16px;
  font-weight: 700;
  color: #e2ecff;
  letter-spacing: 2px;
}

.logo-sub {
  font-size: 10px;
  color: #6888b0;
  margin-top: 2px;
}

.admin-menu {
  border-right: none;
  flex: 1;
  padding: 8px 0;
}

.admin-menu :deep(.el-menu-item) {
  height: 46px;
  line-height: 46px;
  margin: 2px 8px;
  border-radius: 8px;
  padding: 0 12px !important;
  font-size: 13px;
}

.admin-menu :deep(.el-menu-item:hover) {
  background: rgba(24,144,255,0.15) !important;
  color: #FFFFFF !important;
}

.admin-menu :deep(.el-menu-item.is-active) {
  background: rgba(24,144,255,0.22) !important;
  color: #FFFFFF !important;
  border-left: 3px solid #1890FF;
  font-weight: 600;
}

.admin-menu :deep(.el-icon) {
  font-size: 16px;
  margin-right: 8px;
}

.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 14px 20px;
  border-top: 1px solid rgba(24,144,255,0.15);
  font-size: 11px;
  color: #A0A0A0;
}

.sys-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #00b96b;
  box-shadow: 0 0 6px #00b96b;
  flex-shrink: 0;
}

.admin-header {
  background: #0a1628;
  border-bottom: 1px solid rgba(22,119,255,0.14);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
}

.welcome-text {
  font-size: 14px;
  color: #FFFFFF;
  display: flex;
  align-items: center;
  font-weight: 500;
}

.header-btn {
  background: transparent;
  border-color: rgba(24,144,255,0.4);
  color: #FFFFFF;
  font-size: 12px;
  font-weight: 500;
}

.header-btn:hover {
  border-color: #1890FF;
  color: #FFFFFF;
  background: rgba(24,144,255,0.15);
}

.theme-btn {
  background: transparent;
  border-color: rgba(24,144,255,0.3);
  padding: 4px 8px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.theme-btn:hover {
  border-color: #1890FF;
  background: rgba(24,144,255,0.1);
}

.admin-main {
  background: var(--bg-base, #0A0E14);
  padding: 24px;
  overflow: auto;
}
</style>
