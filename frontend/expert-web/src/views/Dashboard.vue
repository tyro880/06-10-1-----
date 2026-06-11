<template>
  <div class="dashboard">
    <h1>工作台</h1>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>待处理会诊</template>
          <div class="stat-number">{{ stats.pendingConsultations }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>今日诊断数</template>
          <div class="stat-number">{{ stats.todayDiagnoses }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>异常告警</template>
          <div class="stat-number warning">{{ stats.activeAlerts }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <template #header>高风险区域</template>
          <div class="stat-number danger">{{ stats.highRiskRegions }}</div>
        </el-card>
      </el-col>
    </el-row>
    <el-card style="margin-top: 20px">
      <template #header>最近会诊请求</template>
      <el-table :data="recentConsultations" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="topic" label="主题" />
        <el-table-column prop="status" label="状态">
          <template #default="{ row }">
            <el-tag :type="row.status === 'pending' ? 'warning' : 'success'">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" />
        <el-table-column label="操作" width="120">
          <template #default>
            <el-button size="small" type="primary">接受</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const stats = ref({ pendingConsultations: 5, todayDiagnoses: 23, activeAlerts: 3, highRiskRegions: 2 })
const recentConsultations = ref([
  { id: 1, topic: '水稻叶片出现褐色斑点', status: 'pending', created_at: '2026-06-10 09:30' },
  { id: 2, topic: '玉米叶片卷曲发黄', status: 'pending', created_at: '2026-06-10 10:15' },
  { id: 3, topic: '番茄果实出现黑斑', status: 'active', created_at: '2026-06-09 14:00' },
])
</script>

<style scoped>
.dashboard h1 { margin-bottom: 20px; }
.stat-number { font-size: 36px; font-weight: bold; text-align: center; color: #409eff; }
.stat-number.warning { color: #e6a23c; }
.stat-number.danger { color: #f56c6c; }
</style>
