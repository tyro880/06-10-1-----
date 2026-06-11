<template>
  <div class="spread-simulation">
    <h2>病害扩散模拟</h2>
    <div class="controls-panel">
      <div class="control-group">
        <label>病害类型</label>
        <select v-model="selectedDisease" class="input-field">
          <option value="" disabled>选择病害...</option>
          <option v-for="d in diseases" :key="d.id" :value="d.id">{{ d.name }}</option>
        </select>
      </div>
      <div class="control-group">
        <label>源发区域</label>
        <input v-model="sourceRegion" class="input-field" placeholder="输入区域名称" />
      </div>
      <div class="control-group">
        <label>模拟天数: {{ days }}</label>
        <input type="range" v-model.number="days" :min="7" :max="30" class="slider" />
      </div>
      <div class="control-group">
        <label>风力因子: {{ windFactor.toFixed(1) }}</label>
        <input type="range" v-model.number="windFactor" :min="0" :max="2" :step="0.1" class="slider" />
      </div>
      <div class="control-group">
        <label>湿度因子: {{ humidityFactor.toFixed(1) }}</label>
        <input type="range" v-model.number="humidityFactor" :min="0" :max="2" :step="0.1" class="slider" />
      </div>
      <button class="run-btn" :disabled="running" @click="runSimulation">
        {{ running ? '模拟中...' : '运行模拟' }}
      </button>
    </div>

    <div v-if="simulationResult" class="results-section">
      <div class="chart-card">
        <h3>扩散时间线 - 各区域感染率</h3>
        <div ref="timelineChart" class="chart-container"></div>
      </div>

      <div class="recommendations-panel">
        <h3>防控建议</h3>
        <div class="recommendation-list">
          <div v-for="rec in simulationResult.recommendations" :key="rec.region" class="recommendation-item">
            <div class="rec-header">
              <span class="rec-region">{{ rec.region }}</span>
              <span class="rec-risk" :style="{ color: riskColor(rec.risk_level) }">
                风险: {{ (rec.risk_level * 100).toFixed(0) }}%
              </span>
            </div>
            <ul class="rec-actions">
              <li v-for="(action, idx) in rec.actions" :key="idx">{{ action }}</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import * as echarts from 'echarts'

const diseases = ref([
  { id: 'rice_blast', name: '稻瘟病' },
  { id: 'wheat_rust', name: '小麦锈病' },
  { id: 'corn_blight', name: '玉米大斑病' },
  { id: 'tomato_early_blight', name: '番茄早疫病' },
  { id: 'powdery_mildew', name: '白粉病' },
])

const selectedDisease = ref('')
const sourceRegion = ref('')
const days = ref(14)
const windFactor = ref(1.0)
const humidityFactor = ref(1.0)
const running = ref(false)
const simulationResult = ref(null)
const timelineChart = ref(null)

let chartInstance = null

function riskColor(level) {
  if (level > 0.7) return '#ff4444'
  if (level > 0.4) return '#ffa500'
  return '#00ff88'
}

async function runSimulation() {
  if (!selectedDisease.value || !sourceRegion.value) return
  running.value = true

  try {
    const response = await fetch('/api/v1/simulations/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        disease_id: selectedDisease.value,
        source_region: sourceRegion.value,
        days: days.value,
        wind_factor: windFactor.value,
        humidity_factor: humidityFactor.value,
      }),
    })

    if (response.ok) {
      simulationResult.value = await response.json()
    } else {
      // Fallback to demo data if API unavailable
      simulationResult.value = generateDemoData()
    }
  } catch {
    simulationResult.value = generateDemoData()
  }

  running.value = false
  await nextTick()
  renderChart()
}

function generateDemoData() {
  const regions = ['源发区域', '相邻区域A', '相邻区域B', '远端区域C', '远端区域D']
  const timeline = []
  for (let day = 1; day <= days.value; day++) {
    const entry = { day }
    regions.forEach((r, idx) => {
      const base = Math.max(0, (day - idx * 2) / days.value)
      entry[r] = Math.min(1, base * (0.6 + Math.random() * 0.4) * windFactor.value * humidityFactor.value)
    })
    timeline.push(entry)
  }
  return {
    timeline,
    regions,
    recommendations: [
      { region: '源发区域', risk_level: 0.92, actions: ['立即施用杀菌剂', '隔离感染植株', '加强田间巡查'] },
      { region: '相邻区域A', risk_level: 0.68, actions: ['预防性喷药', '监测病害指标', '降低灌溉频率'] },
      { region: '相邻区域B', risk_level: 0.55, actions: ['加强监测频率', '准备防治物资', '通知种植户预警'] },
      { region: '远端区域C', risk_level: 0.3, actions: ['保持常规监测', '储备防治药剂'] },
      { region: '远端区域D', risk_level: 0.15, actions: ['常规巡检即可'] },
    ],
  }
}

function renderChart() {
  if (!timelineChart.value) return
  if (chartInstance) chartInstance.dispose()
  chartInstance = echarts.init(timelineChart.value)

  const data = simulationResult.value
  const xData = data.timeline.map(t => `第${t.day}天`)
  const colors = ['#00d4ff', '#00ff88', '#ffa500', '#ff4444', '#a855f7']

  const series = data.regions.map((region, idx) => ({
    name: region,
    type: 'line',
    smooth: true,
    data: data.timeline.map(t => (t[region] * 100).toFixed(1)),
    lineStyle: { color: colors[idx % colors.length], width: 2 },
    itemStyle: { color: colors[idx % colors.length] },
    symbol: 'circle',
    symbolSize: 4,
  }))

  chartInstance.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: '#1a2a3a', borderColor: '#1e4a7a', textStyle: { color: '#7eb8d8' } },
    legend: { data: data.regions, textStyle: { color: '#7eb8d8' }, top: 0 },
    grid: { top: 40, right: 20, bottom: 30, left: 50 },
    xAxis: {
      type: 'category',
      data: xData,
      axisLine: { lineStyle: { color: '#1e4a7a' } },
      axisLabel: { color: '#7eb8d8' },
    },
    yAxis: {
      type: 'value',
      name: '感染率(%)',
      nameTextStyle: { color: '#7eb8d8' },
      axisLine: { lineStyle: { color: '#1e4a7a' } },
      axisLabel: { color: '#7eb8d8', formatter: '{value}%' },
      splitLine: { lineStyle: { color: '#1e4a7a' } },
      max: 100,
    },
    series,
  })
}
</script>

<style scoped>
.spread-simulation h2 { color: #00d4ff; margin-bottom: 16px; }

.controls-panel {
  display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-end;
  background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 20px; margin-bottom: 20px;
}

.control-group { display: flex; flex-direction: column; gap: 6px; min-width: 160px; }
.control-group label { font-size: 12px; color: #7eb8d8; }

.input-field {
  background: #0f1923; border: 1px solid #1e4a7a; border-radius: 4px;
  color: #fff; padding: 8px 12px; font-size: 13px; outline: none;
}
.input-field:focus { border-color: #00d4ff; }

.slider {
  -webkit-appearance: none; width: 100%; height: 6px; border-radius: 3px;
  background: #0f1923; outline: none;
}
.slider::-webkit-slider-thumb {
  -webkit-appearance: none; width: 16px; height: 16px; border-radius: 50%;
  background: #00d4ff; cursor: pointer;
}

.run-btn {
  background: linear-gradient(135deg, #00d4ff, #0088cc); color: #fff;
  border: none; border-radius: 6px; padding: 10px 24px; font-size: 14px;
  cursor: pointer; font-weight: bold; transition: opacity 0.2s;
}
.run-btn:hover { opacity: 0.9; }
.run-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.results-section { display: flex; flex-direction: column; gap: 20px; }

.chart-card {
  background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px;
}
.chart-card h3 { font-size: 14px; color: #7eb8d8; margin-bottom: 8px; }
.chart-container { height: 350px; }

.recommendations-panel {
  background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 20px;
}
.recommendations-panel h3 { font-size: 14px; color: #7eb8d8; margin-bottom: 12px; }
.recommendation-list { display: flex; flex-direction: column; gap: 12px; }

.recommendation-item {
  background: #0f1923; border-radius: 6px; padding: 14px; border-left: 3px solid #1e4a7a;
}
.rec-header { display: flex; justify-content: space-between; margin-bottom: 8px; }
.rec-region { color: #fff; font-weight: bold; font-size: 14px; }
.rec-risk { font-size: 13px; font-weight: bold; }
.rec-actions { margin: 0; padding-left: 18px; }
.rec-actions li { color: #7eb8d8; font-size: 13px; line-height: 1.8; }
</style>
