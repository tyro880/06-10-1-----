<template>
  <div class="diagnosis">
    <header class="page-header">
      <button @click="$router.back()" class="back-btn">&lt; 返回</button>
      <h2>拍照诊断</h2>
    </header>
    <div class="upload-area">
      <input type="file" accept="image/*" capture="environment" @change="handleFileChange" ref="fileInput" hidden>
      <div class="upload-box" @click="$refs.fileInput.click()">
        <img v-if="previewUrl" :src="previewUrl" class="preview-img" />
        <div v-else class="placeholder">
          <span class="icon">📷</span>
          <p>点击拍照或选择图片</p>
        </div>
      </div>
    </div>

    <!-- Device selector -->
    <div class="device-selector" v-if="devices.length">
      <label>选择传感器设备 (可选)</label>
      <select v-model="selectedDevice">
        <option value="">不关联设备</option>
        <option v-for="d in devices" :key="d.id" :value="d.id">{{ d.name }}</option>
      </select>
    </div>

    <button class="submit-btn" :disabled="!selectedFile || loading" @click="submitDiagnosis">
      {{ loading ? '诊断中...' : '开始诊断' }}
    </button>

    <!-- Multimodal fusion badge -->
    <div v-if="result && result.fusion_model_used" class="fusion-badge">
      <span class="badge-icon">🔗</span>
      <span class="badge-text">多模态融合诊断</span>
      <span v-if="result.fusion_improvement_delta" class="badge-delta">
        +{{ (result.fusion_improvement_delta * 100).toFixed(1) }}% 精度提升
      </span>
    </div>

    <!-- Unknown disease warning -->
    <div v-if="result && result.is_unknown" class="unknown-card">
      <div class="unknown-warning">
        <span class="warning-icon">⚠️</span>
        <p>该病害尚未被识别，可能是新型病害</p>
      </div>
      <button class="report-btn" :disabled="reportingUnknown" @click="reportUnknownDisease">
        {{ reportingUnknown ? '提交中...' : '报告未知病害' }}
      </button>
      <p v-if="reportSuccess" class="report-success">已成功提交报告，感谢您的反馈！</p>
    </div>

    <div v-if="result && !result.is_unknown" class="result-card">
      <h3>诊断结果</h3>
      <div class="result-item" v-for="(item, idx) in resultList" :key="idx">
        <span class="rank">TOP{{ idx + 1 }}</span>
        <span class="disease-name">{{ item.disease }}</span>
        <span class="confidence">{{ (item.confidence * 100).toFixed(1) }}%</span>
      </div>
      <p class="time">推理耗时: {{ result.inference_time_ms }}ms</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { diagnosisApi, sensorApi } from '../api/index.js'

const fileInput = ref(null)
const selectedFile = ref(null)
const previewUrl = ref(null)
const loading = ref(false)
const result = ref(null)

// Device selector state
const devices = ref([])
const selectedDevice = ref('')

// Unknown disease report state
const reportingUnknown = ref(false)
const reportSuccess = ref(false)

const resultList = computed(() => {
  if (!result.value) return []
  return [
    { disease: result.value.top1_disease, confidence: result.value.top1_confidence },
    { disease: result.value.top2_disease, confidence: result.value.top2_confidence },
    { disease: result.value.top3_disease, confidence: result.value.top3_confidence },
  ]
})

onMounted(async () => {
  try {
    const res = await sensorApi.devices()
    devices.value = res.data.devices || res.data || []
  } catch (err) {
    console.error('Failed to load devices:', err)
  }
})

function handleFileChange(e) {
  const file = e.target.files[0]
  if (file) {
    selectedFile.value = file
    previewUrl.value = URL.createObjectURL(file)
    result.value = null
    reportSuccess.value = false
  }
}

async function submitDiagnosis() {
  if (!selectedFile.value) return
  loading.value = true
  reportSuccess.value = false
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    if (selectedDevice.value) {
      formData.append('device_id', selectedDevice.value)
    }
    const res = await diagnosisApi.upload(formData)
    result.value = res.data
  } catch (err) {
    alert('诊断失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    loading.value = false
  }
}

async function reportUnknownDisease() {
  reportingUnknown.value = true
  try {
    const payload = {
      diagnosis_id: result.value.id,
      image_url: result.value.image_url,
    }
    await diagnosisApi.reportUnknown(payload)
    reportSuccess.value = true
  } catch (err) {
    alert('报告提交失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    reportingUnknown.value = false
  }
}
</script>

<style scoped>
.diagnosis { min-height: 100vh; background: #f5f5f5; }
.page-header { display: flex; align-items: center; padding: 16px; background: #fff; gap: 12px; }
.back-btn { border: none; background: none; font-size: 16px; cursor: pointer; }
.page-header h2 { font-size: 18px; }
.upload-area { padding: 20px; }
.upload-box { background: #fff; border: 2px dashed #ddd; border-radius: 12px; min-height: 250px; display: flex; align-items: center; justify-content: center; cursor: pointer; overflow: hidden; }
.preview-img { width: 100%; height: 250px; object-fit: cover; }
.placeholder { text-align: center; color: #999; }
.placeholder .icon { font-size: 48px; }
.submit-btn { display: block; width: calc(100% - 40px); margin: 0 20px; padding: 14px; background: #43e97b; color: #fff; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; }
.submit-btn:disabled { background: #ccc; }
.result-card { margin: 20px; padding: 16px; background: #fff; border-radius: 12px; }
.result-card h3 { font-size: 16px; margin-bottom: 12px; }
.result-item { display: flex; align-items: center; padding: 8px 0; border-bottom: 1px solid #f0f0f0; }
.rank { background: #43e97b; color: #fff; padding: 2px 8px; border-radius: 4px; font-size: 12px; margin-right: 12px; }
.disease-name { flex: 1; }
.confidence { font-weight: bold; color: #333; }
.time { margin-top: 12px; font-size: 12px; color: #999; }

/* Device selector */
.device-selector { padding: 0 20px 16px; }
.device-selector label { display: block; font-size: 14px; color: #666; margin-bottom: 6px; }
.device-selector select { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; background: #fff; }

/* Fusion badge */
.fusion-badge { display: flex; align-items: center; gap: 8px; margin: 12px 20px; padding: 10px 14px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 8px; color: #fff; font-size: 13px; }
.badge-icon { font-size: 16px; }
.badge-text { font-weight: 600; }
.badge-delta { margin-left: auto; background: rgba(255,255,255,0.2); padding: 2px 8px; border-radius: 4px; font-size: 12px; }

/* Unknown disease card */
.unknown-card { margin: 20px; padding: 16px; background: #fff; border-radius: 12px; border: 2px solid #ffa726; }
.unknown-warning { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.warning-icon { font-size: 24px; }
.unknown-warning p { font-size: 14px; color: #e65100; font-weight: 500; margin: 0; }
.report-btn { width: 100%; padding: 12px; background: #ff9800; color: #fff; border: none; border-radius: 8px; font-size: 15px; cursor: pointer; }
.report-btn:disabled { background: #ccc; }
.report-success { margin-top: 10px; font-size: 13px; color: #43a047; text-align: center; }
</style>
