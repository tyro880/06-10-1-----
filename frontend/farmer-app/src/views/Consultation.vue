<template>
  <div class="consultation">
    <header class="page-header">
      <button @click="$router.back()" class="back-btn">&lt; 返回</button>
      <h2>专家会诊</h2>
    </header>
    <div class="content">
      <div class="section">
        <h3>预约咨询</h3>
        <div class="form-group">
          <label>咨询主题</label>
          <input v-model="topic" placeholder="描述您的问题" />
        </div>
        <button class="submit-btn" @click="bookConsultation">提交预约</button>
      </div>
      <div class="section">
        <h3>我的咨询</h3>
        <div class="empty" v-if="!consultations.length">暂无咨询记录</div>
        <div class="consult-card" v-for="c in consultations" :key="c.id">
          <div class="card-header">
            <div class="status-badge" :class="c.status">{{ statusLabel(c.status) }}</div>
            <!-- SLA indicator -->
            <div v-if="c.status === 'active' && getSlaRemaining(c) !== null" class="sla-indicator" :class="{ urgent: getSlaRemaining(c) < 30 }">
              <span class="sla-icon">⏱️</span>
              <span>{{ formatSlaRemaining(getSlaRemaining(c)) }}</span>
            </div>
          </div>
          <p class="card-topic">{{ c.topic }}</p>

          <!-- Auto-assigned expert info -->
          <div v-if="c.auto_assigned && c.assigned_expert" class="auto-assign-info">
            <span class="assign-badge">已为您智能匹配专家</span>
            <div class="expert-info">
              <span class="expert-name">{{ c.assigned_expert.name }}</span>
              <span class="expert-title">{{ c.assigned_expert.title }}</span>
            </div>
          </div>

          <!-- Rating dialog for completed consultations -->
          <div v-if="c.status === 'completed' && !c.rated" class="rating-section">
            <p class="rating-label">请对本次咨询进行评价：</p>
            <div class="star-rating">
              <span
                v-for="star in 5"
                :key="star"
                class="star"
                :class="{ active: (ratingState[c.id]?.score || 0) >= star }"
                @click="setRating(c.id, star)"
              >★</span>
            </div>
            <textarea
              v-model="ratingState[c.id].feedback"
              class="rating-feedback"
              placeholder="补充评价（选填）"
              rows="2"
            ></textarea>
            <button
              class="rate-btn"
              :disabled="!ratingState[c.id]?.score || ratingState[c.id]?.submitting"
              @click="submitRating(c)"
            >
              {{ ratingState[c.id]?.submitting ? '提交中...' : '提交评价' }}
            </button>
          </div>
          <div v-if="c.rated" class="rated-info">
            <span>已评价</span>
            <span class="rated-stars">{{ '★'.repeat(c.rating_score) }}{{ '☆'.repeat(5 - c.rating_score) }}</span>
          </div>

          <span class="date">{{ new Date(c.created_at).toLocaleDateString() }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { consultationApi } from '../api/index.js'

const topic = ref('')
const consultations = ref([])
const ratingState = reactive({})
let slaTimer = null

const statusLabels = {
  pending: '待处理',
  active: '进行中',
  completed: '已完成',
}

function statusLabel(status) {
  return statusLabels[status] || status
}

function getSlaRemaining(consultation) {
  if (!consultation.created_at) return null
  const ts = consultation.created_at
  const created = new Date(ts.endsWith('Z') ? ts : ts + 'Z').getTime()
  const slaDeadline = created + 2 * 60 * 60 * 1000 // 2 hours
  const remaining = Math.floor((slaDeadline - Date.now()) / 60000) // minutes
  if (remaining < 0) return 0
  return remaining
}

function formatSlaRemaining(minutes) {
  if (minutes <= 0) return '已超时'
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  if (h > 0) return `${h}小时${m}分钟内响应`
  return `${m}分钟内响应`
}

function initRatingState() {
  consultations.value.forEach(c => {
    if (c.status === 'completed' && !c.rated && !ratingState[c.id]) {
      ratingState[c.id] = { score: 0, feedback: '', submitting: false }
    }
  })
}

function setRating(consultationId, score) {
  if (!ratingState[consultationId]) {
    ratingState[consultationId] = { score: 0, feedback: '', submitting: false }
  }
  ratingState[consultationId].score = score
}

async function submitRating(consultation) {
  const state = ratingState[consultation.id]
  if (!state || !state.score) return
  state.submitting = true
  try {
    await consultationApi.rate(consultation.id, {
      score: state.score,
      feedback: state.feedback,
    })
    consultation.rated = true
    consultation.rating_score = state.score
  } catch (err) {
    alert('评价提交失败: ' + (err.response?.data?.detail || err.message))
  } finally {
    state.submitting = false
  }
}

onMounted(async () => {
  try {
    const res = await consultationApi.list()
    consultations.value = res.data.items
    initRatingState()
  } catch (err) {
    console.error(err)
  }
  // Update SLA timer every minute
  slaTimer = setInterval(() => {
    // Trigger reactivity update for SLA remaining by shallow-copying
    consultations.value = [...consultations.value]
  }, 60000)
})

onUnmounted(() => {
  if (slaTimer) clearInterval(slaTimer)
})

async function bookConsultation() {
  if (!topic.value) return
  try {
    await consultationApi.create({ topic: topic.value })
    topic.value = ''
    const res = await consultationApi.list()
    consultations.value = res.data.items
    initRatingState()
  } catch (err) {
    alert('预约失败')
  }
}
</script>

<style scoped>
.consultation { min-height: 100vh; background: #f5f5f5; }
.page-header { display: flex; align-items: center; padding: 16px; background: #fff; gap: 12px; }
.back-btn { border: none; background: none; font-size: 16px; cursor: pointer; }
.content { padding: 16px; }
.section { background: #fff; border-radius: 12px; padding: 16px; margin-bottom: 16px; }
.section h3 { font-size: 16px; margin-bottom: 12px; }
.form-group { margin-bottom: 12px; }
.form-group label { display: block; font-size: 14px; color: #666; margin-bottom: 4px; }
.form-group input { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
.submit-btn { width: 100%; padding: 12px; background: #43e97b; color: #fff; border: none; border-radius: 8px; font-size: 15px; }
.consult-card { padding: 12px; border-bottom: 1px solid #f0f0f0; }
.card-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }
.status-badge { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 12px; background: #e0e0e0; }
.status-badge.active { background: #43e97b; color: #fff; }
.status-badge.completed { background: #999; color: #fff; }
.status-badge.pending { background: #ffa726; color: #fff; }
.card-topic { margin: 0 0 8px; font-size: 14px; }
.date { font-size: 11px; color: #999; }

/* SLA indicator */
.sla-indicator { display: flex; align-items: center; gap: 4px; font-size: 12px; color: #1976d2; background: #e3f2fd; padding: 3px 8px; border-radius: 4px; }
.sla-indicator.urgent { color: #d32f2f; background: #ffebee; }
.sla-icon { font-size: 14px; }

/* Auto-assigned expert */
.auto-assign-info { margin: 8px 0; padding: 10px; background: #e8f5e9; border-radius: 8px; }
.assign-badge { display: inline-block; font-size: 12px; color: #2e7d32; font-weight: 600; margin-bottom: 6px; }
.expert-info { display: flex; gap: 8px; align-items: center; }
.expert-name { font-size: 14px; font-weight: 500; color: #333; }
.expert-title { font-size: 12px; color: #666; }

/* Rating section */
.rating-section { margin-top: 12px; padding: 12px; background: #fff9c4; border-radius: 8px; }
.rating-label { font-size: 13px; color: #555; margin: 0 0 8px; }
.star-rating { display: flex; gap: 4px; margin-bottom: 8px; }
.star { font-size: 24px; color: #ddd; cursor: pointer; transition: color 0.2s; }
.star.active { color: #ffc107; }
.star:hover { color: #ffb300; }
.rating-feedback { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 6px; font-size: 13px; resize: none; }
.rate-btn { margin-top: 8px; width: 100%; padding: 10px; background: #43e97b; color: #fff; border: none; border-radius: 6px; font-size: 14px; cursor: pointer; }
.rate-btn:disabled { background: #ccc; }
.rated-info { margin-top: 8px; font-size: 13px; color: #666; display: flex; gap: 8px; align-items: center; }
.rated-stars { color: #ffc107; }
</style>
