<template>
  <div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="用户名/姓名搜索" style="width:200px" clearable @change="load" />
      <el-select v-model="roleFilter" placeholder="角色筛选" clearable style="width:130px" @change="load">
        <el-option value="admin" label="管理员" />
        <el-option value="operator" label="运维人员" />
        <el-option value="user" label="普通用户" />
      </el-select>
      <el-button type="primary" @click="openAdd">+ 新增账号</el-button>
    </div>

    <el-table :data="list" stripe border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="username" label="用户名" width="120" />
      <el-table-column prop="full_name" label="姓名" width="120" />
      <el-table-column prop="role" label="角色" width="90">
        <template #default="{row}">
          <el-tag :type="row.role==='admin'?'danger':row.role==='operator'?'warning':''">{{ roleLabel(row.role) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="phone" label="电话" width="130" />
      <el-table-column label="状态" width="80">
        <template #default="{row}">
          <el-tag :type="row.is_active?'success':'info'">{{ row.is_active?'正常':'冻结' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{row}">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" :type="row.is_active?'danger':'success'" @click="toggleActive(row)">
            {{ row.is_active?'冻结':'激活' }}
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑账号' : '新增账号'" width="480px">
      <el-form :model="form" label-position="top">
        <el-form-item v-if="!editingId" label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item v-if="!editingId" label="密码"><el-input v-model="form.password" type="password" show-password /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.full_name" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role">
            <el-option value="admin" label="管理员" />
            <el-option value="operator" label="运维人员" />
            <el-option value="user" label="普通用户" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { userApi } from '../../api'

const list = ref([])
const keyword = ref('')
const roleFilter = ref('')
const dialogVisible = ref(false)
const editingId = ref(null)
const form = reactive({ username:'', password:'', full_name:'', email:'', phone:'', role:'operator' })

function roleLabel(r) { return { admin:'管理员', operator:'运维人员', user:'普通用户' }[r] || r }

async function load() {
  list.value = await userApi.list({ keyword: keyword.value || undefined, role: roleFilter.value || undefined })
}

function openAdd() { editingId.value = null; Object.assign(form, { username:'', password:'', full_name:'', email:'', phone:'', role:'operator' }); dialogVisible.value = true }
function openEdit(row) { editingId.value = row.id; Object.assign(form, { full_name:row.full_name, email:row.email, phone:row.phone, role:row.role }); dialogVisible.value = true }

async function save() {
  try {
    if (editingId.value) await userApi.update(editingId.value, { full_name:form.full_name, email:form.email, phone:form.phone, role:form.role })
    else await userApi.create(form)
    ElMessage.success('保存成功')
    dialogVisible.value = false
    load()
  } catch(e) { ElMessage.error(e?.detail || '操作失败') }
}

async function toggleActive(row) {
  if (row.is_active) await userApi.freeze(row.id)
  else await userApi.activate(row.id)
  load()
}

onMounted(load)
</script>

<style scoped>
.toolbar { display:flex; gap:8px; margin-bottom:16px; }
</style>
