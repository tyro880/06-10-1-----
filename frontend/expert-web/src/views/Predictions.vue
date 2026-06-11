<template>
  <div>
    <h1>风险预测</h1>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>区域风险等级</template>
          <el-table :data="risks" stripe>
            <el-table-column prop="region" label="区域" />
            <el-table-column prop="risk_level" label="风险等级" width="120">
              <template #default="{ row }">
                <el-progress :percentage="row.risk_level * 100" :color="riskColor(row.risk_level)" />
              </template>
            </el-table-column>
            <el-table-column prop="target_date" label="预测日期" width="120" />
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>预测设置</template>
          <el-form label-width="100px">
            <el-form-item label="目标区域">
              <el-select v-model="selectedRegion" placeholder="选择区域">
                <el-option label="山东省" value="山东省" />
                <el-option label="河南省" value="河南省" />
                <el-option label="江苏省" value="江苏省" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="triggerPrediction">生成预测</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const selectedRegion = ref('')
const risks = ref([
  { region: '山东省', risk_level: 0.72, target_date: '2026-06-17' },
  { region: '河南省', risk_level: 0.45, target_date: '2026-06-17' },
  { region: '江苏省', risk_level: 0.83, target_date: '2026-06-17' },
])

function riskColor(level) {
  if (level > 0.7) return '#f56c6c'
  if (level > 0.4) return '#e6a23c'
  return '#67c23a'
}

function triggerPrediction() {
  // TODO: call API
}
</script>
