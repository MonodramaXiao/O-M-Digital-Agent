<template>
  <div class="chat-page">
    <!-- Header -->
    <div class="chat-header">
      <div class="header-left">
        <div class="logo-icon">
          <svg width="30" height="30" viewBox="0 0 36 36" fill="none">
            <rect width="36" height="36" rx="8" fill="#1677ff"/>
            <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div>
          <div class="logo-name">OM-DA</div>
          <div class="logo-sub">运维数字员工</div>
        </div>
        <div class="rag-status">
          <span class="status-dot"></span>
          RAG 知识库：在线
        </div>
      </div>
      <div class="header-actions">
        <el-button size="small" class="btn-outline" @click="$router.push('/ticket/new')">
          <el-icon><Tickets /></el-icon>&nbsp;提交工单
        </el-button>
        <el-button size="small" class="btn-outline" v-if="!auth.isLoggedIn" @click="$router.push('/login')">
          <el-icon><User /></el-icon>&nbsp;登录
        </el-button>
        <el-button size="small" class="btn-outline" v-if="auth.isOperator" @click="$router.push('/admin')">
          <el-icon><Setting /></el-icon>&nbsp;高级设置与管理
        </el-button>
        <el-button size="small" class="btn-outline" v-if="auth.isLoggedIn" @click="auth.logout(); $router.push('/login')">
          退出
        </el-button>
      </div>
    </div>

    <!-- Chat body -->
    <div class="chat-body" ref="bodyRef">
      <div v-for="(msg, i) in messages" :key="i" :class="['msg', msg.role]">

        <!-- AI message -->
        <template v-if="msg.role === 'assistant'">
          <div class="assistant-bubble">
            <div class="agent-avatar">
              <svg width="22" height="22" viewBox="0 0 36 36" fill="none">
                <rect width="36" height="36" rx="8" fill="#1677ff"/>
                <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </div>
            <div class="bubble-content">
              <div class="agent-label">OM-DA Agent</div>
              <div class="text" v-html="formatText(msg.content)"></div>

              <!-- Intent guide tabs (first message only) -->
              <div v-if="i === 0" class="intent-tabs">
                <div class="intent-label">请选择您遇到的问题类型：</div>
                <div class="intent-grid">
                  <div
                    v-for="intent in intents"
                    :key="intent.text"
                    class="intent-tag"
                    @click="sendIntent(intent.text)"
                  >
                    <span class="intent-icon">{{ intent.icon }}</span>{{ intent.text }}
                  </div>
                </div>
              </div>

              <!-- RAG reference panel -->
              <div v-if="msg.hasContext" class="rag-ref">
                <div class="rag-ref-header" @click="msg.refExpanded = !msg.refExpanded">
                  <el-icon><Reading /></el-icon>
                  <span>参考知识库</span>
                  <el-icon class="chevron" :class="{ expanded: msg.refExpanded }"><ArrowDown /></el-icon>
                </div>
                <div v-if="msg.refExpanded" class="rag-ref-body">
                  <div class="rag-ref-item">
                    <el-icon><Document /></el-icon>
                    已匹配私有知识库条目，回答基于 RAG 检索生成，可信度较高
                  </div>
                </div>
              </div>

              <!-- Feedback -->
              <div v-if="i > 0" class="feedback-row">
                <span class="feedback-label">回答是否有帮助？</span>
                <button
                  :class="['feedback-btn', { active: msg.feedback === 'yes' }]"
                  @click="setFeedback(msg, 'yes')"
                  :disabled="!!msg.feedback"
                >👍 有帮助</button>
                <button
                  :class="['feedback-btn', { active: msg.feedback === 'no' }]"
                  @click="setFeedback(msg, 'no')"
                  :disabled="!!msg.feedback"
                >👎 没帮助</button>
                <span v-if="msg.feedback === 'yes'" class="feedback-ok">感谢反馈！</span>
                <span v-if="msg.feedback === 'no'" class="feedback-fail">
                  已记录，建议您
                  <a class="link" @click="$router.push('/ticket/new')">提交工单</a>
                </span>
              </div>
            </div>
          </div>
        </template>

        <!-- User message -->
        <template v-else>
          <div class="user-bubble">
            <div class="user-text">{{ msg.content }}</div>
            <div class="user-avatar">👤</div>
          </div>
        </template>
      </div>

      <!-- Typing indicator -->
      <div v-if="loading" class="msg assistant">
        <div class="assistant-bubble">
          <div class="agent-avatar">
            <svg width="22" height="22" viewBox="0 0 36 36" fill="none">
              <rect width="36" height="36" rx="8" fill="#1677ff"/>
              <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="bubble-content">
            <div class="agent-label">OM-DA Agent</div>
            <div class="typing-indicator">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Quick shortcuts -->
    <div class="shortcuts-panel">
      <span class="shortcuts-label">常见问题：</span>
      <div class="shortcuts-list">
        <div
          v-for="s in shortcuts"
          :key="s"
          class="shortcut-tag"
          @click="sendShortcut(s)"
        >{{ s }}</div>
      </div>
    </div>

    <!-- Input -->
    <div class="chat-input">
      <el-input
        v-model="input"
        placeholder="输入您的运维问题，按 Enter 发送..."
        @keydown.enter.prevent="send"
        :disabled="loading"
        class="input-field"
      />
      <el-button type="primary" :loading="loading" @click="send" class="send-btn">
        发送
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { chatApi } from '../api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const messages = ref([
  {
    role: 'assistant',
    content: '您好！我是 OM-DA 运维数字员工，搭载 DEEPSEEK + RAG 私有知识库，可解答常见运维问题。如无法解答，系统将引导您提交工单由人工处理。',
    hasContext: false,
    refExpanded: false,
    feedback: null,
  },
])
const input = ref('')
const loading = ref(false)
const bodyRef = ref(null)

const intents = [
  { icon: '🔐', text: '账号问题' },
  { icon: '🌐', text: '网络问题' },
  { icon: '🖥️', text: '服务器问题' },
  { icon: '📋', text: '资产查询' },
  { icon: '🔔', text: '系统告警' },
  { icon: '👨‍💼', text: '转人工处理' },
]

const shortcuts = [
  '重置密码', 'VPN 连接失败', '服务器磁盘告警', '账号冻结解除',
  '邮件服务异常', '系统登录失败', '数据库连接超时', '网络不通',
]

function formatText(text) {
  return text.replace(/\n/g, '<br/>')
}

function setFeedback(msg, val) {
  msg.feedback = val
}

function sendIntent(text) {
  input.value = text
  send()
}

function sendShortcut(text) {
  input.value = text
  send()
}

async function send() {
  const q = input.value.trim()
  if (!q) return
  messages.value.push({ role: 'user', content: q })
  input.value = ''
  loading.value = true
  await nextTick()
  bodyRef.value?.scrollTo({ top: 99999, behavior: 'smooth' })
  try {
    const res = await chatApi.ask(q)
    messages.value.push({
      role: 'assistant',
      content: res.answer,
      hasContext: res.has_context || false,
      refExpanded: false,
      feedback: null,
    })
  } catch {
    messages.value.push({
      role: 'assistant',
      content: 'AI 服务暂时不可用，请提交工单由人工处理。',
      hasContext: false,
      refExpanded: false,
      feedback: null,
    })
  } finally {
    loading.value = false
    await nextTick()
    bodyRef.value?.scrollTo({ top: 99999, behavior: 'smooth' })
  }
}
</script>

<style scoped>
/* ===== Layout ===== */
.chat-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #07101f;
  color: #c8daf5;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

/* ===== Header ===== */
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 58px;
  background: #0b1528;
  border-bottom: 1px solid rgba(22,119,255,0.18);
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon { flex-shrink: 0; }

.logo-name {
  font-size: 16px;
  font-weight: 700;
  color: #e2ecff;
  letter-spacing: 1.5px;
}

.logo-sub {
  font-size: 11px;
  color: #3d5a80;
}

.rag-status {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  color: #2d9a62;
  background: rgba(0,185,107,0.08);
  border: 1px solid rgba(0,185,107,0.2);
  border-radius: 20px;
  padding: 3px 10px;
  margin-left: 4px;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #00b96b;
  box-shadow: 0 0 7px #00b96b;
  flex-shrink: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.btn-outline {
  background: transparent;
  border-color: rgba(22,119,255,0.25);
  color: #5882c0;
  font-size: 12px;
}

.btn-outline:hover {
  border-color: #1677ff;
  color: #4096ff;
  background: rgba(22,119,255,0.08);
}

/* ===== Chat body ===== */
.chat-body {
  flex: 1;
  overflow-y: auto;
  padding: 20px 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chat-body::-webkit-scrollbar { width: 4px; }
.chat-body::-webkit-scrollbar-track { background: transparent; }
.chat-body::-webkit-scrollbar-thumb { background: rgba(22,119,255,0.25); border-radius: 2px; }

.msg { display: flex; }
.msg.user { justify-content: flex-end; }
.msg.assistant { justify-content: flex-start; }

/* Assistant bubble */
.assistant-bubble {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 82%;
}

.agent-avatar { flex-shrink: 0; margin-top: 2px; }

.bubble-content {
  background: #0c1d38;
  border: 1px solid rgba(22,119,255,0.18);
  border-radius: 0 12px 12px 12px;
  padding: 12px 16px;
}

.agent-label {
  font-size: 11px;
  color: #2e5a96;
  font-weight: 600;
  letter-spacing: 0.5px;
  margin-bottom: 7px;
}

.text {
  font-size: 14px;
  line-height: 1.75;
  color: #b8d0f0;
}

/* User bubble */
.user-bubble {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  max-width: 65%;
}

.user-text {
  background: linear-gradient(135deg, #1677ff 0%, #0950d8 100%);
  border-radius: 12px 0 12px 12px;
  padding: 10px 14px;
  font-size: 14px;
  color: #fff;
  line-height: 1.65;
}

.user-avatar { font-size: 20px; flex-shrink: 0; }

/* ===== Intent tabs ===== */
.intent-tabs {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid rgba(22,119,255,0.14);
}

.intent-label {
  font-size: 12px;
  color: #3d5880;
  margin-bottom: 10px;
}

.intent-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.intent-tag {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 6px 12px;
  background: rgba(22,119,255,0.08);
  border: 1px solid rgba(22,119,255,0.22);
  border-radius: 8px;
  font-size: 12px;
  color: #6499d8;
  transition: all 0.2s;
  user-select: none;
}

.intent-tag:hover {
  background: rgba(22,119,255,0.18);
  border-color: #1677ff;
  color: #91c1ff;
}

.intent-icon { font-size: 14px; }

/* ===== RAG reference ===== */
.rag-ref {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid rgba(22,119,255,0.12);
}

.rag-ref-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #3b78c4;
  cursor: pointer;
  user-select: none;
}

.rag-ref-header:hover { color: #69b1ff; }

.chevron {
  margin-left: auto;
  transition: transform 0.2s;
}
.chevron.expanded { transform: rotate(180deg); }

.rag-ref-body {
  margin-top: 6px;
  padding: 8px 10px;
  background: rgba(22,119,255,0.06);
  border: 1px solid rgba(22,119,255,0.14);
  border-radius: 6px;
}

.rag-ref-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #3e6ba0;
}

/* ===== Feedback ===== */
.feedback-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid rgba(22,119,255,0.1);
}

.feedback-label {
  font-size: 12px;
  color: #A0A0A0;
}

.feedback-btn {
  padding: 2px 10px;
  height: 26px;
  font-size: 12px;
  background: transparent;
  border: 1px solid rgba(255,255,255,0.18);
  border-radius: 5px;
  color: #c0c8d8;
  cursor: pointer;
  transition: all 0.18s;
}

.feedback-btn:hover:not(:disabled) {
  border-color: #52c41a;
  color: #52c41a;
  background: rgba(82,196,26,0.1);
  box-shadow: 0 0 6px rgba(82,196,26,0.25);
}

.feedback-btn:last-of-type:hover:not(:disabled) {
  border-color: #faad14;
  color: #faad14;
  background: rgba(250,173,20,0.1);
  box-shadow: 0 0 6px rgba(250,173,20,0.25);
}

.feedback-btn.active {
  border-color: #1890FF;
  color: #FFFFFF;
  background: rgba(24,144,255,0.18);
  font-weight: 600;
}

.feedback-btn:disabled { opacity: 0.45; cursor: default; }

.feedback-ok { font-size: 12px; color: #2d9a62; }
.feedback-fail { font-size: 12px; color: #3e5e8a; }
.link { color: #4b82e0; cursor: pointer; }
.link:hover { color: #69b1ff; }

/* ===== Typing indicator ===== */
.typing-indicator {
  display: flex;
  gap: 5px;
  align-items: center;
  padding: 6px 0;
}

.typing-indicator span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #1677ff;
  animation: bounce 1.4s infinite ease-in-out both;
}

.typing-indicator span:nth-child(2) { animation-delay: 0.18s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.36s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0.55); opacity: 0.35; }
  40% { transform: scale(1); opacity: 1; }
}

/* ===== Shortcuts ===== */
.shortcuts-panel {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  background: #07101f;
  border-top: 1px solid rgba(22,119,255,0.1);
  overflow-x: auto;
  flex-shrink: 0;
}

.shortcuts-panel::-webkit-scrollbar { height: 2px; }
.shortcuts-panel::-webkit-scrollbar-thumb { background: rgba(22,119,255,0.25); border-radius: 1px; }

.shortcuts-label {
  font-size: 12px;
  color: #A0A0A0;
  white-space: nowrap;
  flex-shrink: 0;
}

.shortcuts-list {
  display: flex;
  gap: 7px;
  flex-wrap: nowrap;
}

.shortcut-tag {
  cursor: pointer;
  padding: 4px 11px;
  background: rgba(24,144,255,0.12);
  border: 1px solid rgba(24,144,255,0.35);
  border-radius: 4px;
  font-size: 12px;
  color: #7ec8ff;
  white-space: nowrap;
  flex-shrink: 0;
  transition: all 0.18s;
  user-select: none;
}

.shortcut-tag:hover {
  background: rgba(24,144,255,0.25);
  border-color: #1890FF;
  color: #FFFFFF;
  box-shadow: 0 0 8px rgba(24,144,255,0.3);
}

/* ===== Input area ===== */
.chat-input {
  display: flex;
  gap: 10px;
  padding: 12px 16px;
  background: #0b1528;
  border-top: 1px solid rgba(22,119,255,0.14);
  flex-shrink: 0;
}

.chat-input :deep(.el-input__wrapper) {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(22,119,255,0.18);
  box-shadow: none;
  border-radius: 8px;
}

.chat-input :deep(.el-input__wrapper:hover) {
  border-color: rgba(22,119,255,0.4);
}

.chat-input :deep(.el-input__wrapper.is-focus) {
  border-color: #1677ff;
  box-shadow: 0 0 0 2px rgba(22,119,255,0.14);
}

.chat-input :deep(.el-input__inner) {
  color: #e0eeff;
}

.chat-input :deep(.el-input__inner::placeholder) {
  color: #7a9cc0;
  opacity: 1;
}

.send-btn {
  background: linear-gradient(135deg, #1677ff 0%, #0950d8 100%);
  border: none;
  font-size: 14px;
  padding: 0 22px;
  border-radius: 8px;
  flex-shrink: 0;
}

.send-btn:hover {
  background: linear-gradient(135deg, #4096ff 0%, #1677ff 100%);
}
</style>
