<template>
  <div class="alerts-view">
    <h2>预警中心</h2>
    <div class="alert-list">
      <div class="alert-item" :class="alert.severity" v-for="alert in alerts" :key="alert.id">
        <div class="alert-icon">{{ severityIcon(alert.severity) }}</div>
        <div class="alert-info">
          <h4>{{ alert.description }}</h4>
          <p>设备: {{ alert.device_name }} | 区域: {{ alert.region }}</p>
        </div>
        <div class="alert-time">{{ alert.time }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const alerts = ref([
  { id: 1, severity: 'critical', description: '温度传感器异常: 当前42.5°C, 偏离均值4.2σ', device_name: '田间站-A01', region: '山东省', time: '10:23' },
  { id: 2, severity: 'high', description: '土壤湿度骤降, 疑似设备故障', device_name: '灌溉站-B03', region: '河南省', time: '09:45' },
  { id: 3, severity: 'medium', description: '稻瘟病风险升至72%, 建议关注', device_name: '气象站-C02', region: '江苏省', time: '08:30' },
  { id: 4, severity: 'medium', description: '湿度持续偏高, 真菌病害风险增加', device_name: '大棚-D01', region: '安徽省', time: '07:15' },
])

function severityIcon(s) {
  const map = { critical: '!!!', high: '!!', medium: '!', low: 'i' }
  return map[s] || '?'
}
</script>

<style scoped>
.alerts-view h2 { color: #00d4ff; margin-bottom: 16px; }
.alert-list { display: flex; flex-direction: column; gap: 12px; }
.alert-item { display: flex; align-items: center; background: #1a2a3a; border-radius: 8px; padding: 16px; border-left: 4px solid; }
.alert-item.critical { border-color: #ff4444; }
.alert-item.high { border-color: #ff8800; }
.alert-item.medium { border-color: #ffa500; }
.alert-icon { width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; border-radius: 50%; background: rgba(255,68,68,0.2); color: #ff4444; font-weight: bold; margin-right: 12px; }
.alert-item.high .alert-icon { background: rgba(255,136,0,0.2); color: #ff8800; }
.alert-item.medium .alert-icon { background: rgba(255,165,0,0.2); color: #ffa500; }
.alert-info { flex: 1; }
.alert-info h4 { font-size: 14px; margin-bottom: 4px; }
.alert-info p { font-size: 12px; color: #7eb8d8; }
.alert-time { color: #5ab8e8; font-size: 13px; }
</style>
