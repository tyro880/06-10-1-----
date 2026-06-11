<template>
  <div class="overview">
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-value">{{ stats.total_users }}</div>
        <div class="stat-label">注册用户</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.total_diagnoses }}</div>
        <div class="stat-label">累计诊断</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ stats.total_devices }}</div>
        <div class="stat-label">监控设备</div>
      </div>
      <div class="stat-card warning">
        <div class="stat-value">{{ stats.active_alerts }}</div>
        <div class="stat-label">活跃告警</div>
      </div>
      <div class="stat-card danger">
        <div class="stat-value">{{ stats.high_risk_regions }}</div>
        <div class="stat-label">高风险区域</div>
      </div>
      <div class="stat-card model-health">
        <div class="stat-value">{{ stats.model_accuracy }}%</div>
        <div class="stat-label">模型健康 | {{ stats.model_alerts }} 告警</div>
      </div>
    </div>
    <div class="charts-row">
      <div class="chart-card">
        <h3>诊断趋势(近30天)</h3>
        <div ref="trendChart" class="chart-container"></div>
      </div>
      <div class="chart-card">
        <h3>病害类型分布</h3>
        <div ref="pieChart" class="chart-container"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const stats = ref({ total_users: 1256, total_diagnoses: 8432, total_devices: 342, active_alerts: 17, high_risk_regions: 4, model_accuracy: 92.3, model_alerts: 2 })
const trendChart = ref(null)
const pieChart = ref(null)

onMounted(() => {
  const trend = echarts.init(trendChart.value)
  trend.setOption({
    backgroundColor: 'transparent',
    grid: { top: 30, right: 20, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: Array.from({length: 30}, (_, i) => `6/${i+1}`), axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' } },
    yAxis: { type: 'value', axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' }, splitLine: { lineStyle: { color: '#1e4a7a' } } },
    series: [{ type: 'line', smooth: true, data: Array.from({length: 30}, () => Math.floor(Math.random() * 200 + 100)), areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: 'rgba(0,212,255,0.3)' }, { offset: 1, color: 'rgba(0,212,255,0)' }]) }, lineStyle: { color: '#00d4ff' }, itemStyle: { color: '#00d4ff' } }]
  })
  const pie = echarts.init(pieChart.value)
  pie.setOption({
    backgroundColor: 'transparent',
    series: [{ type: 'pie', radius: ['40%', '70%'], data: [{ value: 35, name: '真菌病害' }, { value: 25, name: '虫害' }, { value: 15, name: '细菌病害' }, { value: 10, name: '病毒病害' }, { value: 15, name: '健康' }], label: { color: '#7eb8d8' }, itemStyle: { borderColor: '#0f1923', borderWidth: 2 } }]
  })
})
</script>

<style scoped>
.stats-row { display: flex; gap: 16px; margin-bottom: 20px; }
.stat-card { flex: 1; background: linear-gradient(135deg, #1a2a3a, #0f1923); border: 1px solid #1e4a7a; border-radius: 8px; padding: 20px; text-align: center; }
.stat-value { font-size: 32px; font-weight: bold; color: #00d4ff; }
.stat-card.warning .stat-value { color: #ffa500; }
.stat-card.danger .stat-value { color: #ff4444; }
.stat-card.model-health .stat-value { color: #00ff88; }
.stat-card.model-health .stat-label { color: #7eb8d8; }
.stat-label { font-size: 13px; color: #7eb8d8; margin-top: 4px; }
.charts-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: linear-gradient(135deg, #1a2a3a, #0f1923); border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px; }
.chart-card h3 { font-size: 14px; color: #7eb8d8; margin-bottom: 8px; }
.chart-container { height: 300px; }
</style>
