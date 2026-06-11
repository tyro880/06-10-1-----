<template>
  <div class="statistics">
    <h2>数据统计</h2>
    <div class="grid">
      <div class="chart-card">
        <h3>设备在线率</h3>
        <div ref="deviceChart" class="chart"></div>
      </div>
      <div class="chart-card">
        <h3>病害诊断Top5</h3>
        <div ref="diseaseChart" class="chart"></div>
      </div>
      <div class="chart-card">
        <h3>模型性能指标</h3>
        <div class="metrics">
          <div class="metric"><span class="label">Top-1 准确率</span><span class="value">87.3%</span></div>
          <div class="metric"><span class="label">Top-3 准确率</span><span class="value">93.8%</span></div>
          <div class="metric"><span class="label">平均推理时间</span><span class="value">238ms</span></div>
          <div class="metric"><span class="label">风险预测提前期</span><span class="value">9.2天</span></div>
          <div class="metric"><span class="label">异常检测召回率</span><span class="value">91.5%</span></div>
        </div>
      </div>
      <div class="chart-card">
        <h3>A/B测试状态</h3>
        <div class="ab-info">
          <div class="test-item">
            <span class="name">模型v1.2 vs v1.3</span>
            <span class="status running">进行中</span>
          </div>
          <div class="ab-detail">
            <div>A组(v1.2): 准确率 92.1%, 样本数 1203</div>
            <div>B组(v1.3): 准确率 93.8%, 样本数 1187</div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const deviceChart = ref(null)
const diseaseChart = ref(null)

onMounted(() => {
  const dc = echarts.init(deviceChart.value)
  dc.setOption({
    backgroundColor: 'transparent',
    series: [{ type: 'gauge', startAngle: 180, endAngle: 0, min: 0, max: 100, detail: { formatter: '{value}%', color: '#00d4ff', fontSize: 20 }, data: [{ value: 89, name: '在线率' }], axisLine: { lineStyle: { width: 15, color: [[0.6, '#ff4444'], [0.8, '#ffa500'], [1, '#00ff88']] } }, axisTick: { show: false }, splitLine: { show: false }, axisLabel: { show: false }, pointer: { show: false }, title: { offsetCenter: [0, '60%'], color: '#7eb8d8' } }]
  })
  const dsc = echarts.init(diseaseChart.value)
  dsc.setOption({
    backgroundColor: 'transparent',
    grid: { top: 10, right: 20, bottom: 30, left: 100 },
    xAxis: { type: 'value', axisLabel: { color: '#7eb8d8' }, splitLine: { lineStyle: { color: '#1e4a7a' } } },
    yAxis: { type: 'category', data: ['稻瘟病', '小麦锈病', '玉米大斑病', '番茄早疫病', '蚜虫害'], axisLabel: { color: '#7eb8d8' } },
    series: [{ type: 'bar', data: [423, 312, 287, 198, 156], itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [{ offset: 0, color: '#00d4ff' }, { offset: 1, color: '#00ff88' }]) } }]
  })
})
</script>

<style scoped>
.statistics h2 { color: #00d4ff; margin-bottom: 16px; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card { background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px; }
.chart-card h3 { font-size: 14px; color: #7eb8d8; margin-bottom: 12px; }
.chart { height: 200px; }
.metrics { display: flex; flex-direction: column; gap: 12px; }
.metric { display: flex; justify-content: space-between; padding: 8px 12px; background: #0f1923; border-radius: 4px; }
.metric .label { color: #7eb8d8; }
.metric .value { color: #00d4ff; font-weight: bold; }
.ab-info { padding: 8px; }
.test-item { display: flex; justify-content: space-between; margin-bottom: 12px; }
.status.running { color: #00ff88; }
.ab-detail { font-size: 13px; color: #7eb8d8; line-height: 1.8; }
</style>
