<template>
  <div>
    <h1>会诊管理</h1>
    <el-table :data="sortedConsultations" stripe border>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="topic" label="咨询主题">
        <template #default="{ row }">
          <span>{{ row.topic }}</span>
          <el-tag v-if="row.auto_assigned" size="small" type="success" style="margin-left: 8px">智能匹配</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="priority" label="优先级" width="100">
        <template #default="{ row }">
          <el-tag :color="priorityColor(row.priority)" effect="dark" size="small">
            {{ priorityLabel(row.priority) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="farmer_id" label="农户ID" width="80" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="SLA倒计时" width="150">
        <template #default="{ row }">
          <span :style="{ color: isSlaWarning(row.created_at) ? '#F56C6C' : '#67C23A', fontWeight: isSlaWarning(row.created_at) ? 'bold' : 'normal' }">
            {{ getElapsedTime(row.created_at) }}
          </span>
          <el-icon v-if="isSlaWarning(row.created_at)" style="color: #F56C6C; margin-left: 4px"><WarningFilled /></el-icon>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="160" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" type="primary" v-if="row.status === 'pending'">接受</el-button>
          <el-button size="small" type="success" v-if="row.status === 'accepted'">开始</el-button>
          <el-button size="small" v-if="row.status === 'active'">进入聊天</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { WarningFilled } from '@element-plus/icons-vue'

const now = ref(new Date())
let timer = null

onMounted(() => {
  timer = setInterval(() => {
    now.value = new Date()
  }, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

const consultations = ref([
  { id: 1, topic: '水稻叶片褐色斑点', farmer_id: 101, status: 'pending', created_at: '2026-06-10 08:30:00', priority: 2, auto_assigned: true },
  { id: 2, topic: '玉米螟虫害', farmer_id: 102, status: 'active', created_at: '2026-06-10 10:15:00', priority: 1, auto_assigned: false },
  { id: 3, topic: '番茄晚疫病咨询', farmer_id: 103, status: 'pending', created_at: '2026-06-11 06:00:00', priority: 0, auto_assigned: true },
  { id: 4, topic: '小麦锈病紧急求助', farmer_id: 104, status: 'accepted', created_at: '2026-06-11 09:00:00', priority: 2, auto_assigned: false },
])

const sortedConsultations = computed(() => {
  return [...consultations.value].sort((a, b) => b.priority - a.priority)
})

function statusType(status) {
  const map = { pending: 'warning', accepted: 'info', active: 'success', completed: '' }
  return map[status] || ''
}

function priorityColor(priority) {
  const map = { 0: '#67C23A', 1: '#E6A23C', 2: '#F56C6C' }
  return map[priority] || '#909399'
}

function priorityLabel(priority) {
  const map = { 0: '普通', 1: '高', 2: '紧急' }
  return map[priority] || '未知'
}

function getElapsedTime(createdAt) {
  const created = new Date(createdAt.endsWith('Z') ? createdAt : createdAt + 'Z')
  const diff = now.value - created
  if (diff < 0) return '0分钟'
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
  if (hours > 0) return `${hours}小时${minutes}分钟`
  return `${minutes}分钟`
}

function isSlaWarning(createdAt) {
  const created = new Date(createdAt.endsWith('Z') ? createdAt : createdAt + 'Z')
  const diff = now.value - created
  return diff > 2 * 60 * 60 * 1000
}
</script>
