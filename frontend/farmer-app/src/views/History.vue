<template>
  <div class="history">
    <header class="page-header">
      <button @click="$router.back()" class="back-btn">&lt; 返回</button>
      <h2>诊断记录</h2>
    </header>
    <div class="list">
      <div class="empty" v-if="!records.length">
        <p>暂无诊断记录</p>
      </div>
      <div class="record-card" v-for="record in records" :key="record.id">
        <img :src="record.image_url" class="thumb" />
        <div class="info">
          <h4>{{ record.top1_disease || '诊断中' }}</h4>
          <p>置信度: {{ record.top1_confidence ? (record.top1_confidence * 100).toFixed(1) + '%' : '-' }}</p>
          <span class="date">{{ new Date(record.created_at).toLocaleDateString() }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { diagnosisApi } from '../api/index.js'

const records = ref([])

onMounted(async () => {
  try {
    const res = await diagnosisApi.history()
    records.value = res.data.items
  } catch (err) {
    console.error('Failed to load history', err)
  }
})
</script>

<style scoped>
.history { min-height: 100vh; background: #f5f5f5; }
.page-header { display: flex; align-items: center; padding: 16px; background: #fff; gap: 12px; }
.back-btn { border: none; background: none; font-size: 16px; cursor: pointer; }
.list { padding: 16px; }
.empty { text-align: center; padding: 40px; color: #999; }
.record-card { display: flex; background: #fff; border-radius: 8px; padding: 12px; margin-bottom: 12px; }
.thumb { width: 60px; height: 60px; border-radius: 8px; object-fit: cover; margin-right: 12px; }
.info h4 { font-size: 15px; margin-bottom: 4px; }
.info p { font-size: 13px; color: #666; }
.date { font-size: 11px; color: #999; }
</style>
