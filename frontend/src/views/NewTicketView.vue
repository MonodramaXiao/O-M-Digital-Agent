<template>
  <div class="page">
    <div class="bg-grid"></div>

    <div class="ticket-card">
      <!-- Header -->
      <div class="card-header">
        <div class="header-left">
          <div class="logo-mini">
            <svg width="26" height="26" viewBox="0 0 36 36" fill="none">
              <rect width="36" height="36" rx="8" fill="#1677ff"/>
              <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div>
            <div class="card-title">提交运维工单</div>
            <div class="card-sub">OM-DA · 高级工单系统</div>
          </div>
        </div>
        <el-button size="small" class="btn-back" @click="$router.back()">
          <el-icon><ArrowLeft /></el-icon> 返回
        </el-button>
      </div>

      <!-- AI prefill notice -->
      <div class="ai-notice">
        <el-icon><MagicStick /></el-icon>
        &nbsp;运维助手已根据对话上下文智能预填充部分字段，请核对并补充信息
      </div>

      <el-form :model="form" label-position="top" @submit.prevent="submit" class="ticket-form">
        <div class="form-row">
          <el-form-item label="问题标题 *" class="col-full">
            <el-input v-model="form.title" placeholder="简要描述您的问题，例如：无法登录 OA 系统" />
          </el-form-item>
        </div>

        <div class="form-row two-col">
          <el-form-item label="优先级 *">
            <el-select v-model="form.priority" placeholder="请选择优先级">
              <el-option value="urgent" label="🔴 紧急" />
              <el-option value="high" label="🟠 高" />
              <el-option value="medium" label="🟡 中" />
              <el-option value="low" label="🟢 低" />
            </el-select>
          </el-form-item>
          <el-form-item label="影响业务">
            <el-select v-model="form.affectedSystem" placeholder="请选择影响范围">
              <el-option value="oa" label="OA 系统" />
              <el-option value="finance" label="财务系统" />
              <el-option value="production" label="生产系统" />
              <el-option value="network" label="网络基础设施" />
              <el-option value="all" label="全部系统" />
              <el-option value="other" label="其他" />
            </el-select>
          </el-form-item>
        </div>

        <div class="form-row">
          <el-form-item label="资产 ID / 服务器名">
            <el-input
              v-model="form.assetId"
              placeholder="例如：WEB-SERVER-01、192.168.1.100"
              prefix-icon="Monitor"
            />
          </el-form-item>
        </div>

        <div class="form-row">
          <el-form-item label="详细描述 *" class="col-full">
            <el-input
              v-model="form.description"
              type="textarea"
              :rows="5"
              placeholder="请详细描述问题现象、出现时间、已尝试的解决方法等"
            />
          </el-form-item>
        </div>

        <div class="form-row">
          <el-form-item label="联系方式">
            <el-input v-model="form.contact" placeholder="手机号或邮箱，方便运维人员回访" prefix-icon="Phone" />
          </el-form-item>
        </div>

        <!-- Attachment placeholder -->
        <div class="form-row">
          <el-form-item label="上传日志 / 截图">
            <div class="upload-area">
              <el-icon><Upload /></el-icon>
              <span>拖拽文件到此处，或 <em>点击上传</em></span>
              <span class="upload-hint">支持 .log .txt .png .jpg，单文件不超过 10MB</span>
            </div>
          </el-form-item>
        </div>

        <el-button type="primary" native-type="submit" :loading="loading" class="submit-btn">
          <el-icon><Tickets /></el-icon>&nbsp;&nbsp;提交工单
        </el-button>
      </el-form>
    </div>

    <!-- AI reply dialog -->
    <el-dialog v-model="dialogVisible" title="" width="580px" :close-on-click-modal="false" class="reply-dialog">
      <div class="dialog-header">
        <div class="dialog-agent-icon">
          <svg width="28" height="28" viewBox="0 0 36 36" fill="none">
            <rect width="36" height="36" rx="8" fill="#1677ff"/>
            <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div>
          <div class="dialog-title">OM-DA 智能回复</div>
          <div class="dialog-sub">基于 DEEPSEEK + RAG 知识库自动生成</div>
        </div>
      </div>
      <div class="dialog-body">{{ aiReply }}</div>
      <template #footer>
        <el-button class="btn-resolved" @click="dialogVisible=false; $router.push('/chat')">
          ✅ 问题已解决
        </el-button>
        <el-button type="primary" @click="dialogVisible=false">
          📋 工单已提交，等待人工处理
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { ticketApi } from '../api'

const form = reactive({
  title: '',
  description: '',
  contact: '',
  priority: 'medium',
  affectedSystem: '',
  assetId: '',
})
const loading = ref(false)
const dialogVisible = ref(false)
const aiReply = ref('')

const priorityLabel = { urgent: '紧急', high: '高', medium: '中', low: '低' }
const systemLabel = { oa: 'OA系统', finance: '财务系统', production: '生产系统', network: '网络基础设施', all: '全部系统', other: '其他' }

async function submit() {
  if (!form.title || !form.description) return ElMessage.warning('请填写标题和描述')
  loading.value = true

  // Prepend structured fields into description
  let fullDesc = ''
  if (form.priority) fullDesc += `[优先级: ${priorityLabel[form.priority] || form.priority}] `
  if (form.affectedSystem) fullDesc += `[影响业务: ${systemLabel[form.affectedSystem] || form.affectedSystem}] `
  if (form.assetId) fullDesc += `[资产: ${form.assetId}] `
  if (fullDesc) fullDesc += '\n\n'
  fullDesc += form.description

  try {
    const res = await ticketApi.create({
      title: form.title,
      description: fullDesc,
      contact: form.contact,
    })
    aiReply.value = res.ai_reply || '暂无 AI 建议，工单已记录，运维人员将尽快处理。'
    dialogVisible.value = true
    Object.assign(form, { title: '', description: '', contact: '', priority: 'medium', affectedSystem: '', assetId: '' })
  } catch (e) {
    const msg = e?.detail || e?.message || '提交失败，请检查网络或稍后重试'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #070f1e;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 32px 16px;
  position: relative;
  overflow: hidden;
}

.bg-grid {
  position: fixed;
  inset: 0;
  background-image:
    linear-gradient(rgba(22,119,255,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(22,119,255,0.05) 1px, transparent 1px);
  background-size: 44px 44px;
  pointer-events: none;
}

.ticket-card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 680px;
  background: rgba(10,18,38,0.88);
  border: 1px solid rgba(22,119,255,0.2);
  border-radius: 16px;
  padding: 32px;
  backdrop-filter: blur(12px);
  box-shadow: 0 8px 40px rgba(0,0,0,0.45);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.card-title {
  font-size: 18px;
  font-weight: 700;
  color: #e2ecff;
  letter-spacing: 0.5px;
}

.card-sub {
  font-size: 11px;
  color: #2e4870;
  margin-top: 2px;
}

.btn-back {
  background: transparent;
  border-color: rgba(22,119,255,0.25);
  color: #4b6a9a;
  font-size: 12px;
}

.btn-back:hover {
  border-color: #1677ff;
  color: #4096ff;
  background: rgba(22,119,255,0.08);
}

.ai-notice {
  display: flex;
  align-items: center;
  padding: 10px 14px;
  background: rgba(22,119,255,0.08);
  border: 1px solid rgba(22,119,255,0.2);
  border-radius: 8px;
  font-size: 13px;
  color: #4b7fd4;
  margin-bottom: 24px;
}

.ticket-form :deep(.el-form-item__label) {
  color: #7a9ac4;
  font-size: 13px;
}

.ticket-form :deep(.el-input__wrapper),
.ticket-form :deep(.el-textarea__inner),
.ticket-form :deep(.el-select__wrapper) {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(22,119,255,0.18);
  box-shadow: none;
  border-radius: 8px;
  color: #c8daf5;
}

.ticket-form :deep(.el-input__wrapper:hover),
.ticket-form :deep(.el-textarea__inner:hover),
.ticket-form :deep(.el-select__wrapper:hover) {
  border-color: rgba(22,119,255,0.4);
}

.ticket-form :deep(.el-input__wrapper.is-focus),
.ticket-form :deep(.el-textarea__inner:focus),
.ticket-form :deep(.el-select__wrapper.is-focused) {
  border-color: #1677ff;
  box-shadow: 0 0 0 2px rgba(22,119,255,0.14);
}

.ticket-form :deep(.el-input__inner),
.ticket-form :deep(.el-textarea__inner) {
  color: #c8daf5;
}

.ticket-form :deep(.el-select-dropdown__item) {
  color: #c8daf5;
}

.form-row { margin-bottom: 4px; }

.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.two-col .el-form-item { margin-bottom: 0; }

.ticket-form :deep(.el-select) { width: 100%; }

/* Upload area */
.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 24px;
  background: rgba(22,119,255,0.04);
  border: 1.5px dashed rgba(22,119,255,0.25);
  border-radius: 8px;
  cursor: pointer;
  color: #3d5880;
  font-size: 13px;
  transition: all 0.2s;
  width: 100%;
}

.upload-area:hover {
  border-color: rgba(22,119,255,0.5);
  background: rgba(22,119,255,0.08);
  color: #5882c0;
}

.upload-area .el-icon { font-size: 24px; color: #2e4870; }
.upload-area em { color: #4b7fd4; font-style: normal; }
.upload-hint { font-size: 11px; color: #253654; }

/* Submit button */
.submit-btn {
  width: 100%;
  height: 46px;
  font-size: 15px;
  background: linear-gradient(135deg, #1677ff 0%, #0950d8 100%);
  border: none;
  border-radius: 8px;
  margin-top: 8px;
  font-weight: 600;
  letter-spacing: 1px;
}

.submit-btn:hover {
  background: linear-gradient(135deg, #4096ff 0%, #1677ff 100%);
}

/* Dialog */
.reply-dialog :deep(.el-dialog) {
  background: #0c1a34;
  border: 1px solid rgba(22,119,255,0.22);
  border-radius: 14px;
}

.reply-dialog :deep(.el-dialog__header) { display: none; }

.dialog-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(22,119,255,0.15);
  margin-bottom: 16px;
}

.dialog-title {
  font-size: 16px;
  font-weight: 700;
  color: #e2ecff;
}

.dialog-sub {
  font-size: 11px;
  color: #2e4870;
  margin-top: 2px;
}

.dialog-body {
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 14px;
  color: #b8d0f0;
  padding: 16px;
  background: rgba(22,119,255,0.06);
  border-radius: 8px;
  border: 1px solid rgba(22,119,255,0.14);
  max-height: 260px;
  overflow-y: auto;
}

.btn-resolved {
  background: transparent;
  border-color: rgba(0,185,107,0.4);
  color: #2d9a62;
}

.btn-resolved:hover {
  background: rgba(0,185,107,0.08);
  border-color: #00b96b;
}
</style>
