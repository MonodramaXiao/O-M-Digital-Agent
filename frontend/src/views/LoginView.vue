<template>
  <div class="login-page">
    <div class="bg-grid"></div>
    <div class="bg-glow"></div>

    <div class="login-card">
      <div class="brand">
        <div class="brand-icon">
          <svg width="38" height="38" viewBox="0 0 36 36" fill="none">
            <rect width="36" height="36" rx="8" fill="#1677ff"/>
            <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div>
          <div class="brand-name">OM-DA</div>
          <div class="brand-sub">Operations &amp; Maintenance Digital Assistant</div>
        </div>
      </div>

      <el-form :model="form" @submit.prevent="submit" label-position="top" class="login-form">
        <el-form-item label="用户名">
          <el-input v-model="form.username" prefix-icon="User" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" prefix-icon="Lock" show-password placeholder="请输入密码" />
        </el-form-item>
        <el-button type="primary" native-type="submit" :loading="loading" class="login-btn">
          安全登录
        </el-button>
      </el-form>

      <div class="login-links">
        <router-link to="/register">注册新账号</router-link>
        <span class="link-divider">|</span>
        <router-link to="/chat">匿名自助问答</router-link>
      </div>

      <div class="system-info">
        <span class="online-dot"></span>
        系统运行正常 &nbsp;·&nbsp; OM-DA v1.0.0 &nbsp;·&nbsp; DEEPSEEK + RAG
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const form = reactive({ username: '', password: '' })
const loading = ref(false)

async function submit() {
  loading.value = true
  try {
    await auth.login(form.username, form.password)
    if (auth.isOperator) router.push('/admin')
    else router.push('/chat')
  } catch (e) {
    ElMessage.error(e?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: #060b18;
  position: relative;
  overflow: hidden;
}

.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(22,119,255,0.07) 1px, transparent 1px),
    linear-gradient(90deg, rgba(22,119,255,0.07) 1px, transparent 1px);
  background-size: 44px 44px;
  pointer-events: none;
}

.bg-glow {
  position: absolute;
  width: 700px;
  height: 700px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(22,119,255,0.13) 0%, transparent 70%);
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
}

.login-card {
  position: relative;
  z-index: 1;
  width: 420px;
  background: rgba(10, 18, 38, 0.88);
  border: 1px solid rgba(22,119,255,0.22);
  border-radius: 16px;
  padding: 44px 40px 36px;
  backdrop-filter: blur(14px);
  box-shadow: 0 8px 48px rgba(0,0,0,0.55), 0 0 0 1px rgba(22,119,255,0.08);
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 36px;
}

.brand-name {
  font-size: 24px;
  font-weight: 700;
  color: #e8edf8;
  letter-spacing: 3px;
}

.brand-sub {
  font-size: 11px;
  color: #3d5880;
  margin-top: 3px;
  letter-spacing: 0.3px;
}

.login-form :deep(.el-form-item__label) {
  color: #7a9ac4;
  font-size: 13px;
}

.login-form :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(22,119,255,0.18);
  box-shadow: none;
  border-radius: 8px;
}

.login-form :deep(.el-input__wrapper:hover) {
  border-color: rgba(22,119,255,0.45);
}

.login-form :deep(.el-input__wrapper.is-focus) {
  border-color: #1677ff;
  box-shadow: 0 0 0 2px rgba(22,119,255,0.18);
}

.login-form :deep(.el-input__inner) {
  color: #ccdaf5;
}

.login-form :deep(.el-input__prefix-icon) {
  color: #3d5880;
}

.login-btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
  margin-top: 10px;
  background: linear-gradient(135deg, #1677ff 0%, #0950d8 100%);
  border: none;
  border-radius: 8px;
  letter-spacing: 3px;
  font-weight: 600;
}

.login-btn:hover {
  background: linear-gradient(135deg, #4096ff 0%, #1677ff 100%);
}

.login-links {
  margin-top: 22px;
  text-align: center;
  font-size: 13px;
}

.login-links a {
  color: #4b7fd4;
  text-decoration: none;
}

.login-links a:hover { color: #69b1ff; }

.link-divider {
  margin: 0 12px;
  color: #1e2e48;
}

.system-info {
  margin-top: 28px;
  text-align: center;
  font-size: 11px;
  color: #2a3a5c;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
}

.online-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #00b96b;
  box-shadow: 0 0 7px #00b96b;
  flex-shrink: 0;
}
</style>
