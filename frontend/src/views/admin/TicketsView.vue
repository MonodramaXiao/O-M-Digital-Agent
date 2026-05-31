<template>
  <div class="tickets-view">
    <div class="toolbar">
      <el-select v-model="filterStatus" placeholder="状态筛选" clearable class="filter-select" @change="load">
        <el-option value="open" label="待处理" />
        <el-option value="processing" label="处理中" />
        <el-option value="resolved" label="已解决" />
        <el-option value="closed" label="已关闭" />
      </el-select>
      <el-input v-model="keyword" placeholder="搜索工单标题/描述" class="search-input" clearable @change="load">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button class="refresh-btn" @click="load">
        <el-icon><Refresh /></el-icon>&nbsp;刷新
      </el-button>
    </div>

    <el-table :data="tickets" class="ticket-table" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="title" label="标题" min-width="220" />
      <el-table-column prop="contact" label="联系方式" width="140" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="提交时间" width="130">
        <template #default="{ row }">
          <span class="time-text">{{ formatTime(row.created_at) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" class="op-btn" @click="openDetail(row)">处理</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="detailVisible" title="" width="700px" class="ticket-dialog">
      <template v-if="current">
        <div class="dialog-title-row">
          <div class="dialog-heading">工单详情 #{{ current.id }}</div>
          <el-tag :type="statusType(current.status)" size="small">{{ statusLabel(current.status) }}</el-tag>
        </div>

        <div class="detail-grid">
          <div class="detail-row">
            <span class="detail-key">标题</span>
            <span class="detail-val">{{ current.title }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-key">联系方式</span>
            <span class="detail-val">{{ current.contact || '（未填写）' }}</span>
          </div>
          <div class="detail-row col-span">
            <span class="detail-key">问题描述</span>
            <span class="detail-val">{{ current.description }}</span>
          </div>
        </div>

        <div class="ai-reply-box">
          <div class="ai-reply-header">
            <svg width="16" height="16" viewBox="0 0 36 36" fill="none" style="flex-shrink:0">
              <rect width="36" height="36" rx="8" fill="#1677ff"/>
              <path d="M8 18h4l3-8 4 16 3-10 3 6h5" stroke="#fff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            OM-DA AI 建议
          </div>
          <div class="ai-reply-body">{{ current.ai_reply || '（无 AI 建议）' }}</div>
        </div>

        <el-divider style="border-color:rgba(22,119,255,0.15)" />

        <el-form label-position="top" class="reply-form">
          <el-form-item label="人工回复">
            <el-input v-model="replyText" type="textarea" :rows="4" placeholder="填写人工处理结果或解决方案" />
          </el-form-item>
          <el-form-item label="更新工单状态">
            <el-select v-model="replyStatus">
              <el-option value="processing" label="处理中" />
              <el-option value="resolved" label="已解决" />
              <el-option value="closed" label="已关闭" />
            </el-select>
          </el-form-item>
        </el-form>
      </template>
      <template #footer>
        <el-button @click="detailVisible=false" class="cancel-btn">取消</el-button>
        <el-button @click="addToKb" :disabled="!current?.operator_reply && !replyText" class="kb-btn">
          <el-icon><Reading /></el-icon>&nbsp;加入知识库
        </el-button>
        <el-button type="primary" @click="submitReply">保存回复</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { ticketApi } from '../../api'

const tickets = ref([])
const filterStatus = ref('')
const keyword = ref('')
const detailVisible = ref(false)
const current = ref(null)
const replyText = ref('')
const replyStatus = ref('resolved')

async function load() {
  tickets.value = await ticketApi.list({ status: filterStatus.value || undefined, keyword: keyword.value || undefined })
}

function statusType(s) { return { open: 'danger', processing: 'warning', resolved: 'success', closed: 'info' }[s] || '' }
function statusLabel(s) { return { open: '待处理', processing: '处理中', resolved: '已解决', closed: '已关闭' }[s] || s }

function formatTime(dt) {
  if (!dt) return ''
  const d = new Date(dt)
  return `${d.getFullYear()}/${d.getMonth()+1}/${d.getDate()} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

function openDetail(row) {
  current.value = row
  replyText.value = row.operator_reply || ''
  replyStatus.value = 'resolved'
  detailVisible.value = true
}

async function submitReply() {
  try {
    await ticketApi.reply(current.value.id, { operator_reply: replyText.value, status: replyStatus.value })
    ElMessage.success('回复成功')
    detailVisible.value = false
    load()
  } catch (e) { ElMessage.error(e?.detail || '操作失败') }
}

async function addToKb() {
  if (replyText.value) {
    await ticketApi.reply(current.value.id, { operator_reply: replyText.value, status: replyStatus.value }).catch(() => {})
    current.value.operator_reply = replyText.value
  }
  try {
    await ticketApi.addToKb(current.value.id)
    ElMessage.success('已加入知识库并完成向量化')
  } catch (e) { ElMessage.error(e?.detail || '操作失败') }
}

onMounted(load)
</script>

<style scoped>
.tickets-view { color: #FFFFFF; }

/* ===== Toolbar ===== */
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 18px;
  align-items: center;
}

.filter-select { width: 140px; }
.search-input { width: 280px; }

.refresh-btn {
  background: transparent;
  border-color: rgba(24,144,255,0.4);
  color: #FFFFFF;
  font-weight: 500;
}
.refresh-btn:hover {
  border-color: #1890FF;
  color: #FFFFFF;
  background: rgba(24,144,255,0.15);
}

/* ===== Table wrapper ===== */
.ticket-table {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #1e2d45;
}

.time-text {
  font-size: 12px;
  color: #A0A0A0;
}

/* Ensure time-text stays readable on striped rows */
.el-table__row--striped .time-text { color: #555 !important; }

/* ===== Action Button ===== */
.op-btn {
  background: #1890FF !important;
  border-color: #1890FF !important;
  color: #FFFFFF !important;
  font-size: 12px;
  font-weight: 600;
  box-shadow: 0 1px 4px rgba(24,144,255,0.35);
}
.op-btn:hover {
  background: #40a9ff !important;
  box-shadow: 0 2px 8px rgba(24,144,255,0.5);
}

/* ===== Dialog ===== */
.ticket-dialog :deep(.el-dialog) {
  background: #0c1a34;
  border: 1px solid rgba(24,144,255,0.25);
  border-radius: 12px;
}
.ticket-dialog :deep(.el-dialog__header) { display: none; }
.ticket-dialog :deep(.el-dialog__body) { padding: 24px; }

.dialog-title-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 18px;
}

.dialog-heading {
  font-size: 16px;
  font-weight: 700;
  color: #FFFFFF;
}

.detail-grid {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.detail-row {
  display: flex;
  gap: 10px;
  font-size: 13px;
}

.detail-key {
  color: #60a0e0;
  flex-shrink: 0;
  width: 70px;
  font-weight: 600;
}

.detail-val {
  color: #e0eeff;
  white-space: pre-wrap;
  line-height: 1.6;
}

.ai-reply-box {
  background: rgba(24,144,255,0.08);
  border: 1px solid rgba(24,144,255,0.2);
  border-radius: 8px;
  padding: 12px 14px;
  margin-bottom: 16px;
}

.ai-reply-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #60a0e0;
  margin-bottom: 8px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.ai-reply-body {
  font-size: 13px;
  color: #c8daf5;
  white-space: pre-wrap;
  line-height: 1.7;
  max-height: 130px;
  overflow-y: auto;
}

.reply-form :deep(.el-form-item__label) {
  color: #c0d4f0;
  font-weight: 600;
}

.cancel-btn {
  background: transparent;
  border-color: rgba(24,144,255,0.35);
  color: #c0d4f0;
  font-weight: 500;
}
.cancel-btn:hover { border-color: #1890FF; color: #FFFFFF; }

.kb-btn {
  background: transparent;
  border-color: rgba(0,185,107,0.45);
  color: #FFFFFF;
  font-weight: 500;
}
.kb-btn:hover { background: rgba(0,185,107,0.12); border-color: #00b96b; color: #FFFFFF; }
</style>
