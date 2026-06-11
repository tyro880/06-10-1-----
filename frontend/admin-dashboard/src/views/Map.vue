<template>
  <div class="map-view">
    <div class="map-header">
      <h2>区域风险地图</h2>
      <button class="toggle-btn" :class="{ active: showSimulation }" @click="toggleSimulation">
        {{ showSimulation ? '隐藏扩散模拟' : '显示扩散模拟' }}
      </button>
    </div>
    <div class="map-placeholder">
      <p>地图组件加载区域</p>
      <p class="hint">集成百度地图/高德地图 API 展示各区域病虫害风险热力图</p>
    </div>

    <!-- Simulation Overlay -->
    <div v-if="showSimulation" class="simulation-overlay">
      <h3>最近一次扩散模拟结果</h3>
      <div class="sim-region-list">
        <div v-for="r in simulationRegions" :key="r.region" class="sim-region-item"
             :style="{ borderLeftColor: infectionColor(r.infection_risk) }">
          <span class="sim-name">{{ r.region }}</span>
          <div class="sim-bar">
            <div class="sim-fill" :style="{ width: r.infection_risk * 100 + '%', background: infectionColor(r.infection_risk) }"></div>
          </div>
          <span class="sim-level" :style="{ color: infectionColor(r.infection_risk) }">
            {{ (r.infection_risk * 100).toFixed(0) }}%
          </span>
        </div>
      </div>
    </div>

    <div class="region-list">
      <div class="region-item" v-for="r in regions" :key="r.region">
        <span class="name">{{ r.region }}</span>
        <div class="risk-bar">
          <div class="risk-fill" :style="{ width: r.risk_level * 100 + '%', background: riskColor(r.risk_level) }"></div>
        </div>
        <span class="level">{{ (r.risk_level * 100).toFixed(0) }}%</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const showSimulation = ref(false)

const regions = ref([
  { region: '山东省济南市', risk_level: 0.82 },
  { region: '河南省郑州市', risk_level: 0.65 },
  { region: '江苏省南京市', risk_level: 0.73 },
  { region: '安徽省合肥市', risk_level: 0.41 },
  { region: '浙江省杭州市', risk_level: 0.28 },
])

const simulationRegions = ref([
  { region: '山东省济南市', infection_risk: 0.91 },
  { region: '河南省郑州市', infection_risk: 0.72 },
  { region: '江苏省南京市', infection_risk: 0.58 },
  { region: '安徽省合肥市', infection_risk: 0.35 },
  { region: '浙江省杭州市', infection_risk: 0.12 },
])

function toggleSimulation() {
  showSimulation.value = !showSimulation.value
  if (showSimulation.value) {
    fetchSimulationData()
  }
}

async function fetchSimulationData() {
  try {
    const response = await fetch('/api/v1/simulations/latest')
    if (response.ok) {
      const data = await response.json()
      if (data.regions) {
        simulationRegions.value = data.regions
      }
    }
  } catch {
    // Use default demo data
  }
}

function riskColor(level) {
  if (level > 0.7) return '#ff4444'
  if (level > 0.4) return '#ffa500'
  return '#00ff88'
}

function infectionColor(level) {
  if (level > 0.7) return '#ff4444'
  if (level > 0.4) return '#ffa500'
  return '#00ff88'
}
</script>

<style scoped>
.map-view h2 { color: #00d4ff; }
.map-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.toggle-btn {
  background: transparent; border: 1px solid #1e4a7a; color: #7eb8d8;
  border-radius: 6px; padding: 8px 16px; font-size: 13px; cursor: pointer; transition: all 0.2s;
}
.toggle-btn:hover { border-color: #00d4ff; color: #00d4ff; }
.toggle-btn.active { background: rgba(0,212,255,0.15); border-color: #00d4ff; color: #00d4ff; }
.map-placeholder { background: #1a2a3a; border: 1px dashed #1e4a7a; border-radius: 8px; height: 300px; display: flex; flex-direction: column; align-items: center; justify-content: center; margin-bottom: 20px; }
.map-placeholder p { color: #7eb8d8; }
.hint { font-size: 12px; opacity: 0.6; margin-top: 8px; }

.simulation-overlay {
  background: #1a2a3a; border: 1px solid #00d4ff; border-radius: 8px; padding: 16px; margin-bottom: 20px;
  box-shadow: 0 0 12px rgba(0,212,255,0.1);
}
.simulation-overlay h3 { font-size: 14px; color: #00d4ff; margin-bottom: 12px; }
.sim-region-list { display: flex; flex-direction: column; gap: 8px; }
.sim-region-item {
  display: flex; align-items: center; padding: 8px 12px;
  background: #0f1923; border-radius: 6px; border-left: 3px solid;
}
.sim-name { width: 150px; color: #7eb8d8; font-size: 13px; }
.sim-bar { flex: 1; height: 8px; background: #1a2a3a; border-radius: 4px; overflow: hidden; margin: 0 12px; }
.sim-fill { height: 100%; border-radius: 4px; transition: width 0.5s; }
.sim-level { width: 50px; text-align: right; font-weight: bold; font-size: 13px; }

.region-list { background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px; }
.region-item { display: flex; align-items: center; padding: 10px 0; border-bottom: 1px solid #1e4a7a; }
.region-item:last-child { border: none; }
.name { width: 150px; color: #7eb8d8; }
.risk-bar { flex: 1; height: 8px; background: #0f1923; border-radius: 4px; overflow: hidden; margin: 0 12px; }
.risk-fill { height: 100%; border-radius: 4px; transition: width 0.5s; }
.level { width: 50px; text-align: right; font-weight: bold; }
</style>
