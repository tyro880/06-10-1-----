<template>
  <div class="model-monitoring">
    <h2>模型漂移监控</h2>

    <!-- Stat Cards -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-value accent">{{ modelStats.accuracy }}%</div>
        <div class="stat-label">当前准确率</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ modelStats.avg_confidence }}%</div>
        <div class="stat-label">平均置信度</div>
      </div>
      <div class="stat-card">
        <div class="stat-value warning">{{ modelStats.unknown_rate }}%</div>
        <div class="stat-label">未知类别率</div>
      </div>
      <div class="stat-card" :class="{ danger: modelStats.active_alerts > 0 }">
        <div class="stat-value">{{ modelStats.active_alerts }}</div>
        <div class="stat-label">活跃告警</div>
      </div>
    </div>

    <!-- Chart Row 1: Performance Trends -->
    <div class="charts-row">
      <div class="chart-card full-width">
        <h3>性能趋势 (近30天)</h3>
        <div ref="trendChart" class="chart-container"></div>
      </div>
    </div>

    <!-- Chart Row 2: Volume + Confidence -->
    <div class="charts-row two-col">
      <div class="chart-card">
        <h3>每日预测量</h3>
        <div ref="volumeChart" class="chart-container"></div>
      </div>
      <div class="chart-card">
        <h3>置信度分布</h3>
        <div ref="confidenceChart" class="chart-container"></div>
      </div>
    </div>

    <!-- Drift Alerts Panel -->
    <div class="panel">
      <div class="panel-header">
        <h3>漂移告警</h3>
      </div>
      <table class="alerts-table">
        <thead>
          <tr>
            <th>时间</th>
            <th>指标</th>
            <th>描述</th>
            <th>严重程度</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="alert in driftAlerts" :key="alert.id">
            <td>{{ alert.time }}</td>
            <td>{{ alert.metric }}</td>
            <td>{{ alert.description }}</td>
            <td>
              <span class="severity-badge" :class="alert.severity">{{ severityLabel(alert.severity) }}</span>
            </td>
            <td>
              <button class="resolve-btn" @click="resolveAlert(alert.id)">处理</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Retraining Jobs Panel -->
    <div class="panel">
      <div class="panel-header">
        <h3>重训练任务</h3>
        <button class="retrain-btn" @click="triggerRetrain">手动触发重训练</button>
      </div>
      <div class="jobs-timeline">
        <div v-for="job in retrainingJobs" :key="job.id" class="job-item">
          <div class="job-status-dot" :class="job.status"></div>
          <div class="job-info">
            <div class="job-header">
              <span class="job-name">{{ job.name }}</span>
              <span class="job-badge" :class="job.status">{{ statusLabel(job.status) }}</span>
            </div>
            <div class="job-meta">{{ job.started_at }} | 数据集: {{ job.dataset_size }} 样本</div>
            <div v-if="job.status === 'running'" class="progress-bar">
              <div class="progress-fill" :style="{ width: job.progress + '%' }"></div>
              <span class="progress-text">{{ job.progress }}%</span>
            </div>
            <div v-if="job.status === 'completed'" class="job-result">
              准确率: {{ job.result_accuracy }}% | 提升: +{{ job.improvement }}%
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import * as echarts from 'echarts'

const modelStats = ref({
  accuracy: 92.3,
  avg_confidence: 87.6,
  unknown_rate: 3.2,
  active_alerts: 2,
})

const trendChart = ref(null)
const volumeChart = ref(null)
const confidenceChart = ref(null)

const driftAlerts = ref([
  { id: 1, time: '2026-06-11 09:15', metric: 'accuracy', description: '模型准确率下降至87.2%, 低于阈值90%', severity: 'critical' },
  { id: 2, time: '2026-06-10 18:42', metric: 'confidence', description: '平均置信度持续下滑, 近6小时降低5.3%', severity: 'high' },
  { id: 3, time: '2026-06-10 14:20', metric: 'unknown_rate', description: '未知类别预测比例升至4.1%', severity: 'medium' },
  { id: 4, time: '2026-06-09 22:10', metric: 'f1_score', description: 'F1分数波动超出正常范围', severity: 'medium' },
])

const retrainingJobs = ref([
  { id: 1, name: '自动重训练 #47', status: 'running', started_at: '2026-06-11 08:00', dataset_size: 12500, progress: 67 },
  { id: 2, name: '手动重训练 #46', status: 'completed', started_at: '2026-06-09 14:30', dataset_size: 11200, result_accuracy: 93.8, improvement: 1.5 },
  { id: 3, name: '自动重训练 #45', status: 'completed', started_at: '2026-06-07 03:00', dataset_size: 10800, result_accuracy: 92.3, improvement: 0.8 },
  { id: 4, name: '自动重训练 #44', status: 'failed', started_at: '2026-06-05 03:00', dataset_size: 10500 },
])

function severityLabel(s) {
  const map = { critical: '严重', high: '高', medium: '中等', low: '低' }
  return map[s] || s
}

function statusLabel(s) {
  const map = { running: '进行中', completed: '已完成', failed: '失败', queued: '排队中' }
  return map[s] || s
}

function resolveAlert(id) {
  driftAlerts.value = driftAlerts.value.filter(a => a.id !== id)
  modelStats.value.active_alerts = Math.max(0, modelStats.value.active_alerts - 1)
}

async function triggerRetrain() {
  const newJob = {
    id: Date.now(),
    name: `手动重训练 #${48 + retrainingJobs.value.length}`,
    status: 'running',
    started_at: new Date().toLocaleString('zh-CN'),
    dataset_size: 12800,
    progress: 0,
  }
  retrainingJobs.value.unshift(newJob)

  try {
    await fetch('/api/v1/model/retrain', { method: 'POST' })
  } catch {
    // API may not be available in demo
  }
}

onMounted(() => {
  renderTrendChart()
  renderVolumeChart()
  renderConfidenceChart()
})

function renderTrendChart() {
  const chart = echarts.init(trendChart.value)
  const days = Array.from({ length: 30 }, (_, i) => `6/${i + 1}`)
  const accuracy = Array.from({ length: 30 }, (_, i) => (91 + Math.sin(i / 5) * 2 + (Math.random() - 0.5)).toFixed(1))
  const f1 = Array.from({ length: 30 }, (_, i) => (89 + Math.sin(i / 4) * 2.5 + (Math.random() - 0.5)).toFixed(1))
  const confidence = Array.from({ length: 30 }, (_, i) => (86 + Math.cos(i / 6) * 3 + (Math.random() - 0.5)).toFixed(1))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: '#1a2a3a', borderColor: '#1e4a7a', textStyle: { color: '#7eb8d8' } },
    legend: { data: ['准确率', 'F1分数', '平均置信度'], textStyle: { color: '#7eb8d8' }, top: 0 },
    grid: { top: 40, right: 20, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: days, axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' } },
    yAxis: { type: 'value', min: 80, max: 100, axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8', formatter: '{value}%' }, splitLine: { lineStyle: { color: '#1e4a7a' } } },
    series: [
      { name: '准确率', type: 'line', smooth: true, data: accuracy, lineStyle: { color: '#00d4ff' }, itemStyle: { color: '#00d4ff' } },
      { name: 'F1分数', type: 'line', smooth: true, data: f1, lineStyle: { color: '#00ff88' }, itemStyle: { color: '#00ff88' } },
      { name: '平均置信度', type: 'line', smooth: true, data: confidence, lineStyle: { color: '#ffa500' }, itemStyle: { color: '#ffa500' } },
    ],
  })
}

function renderVolumeChart() {
  const chart = echarts.init(volumeChart.value)
  const days = Array.from({ length: 30 }, (_, i) => `6/${i + 1}`)
  const volume = Array.from({ length: 30 }, () => Math.floor(Math.random() * 300 + 500))

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: '#1a2a3a', borderColor: '#1e4a7a', textStyle: { color: '#7eb8d8' } },
    grid: { top: 20, right: 20, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: days, axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8', rotate: 45 } },
    yAxis: { type: 'value', axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' }, splitLine: { lineStyle: { color: '#1e4a7a' } } },
    series: [{ type: 'bar', data: volume, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#00d4ff' }, { offset: 1, color: 'rgba(0,212,255,0.2)' }]) } }],
  })
}

function renderConfidenceChart() {
  const chart = echarts.init(confidenceChart.value)
  const bins = ['50-60%', '60-70%', '70-80%', '80-90%', '90-95%', '95-100%']
  const counts = [12, 45, 128, 356, 489, 623]

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis', backgroundColor: '#1a2a3a', borderColor: '#1e4a7a', textStyle: { color: '#7eb8d8' } },
    grid: { top: 20, right: 20, bottom: 30, left: 50 },
    xAxis: { type: 'category', data: bins, axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' } },
    yAxis: { type: 'value', axisLine: { lineStyle: { color: '#1e4a7a' } }, axisLabel: { color: '#7eb8d8' }, splitLine: { lineStyle: { color: '#1e4a7a' } } },
    series: [{ type: 'bar', data: counts, itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#00ff88' }, { offset: 1, color: 'rgba(0,255,136,0.2)' }]) } }],
  })
}
</script>

<style scoped>
.model-monitoring h2 { color: #00d4ff; margin-bottom: 16px; }

.stats-row { display: flex; gap: 16px; margin-bottom: 20px; }
.stat-card {
  flex: 1; background: linear-gradient(135deg, #1a2a3a, #0f1923);
  border: 1px solid #1e4a7a; border-radius: 8px; padding: 20px; text-align: center;
}
.stat-value { font-size: 32px; font-weight: bold; color: #00d4ff; }
.stat-value.accent { color: #00ff88; }
.stat-value.warning { color: #ffa500; }
.stat-card.danger .stat-value { color: #ff4444; }
.stat-label { font-size: 13px; color: #7eb8d8; margin-top: 4px; }

.charts-row { margin-bottom: 20px; }
.charts-row.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.chart-card {
  background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px;
}
.chart-card.full-width { width: 100%; }
.chart-card h3 { font-size: 14px; color: #7eb8d8; margin-bottom: 8px; }
.chart-container { height: 280px; }

.panel {
  background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 20px; margin-bottom: 20px;
}
.panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.panel-header h3 { font-size: 14px; color: #7eb8d8; }

.alerts-table { width: 100%; border-collapse: collapse; }
.alerts-table th {
  text-align: left; padding: 10px 12px; font-size: 12px; color: #7eb8d8;
  border-bottom: 1px solid #1e4a7a; background: #0f1923;
}
.alerts-table td { padding: 10px 12px; font-size: 13px; color: #c0d8e8; border-bottom: 1px solid #1e4a7a; }

.severity-badge {
  display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold;
}
.severity-badge.critical { background: rgba(255,68,68,0.2); color: #ff4444; }
.severity-badge.high { background: rgba(255,136,0,0.2); color: #ff8800; }
.severity-badge.medium { background: rgba(255,165,0,0.2); color: #ffa500; }

.resolve-btn {
  background: transparent; border: 1px solid #1e4a7a; color: #7eb8d8; border-radius: 4px;
  padding: 4px 10px; font-size: 12px; cursor: pointer; transition: all 0.2s;
}
.resolve-btn:hover { border-color: #00d4ff; color: #00d4ff; }

.retrain-btn {
  background: linear-gradient(135deg, #00d4ff, #0088cc); color: #fff;
  border: none; border-radius: 6px; padding: 8px 16px; font-size: 13px;
  cursor: pointer; font-weight: bold;
}
.retrain-btn:hover { opacity: 0.9; }

.jobs-timeline { display: flex; flex-direction: column; gap: 16px; }
.job-item { display: flex; gap: 12px; align-items: flex-start; }

.job-status-dot {
  width: 12px; height: 12px; border-radius: 50%; margin-top: 4px; flex-shrink: 0;
}
.job-status-dot.running { background: #00d4ff; box-shadow: 0 0 8px rgba(0,212,255,0.5); }
.job-status-dot.completed { background: #00ff88; }
.job-status-dot.failed { background: #ff4444; }
.job-status-dot.queued { background: #7eb8d8; }

.job-info { flex: 1; }
.job-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.job-name { color: #fff; font-size: 14px; font-weight: bold; }
.job-badge { font-size: 11px; padding: 2px 8px; border-radius: 10px; }
.job-badge.running { background: rgba(0,212,255,0.2); color: #00d4ff; }
.job-badge.completed { background: rgba(0,255,136,0.2); color: #00ff88; }
.job-badge.failed { background: rgba(255,68,68,0.2); color: #ff4444; }

.job-meta { font-size: 12px; color: #7eb8d8; margin-bottom: 6px; }

.progress-bar {
  position: relative; height: 18px; background: #0f1923; border-radius: 9px; overflow: hidden;
}
.progress-fill {
  height: 100%; background: linear-gradient(90deg, #00d4ff, #00ff88); border-radius: 9px; transition: width 0.5s;
}
.progress-text {
  position: absolute; top: 0; left: 50%; transform: translateX(-50%);
  font-size: 11px; line-height: 18px; color: #fff; font-weight: bold;
}

.job-result { font-size: 12px; color: #00ff88; }
</style>
