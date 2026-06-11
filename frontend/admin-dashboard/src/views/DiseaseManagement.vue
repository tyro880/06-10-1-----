<template>
  <div class="disease-management">
    <div class="header">
      <h2>病害知识库管理</h2>
      <div class="stats">
        <span class="stat">总数: {{ diseases.length }}</span>
        <span class="stat">活跃: {{ diseases.filter(d => d.is_active).length }}</span>
      </div>
    </div>

    <div class="filters">
      <select v-model="filterCategory">
        <option value="">全部类别</option>
        <option value="真菌病害">真菌病害</option>
        <option value="细菌病害">细菌病害</option>
        <option value="病毒病害">病毒病害</option>
        <option value="虫害">虫害</option>
      </select>
      <input v-model="searchQuery" placeholder="搜索病害名称..." class="search-input" />
    </div>

    <div class="disease-table">
      <table>
        <thead>
          <tr>
            <th>编码</th>
            <th>名称</th>
            <th>类别</th>
            <th>作物</th>
            <th>传播途径</th>
            <th>严重程度</th>
            <th>状态</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="d in filteredDiseases" :key="d.id">
            <td>{{ d.disease_code }}</td>
            <td>{{ d.name }}</td>
            <td><span class="tag" :class="categoryClass(d.category)">{{ d.category }}</span></td>
            <td>{{ d.affected_crops }}</td>
            <td>{{ d.spread_vector || '-' }}</td>
            <td>
              <div class="severity">
                <span v-for="i in 5" :key="i" :class="{ active: i <= d.severity_level }">●</span>
              </div>
            </td>
            <td><span class="status" :class="{ active: d.is_active }">{{ d.is_active ? '活跃' : '停用' }}</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="unknown-section">
      <h3>未知病害提交队列</h3>
      <div class="empty" v-if="!unknownSubmissions.length">暂无待审核的未知病害提交</div>
      <div class="unknown-card" v-for="s in unknownSubmissions" :key="s.id">
        <div class="unknown-info">
          <span class="unknown-status">{{ s.status }}</span>
          <span>诊断ID: {{ s.diagnosis_id }}</span>
          <span v-if="s.proposed_name">建议名称: {{ s.proposed_name }}</span>
        </div>
        <p v-if="s.description">{{ s.description }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const diseases = ref([
  { id: 1, disease_code: 'FUN001', name: '稻瘟病', category: '真菌病害', affected_crops: '水稻', spread_vector: 'wind', severity_level: 4, is_active: true },
  { id: 2, disease_code: 'FUN002', name: '水稻纹枯病', category: '真菌病害', affected_crops: '水稻', spread_vector: 'water', severity_level: 3, is_active: true },
  { id: 3, disease_code: 'FUN003', name: '小麦锈病', category: '真菌病害', affected_crops: '小麦', spread_vector: 'wind', severity_level: 4, is_active: true },
  { id: 4, disease_code: 'BAC001', name: '柑橘黄龙病', category: '细菌病害', affected_crops: '柑橘', spread_vector: 'insect', severity_level: 5, is_active: true },
  { id: 5, disease_code: 'VIR001', name: '大豆花叶病毒病', category: '病毒病害', affected_crops: '大豆', spread_vector: 'insect', severity_level: 3, is_active: true },
  { id: 6, disease_code: 'PES001', name: '玉米螟虫害', category: '虫害', affected_crops: '玉米', spread_vector: null, severity_level: 4, is_active: true },
])

const unknownSubmissions = ref([])
const filterCategory = ref('')
const searchQuery = ref('')

const filteredDiseases = computed(() => {
  return diseases.value.filter(d => {
    if (filterCategory.value && d.category !== filterCategory.value) return false
    if (searchQuery.value && !d.name.includes(searchQuery.value)) return false
    return true
  })
})

function categoryClass(cat) {
  if (cat.includes('真菌')) return 'fungi'
  if (cat.includes('细菌')) return 'bacteria'
  if (cat.includes('病毒')) return 'virus'
  if (cat.includes('虫')) return 'pest'
  return ''
}
</script>

<style scoped>
.disease-management { color: #e0e0e0; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.header h2 { color: #00d4ff; }
.stats { display: flex; gap: 16px; }
.stat { background: #1a2a3a; border: 1px solid #1e4a7a; padding: 6px 12px; border-radius: 6px; font-size: 13px; }
.filters { display: flex; gap: 12px; margin-bottom: 16px; }
.filters select, .search-input { background: #1a2a3a; border: 1px solid #1e4a7a; color: #e0e0e0; padding: 8px 12px; border-radius: 6px; font-size: 13px; }
.search-input { flex: 1; }
.disease-table { background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; overflow: hidden; margin-bottom: 24px; }
table { width: 100%; border-collapse: collapse; }
th { background: #0f1923; padding: 12px; text-align: left; color: #7eb8d8; font-size: 12px; border-bottom: 1px solid #1e4a7a; }
td { padding: 10px 12px; border-bottom: 1px solid #1e4a7a; font-size: 13px; }
tr:hover { background: rgba(0,212,255,0.05); }
.tag { padding: 2px 8px; border-radius: 4px; font-size: 11px; }
.tag.fungi { background: rgba(76,175,80,0.2); color: #4caf50; }
.tag.bacteria { background: rgba(255,152,0,0.2); color: #ff9800; }
.tag.virus { background: rgba(156,39,176,0.2); color: #ce93d8; }
.tag.pest { background: rgba(244,67,54,0.2); color: #ef5350; }
.severity span { color: #333; margin-right: 2px; }
.severity span.active { color: #ff9800; }
.status { padding: 2px 8px; border-radius: 4px; font-size: 11px; background: rgba(244,67,54,0.2); color: #ef5350; }
.status.active { background: rgba(76,175,80,0.2); color: #4caf50; }
.unknown-section { background: #1a2a3a; border: 1px solid #1e4a7a; border-radius: 8px; padding: 16px; }
.unknown-section h3 { color: #7eb8d8; margin-bottom: 12px; font-size: 14px; }
.empty { color: #555; font-size: 13px; }
.unknown-card { padding: 12px; border-bottom: 1px solid #1e4a7a; }
.unknown-info { display: flex; gap: 12px; font-size: 12px; color: #7eb8d8; }
.unknown-status { background: rgba(255,152,0,0.2); color: #ff9800; padding: 2px 6px; border-radius: 3px; }
</style>
