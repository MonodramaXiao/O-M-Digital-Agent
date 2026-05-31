<template>
  <div class="kb-view">
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索问题/答案" class="search-input" clearable @change="load">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-input v-model="category" placeholder="分类筛选" class="cat-input" clearable @change="load" />
      <el-button type="primary" class="add-btn" @click="openAdd">
        <el-icon><Plus /></el-icon>&nbsp;新增条目
      </el-button>
    </div>

    <el-table :data="list" class="kb-table" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="category" label="分类" width="100" />
      <el-table-column prop="question" label="问题" min-width="200" />
      <el-table-column prop="answer" label="答案" min-width="240" show-overflow-tooltip />
      <el-table-column label="向量状态" width="110">
        <template #default>
          <el-tag size="small" type="success" class="vector-tag">
            <span class="vector-dot"></span> 已向量化
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button size="small" class="op-btn" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" class="op-btn-danger" @click="remove(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editing ? '编辑知识条目' : '新增知识条目'" width="580px" class="kb-dialog">
      <el-form :model="form" label-position="top" class="kb-form">
        <el-form-item label="问题">
          <el-input v-model="form.question" type="textarea" :rows="3" placeholder="请输入问题内容" />
        </el-form-item>
        <el-form-item label="答案">
          <el-input v-model="form.answer" type="textarea" :rows="5" placeholder="请输入详细答案" />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="form.category" placeholder="例如：账号问题、网络问题" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false" class="cancel-btn">取消</el-button>
        <el-button type="primary" @click="save">保存并向量化</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { kbApi } from '../../api'

const list = ref([])
const keyword = ref('')
const category = ref('')
const dialogVisible = ref(false)
const editing = ref(null)
const form = reactive({ question: '', answer: '', category: '通用' })

async function load() {
  list.value = await kbApi.list({ keyword: keyword.value || undefined, category: category.value || undefined })
}

function openAdd() { editing.value = null; Object.assign(form, { question: '', answer: '', category: '通用' }); dialogVisible.value = true }
function openEdit(row) { editing.value = row.id; Object.assign(form, { question: row.question, answer: row.answer, category: row.category }); dialogVisible.value = true }

async function save() {
  try {
    if (editing.value) await kbApi.update(editing.value, form)
    else await kbApi.create(form)
    ElMessage.success('保存成功，已同步至向量数据库')
    dialogVisible.value = false
    load()
  } catch (e) { ElMessage.error(e?.detail || '操作失败') }
}

async function remove(id) {
  await ElMessageBox.confirm('确认删除该条目？删除后将从向量数据库中移除', '提示', { type: 'warning' })
  await kbApi.remove(id)
  ElMessage.success('已删除')
  load()
}

onMounted(load)
</script>

<style scoped>
.kb-view { color: #FFFFFF; }

/* ===== Toolbar ===== */
.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 18px;
  align-items: center;
}

.search-input { width: 260px; }
.cat-input { width: 160px; }

.add-btn {
  background: linear-gradient(135deg, #1890FF 0%, #0060cc 100%);
  border: none;
  color: #FFFFFF;
  font-weight: 600;
  margin-left: auto;
  box-shadow: 0 2px 8px rgba(24,144,255,0.4);
}
.add-btn:hover {
  background: linear-gradient(135deg, #40a9ff 0%, #1890FF 100%);
  box-shadow: 0 4px 12px rgba(24,144,255,0.5);
}

/* ===== Table wrapper ===== */
.kb-table {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #1e2d45;
}

/* Question & Answer columns — bigger font */
.kb-table :deep(.el-table__body td:nth-child(3) .cell),
.kb-table :deep(.el-table__body td:nth-child(4) .cell) {
  font-size: 14px !important;
  line-height: 1.6 !important;
  padding: 10px 0 !important;
}

/* ===== Vector Tag ===== */
.vector-tag {
  background: #00875A !important;
  border: none !important;
  color: #FFFFFF !important;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 2px 8px;
  border-radius: 12px;
}

.vector-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #52ffc0;
  box-shadow: 0 0 6px #00b96b;
  flex-shrink: 0;
  display: inline-block;
}

/* ===== Action Buttons ===== */
.op-btn {
  background: #1890FF !important;
  border-color: #1890FF !important;
  color: #FFFFFF !important;
  font-size: 12px;
  font-weight: 600;
  box-shadow: 0 1px 4px rgba(24,144,255,0.35);
  transition: all 0.2s;
}
.op-btn:hover {
  background: #40a9ff !important;
  box-shadow: 0 2px 8px rgba(24,144,255,0.5);
}

.op-btn-danger {
  font-size: 12px;
  font-weight: 600;
  box-shadow: 0 1px 4px rgba(255,77,0,0.3);
}
.op-btn-danger:hover {
  box-shadow: 0 2px 8px rgba(255,77,0,0.5);
}

/* ===== Dialog ===== */
.kb-dialog :deep(.el-dialog) {
  background: #0c1a34;
  border: 1px solid rgba(24,144,255,0.25);
  border-radius: 12px;
}
.kb-dialog :deep(.el-dialog__title) {
  color: #FFFFFF !important;
  font-weight: 700;
  font-size: 16px;
}
.kb-dialog :deep(.el-dialog__header) {
  border-bottom: 1px solid rgba(24,144,255,0.15);
}

.kb-form :deep(.el-form-item__label) {
  color: #c0d4f0;
  font-weight: 600;
}

.cancel-btn {
  background: transparent;
  border-color: rgba(24,144,255,0.35);
  color: #c0d4f0;
  font-weight: 500;
}
.cancel-btn:hover {
  border-color: #1890FF;
  color: #FFFFFF;
}
</style>
