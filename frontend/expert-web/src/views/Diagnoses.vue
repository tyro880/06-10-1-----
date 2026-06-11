<template>
  <div>
    <h1>诊断审核</h1>
    <el-alert title="审核农户提交的诊断结果，提供反馈以提升模型准确率" type="info" show-icon style="margin-bottom: 20px" />

    <!-- Filter buttons -->
    <div style="margin-bottom: 16px">
      <el-radio-group v-model="filterType" @change="applyFilter">
        <el-radio-button label="all">全部</el-radio-button>
        <el-radio-button label="known">已知病害</el-radio-button>
        <el-radio-button label="unknown">未知病害</el-radio-button>
      </el-radio-group>
    </div>

    <el-table :data="filteredDiagnoses" stripe>
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="original_filename" label="图片" width="100" />
      <el-table-column prop="top1_disease" label="诊断结果">
        <template #default="{ row }">
          <span>{{ row.top1_disease }}</span>
          <el-tag v-if="row.fusion_model_used" size="small" type="warning" style="margin-left: 8px">融合模型</el-tag>
          <el-tag v-if="row.is_unknown" size="small" type="danger" style="margin-left: 8px">未知病害</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="top1_confidence" label="置信度" width="100">
        <template #default="{ row }">{{ (row.top1_confidence * 100).toFixed(1) }}%</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100" />
      <el-table-column prop="created_at" label="时间" width="120" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" type="success">确认正确</el-button>
          <el-button size="small" type="danger">标记错误</el-button>
          <el-button v-if="row.is_unknown" size="small" type="warning" @click="openReviewPanel(row)">审核</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Unknown disease review panel -->
    <el-drawer v-model="reviewPanelVisible" title="未知病害审核" size="40%">
      <div v-if="currentReviewItem">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="图片文件">{{ currentReviewItem.original_filename }}</el-descriptions-item>
          <el-descriptions-item label="AI诊断结果">{{ currentReviewItem.top1_disease }}</el-descriptions-item>
          <el-descriptions-item label="置信度">{{ (currentReviewItem.top1_confidence * 100).toFixed(1) }}%</el-descriptions-item>
          <el-descriptions-item label="提交时间">{{ currentReviewItem.created_at }}</el-descriptions-item>
        </el-descriptions>
        <el-divider />
        <el-form label-width="100px" style="margin-top: 20px">
          <el-form-item label="实际病害名称">
            <el-input v-model="reviewForm.actual_disease" placeholder="请输入确认的病害名称" />
          </el-form-item>
          <el-form-item label="审核意见">
            <el-input v-model="reviewForm.comment" type="textarea" :rows="4" placeholder="请输入审核意见" />
          </el-form-item>
          <el-form-item label="是否纳入训练">
            <el-switch v-model="reviewForm.include_in_training" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="submitReview">提交审核</el-button>
            <el-button @click="reviewPanelVisible = false">取消</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'

const filterType = ref('all')

const diagnoses = ref([
  { id: 1, original_filename: 'leaf_01.jpg', top1_disease: '稻瘟病', top1_confidence: 0.87, status: 'completed', created_at: '2026-06-10', is_unknown: false, fusion_model_used: true },
  { id: 2, original_filename: 'leaf_02.jpg', top1_disease: '小麦锈病', top1_confidence: 0.93, status: 'completed', created_at: '2026-06-10', is_unknown: false, fusion_model_used: false },
  { id: 3, original_filename: 'leaf_03.jpg', top1_disease: '未识别病害', top1_confidence: 0.32, status: 'pending_review', created_at: '2026-06-11', is_unknown: true, fusion_model_used: true },
  { id: 4, original_filename: 'leaf_04.jpg', top1_disease: '疑似新型斑点病', top1_confidence: 0.41, status: 'pending_review', created_at: '2026-06-11', is_unknown: true, fusion_model_used: false },
])

const filteredDiagnoses = computed(() => {
  if (filterType.value === 'all') return diagnoses.value
  if (filterType.value === 'known') return diagnoses.value.filter(d => !d.is_unknown)
  if (filterType.value === 'unknown') return diagnoses.value.filter(d => d.is_unknown)
  return diagnoses.value
})

function applyFilter() {
  // filter is reactive via computed
}

// Review panel
const reviewPanelVisible = ref(false)
const currentReviewItem = ref(null)
const reviewForm = ref({
  actual_disease: '',
  comment: '',
  include_in_training: true,
})

function openReviewPanel(row) {
  currentReviewItem.value = row
  reviewForm.value = {
    actual_disease: '',
    comment: '',
    include_in_training: true,
  }
  reviewPanelVisible.value = true
}

function submitReview() {
  ElMessage.success('审核已提交')
  reviewPanelVisible.value = false
}
</script>
