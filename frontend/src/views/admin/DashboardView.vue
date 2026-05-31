<template>
  <div class="dashboard">
    <!-- Stat cards -->
    <div class="stat-grid">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon" :style="{ background: s.iconBg }">
          <el-icon :style="{ color: s.iconColor, fontSize: '22px' }">
            <component :is="s.icon" />
          </el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ s.value }}</div>
          <div class="stat-label">{{ s.label }}</div>
        </div>
        <div class="stat-badge" :style="{ color: s.badgeColor }">{{ s.badge }}</div>
      </div>
    </div>

    <!-- Charts row -->
    <div class="charts-row">
      <!-- Ticket status distribution -->
      <div class="chart-card">
        <div class="chart-title">
          <el-icon><PieChart /></el-icon> 工单状态分布
        </div>
        <div class="status-bars">
          <div v-for="item in statusDist" :key="item.label" class="status-bar-row">
            <span class="bar-label">{{ item.label }}</span>
            <div class="bar-track">
              <div
                class="bar-fill"
                :style="{ width: item.pct + '%', background: item.color }"
              ></div>
            </div>
            <span class="bar-count">{{ item.count }}</span>
          </div>
        </div>
      </div>

      <!-- Recent tickets -->
      <div class="chart-card">
        <div class="chart-title">
          <el-icon><Tickets /></el-icon> 最近工单
          <el-button size="small" class="btn-go" @click="$router.push('/admin/tickets')">查看全部</el-button>
        </div>
        <div class="recent-list">
          <div v-if="recentTickets.length === 0" class="empty-tip">暂无工单数据</div>
          <div v-for="t in recentTickets" :key="t.id" class="recent-item">
            <el-tag size="small" :type="statusType(t.status)" class="status-tag">
              {{ statusLabel(t.status) }}
            </el-tag>
            <span class="recent-title">{{ t.title }}</span>
            <span class="recent-time">{{ formatTime(t.created_at) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- KB entries preview -->
    <div class="chart-card" style="margin-top:20px">
      <div class="chart-title">
        <el-icon><Reading /></el-icon> 知识库状态
        <el-button size="small" class="btn-go" @click="$router.push('/admin/kb')">管理知识库</el-button>
      </div>
      <div class="kb-stats">
        <div class="kb-stat-item">
          <div class="kb-stat-value">{{ kbTotal }}</div>
          <div class="kb-stat-label">知识条目总数</div>
        </div>
        <div class="kb-stat-item">
          <div class="kb-stat-value" style="color:#00b96b">{{ kbTotal }}</div>
          <div class="kb-stat-label">已向量化</div>
        </div>
        <div class="kb-stat-item">
          <div class="kb-stat-value" style="color:#4096ff">RAG</div>
          <div class="kb-stat-label">检索引擎</div>
        </div>
        <div class="kb-stat-item">
          <div class="kb-stat-value" style="color:#4096ff">在线</div>
          <div class="kb-stat-label">知识库状态</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ticketApi, kbApi } from '../../api'

const tickets = ref([])
const kbTotal = ref(0)

onMounted(async () => {
  try { tickets.value = await ticketApi.list({}) } catch {}
  try {
    const kb = await kbApi.list({})
    kbTotal.value = kb.length
  } catch {}
})

const totalTickets = computed(() => tickets.value.length)
const openTickets = computed(() => tickets.value.filter(t => t.status === 'open').length)
const resolvedTickets = computed(() => tickets.value.filter(t => t.status === 'resolved').length)
const processingTickets = computed(() => tickets.value.filter(t => t.status === 'processing').length)

const stats = computed(() => [
  {
    label: '工单总数',
    value: totalTickets.value,
    icon: 'Tickets',
    iconBg: 'rgba(22,119,255,0.12)',
    iconColor: '#4096ff',
    badge: '全部',
    badgeColor: '#3d5880',
  },
  {
    label: '待处理',
    value: openTickets.value,
    icon: 'Warning',
    iconBg: 'rgba(250,140,22,0.12)',
    iconColor: '#fa8c16',
    badge: '需关注',
    badgeColor: '#c06020',
  },
  {
    label: '处理中',
    value: processingTickets.value,
    icon: 'Loading',
    iconBg: 'rgba(64,150,255,0.1)',
    iconColor: '#4096ff',
    badge: '进行中',
    badgeColor: '#3d5880',
  },
  {
    label: '知识库条目',
    value: kbTotal.value,
    icon: 'Reading',
    iconBg: 'rgba(0,185,107,0.1)',
    iconColor: '#00b96b',
    badge: '已向量化',
    badgeColor: '#2d7a50',
  },
])

const recentTickets = computed(() => tickets.value.slice(0, 6))

const statusDist = computed(() => {
  const total = tickets.value.length || 1
  const map = [
    { key: 'open', label: '待处理', color: '#fa5151' },
    { key: 'processing', label: '处理中', color: '#fa8c16' },
    { key: 'resolved', label: '已解决', color: '#00b96b' },
    { key: 'closed', label: '已关闭', color: '#3d5880' },
  ]
  return map.map(m => {
    const count = tickets.value.filter(t => t.status === m.key).length
    return { ...m, count, pct: Math.round((count / total) * 100) }
  })
})

function statusType(s) {
  return { open: 'danger', processing: 'warning', resolved: 'success', closed: 'info' }[s] || ''
}

function statusLabel(s) {
  return { open: '待处理', processing: '处理中', resolved: '已解决', closed: '已关闭' }[s] || s
}

function formatTime(dt) {
  if (!dt) return ''
  const d = new Date(dt)
  return `${d.getMonth() + 1}/${d.getDate()} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}
</script>

<style scoped>
.dashboard { padding: 4px 0; }

/* Stat grid */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  background: rgba(10,20,45,0.8);
  border: 1px solid rgba(22,119,255,0.16);
  border-radius: 12px;
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  position: relative;
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #FFFFFF;
  line-height: 1;
}

.stat-label {
  font-size: 12px;
  color: #A0A0A0;
  margin-top: 4px;
}

.stat-badge {
  position: absolute;
  top: 14px;
  right: 14px;
  font-size: 11px;
}

/* Charts row */
.charts-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.chart-card {
  background: rgba(10,20,45,0.8);
  border: 1px solid rgba(22,119,255,0.16);
  border-radius: 12px;
  padding: 18px 20px;
}

.chart-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  color: #FFFFFF;
  margin-bottom: 16px;
}

.btn-go {
  margin-left: auto;
  background: transparent;
  border-color: rgba(24,144,255,0.4);
  color: #FFFFFF;
  font-size: 12px;
  font-weight: 500;
}

.btn-go:hover {
  border-color: #1890FF;
  background: rgba(24,144,255,0.12);
  color: #FFFFFF;
}

/* Status bars */
.status-bars { display: flex; flex-direction: column; gap: 12px; }

.status-bar-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.bar-label {
  font-size: 12px;
  color: #D0D8F0;
  width: 52px;
  flex-shrink: 0;
}

.bar-track {
  flex: 1;
  height: 8px;
  background: rgba(255,255,255,0.1);
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 4px;
  min-width: 4px;
  transition: width 0.6s ease;
}

.bar-count {
  font-size: 12px;
  color: #FFFFFF;
  width: 24px;
  text-align: right;
  flex-shrink: 0;
  font-weight: 600;
}

/* Recent list */
.recent-list { display: flex; flex-direction: column; gap: 8px; }

.empty-tip {
  text-align: center;
  color: #A0A0A0;
  font-size: 13px;
  padding: 20px 0;
}

.recent-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  background: rgba(24,144,255,0.07);
  border-radius: 6px;
  border: 1px solid rgba(24,144,255,0.18);
  transition: background 0.2s;
}
.recent-item:hover { background: rgba(24,144,255,0.14); }

.status-tag { flex-shrink: 0; }

.recent-title {
  flex: 1;
  font-size: 13px;
  color: #FFFFFF;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.recent-time {
  font-size: 11px;
  color: #A0A0A0;
  flex-shrink: 0;
}

/* KB stats */
.kb-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.kb-stat-item {
  text-align: center;
  padding: 16px;
  background: rgba(22,119,255,0.06);
  border-radius: 8px;
  border: 1px solid rgba(22,119,255,0.12);
}

.kb-stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #4096ff;
  margin-bottom: 6px;
}

.kb-stat-label {
  font-size: 12px;
  color: #A0A0A0;
}

/* Remove old local tag overrides — handled globally in App.vue */
</style>
