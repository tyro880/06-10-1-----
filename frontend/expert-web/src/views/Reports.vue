<template>
  <div>
    <h1>报告管理</h1>
    <el-table :data="reports" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="diagnosis_id" label="诊断ID" width="80" />
      <el-table-column prop="disease" label="诊断病害" />
      <el-table-column prop="generated_at" label="生成时间" width="160" />
      <el-table-column label="操作" width="200">
        <template #default>
          <el-button size="small">查看</el-button>
          <el-button size="small" type="primary">下载PDF</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const reports = ref([
  { id: 1, diagnosis_id: 1, disease: '稻瘟病', generated_at: '2026-06-10 11:00' },
  { id: 2, diagnosis_id: 2, disease: '小麦锈病', generated_at: '2026-06-10 12:30' },
])
</script>
