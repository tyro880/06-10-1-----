<template>
  <div>
    <h1>专家资料管理</h1>

    <el-row :gutter="20">
      <!-- Left: Profile Form -->
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <span>个人信息设置</span>
          </template>
          <el-form :model="profileForm" label-width="140px">
            <el-form-item label="专业领域">
              <el-select
                v-model="profileForm.specializations"
                multiple
                filterable
                placeholder="选择专业领域"
                style="width: 100%"
              >
                <el-option
                  v-for="tag in specializationOptions"
                  :key="tag"
                  :label="tag"
                  :value="tag"
                />
              </el-select>
              <div style="margin-top: 8px">
                <el-tag
                  v-for="tag in profileForm.specializations"
                  :key="tag"
                  closable
                  type="success"
                  style="margin-right: 6px; margin-bottom: 6px"
                  @close="removeSpecialization(tag)"
                >
                  {{ tag }}
                </el-tag>
              </div>
            </el-form-item>

            <el-form-item label="服务区域">
              <el-select
                v-model="profileForm.regions"
                multiple
                filterable
                placeholder="选择服务区域"
                style="width: 100%"
              >
                <el-option
                  v-for="region in regionOptions"
                  :key="region"
                  :label="region"
                  :value="region"
                />
              </el-select>
            </el-form-item>

            <el-form-item label="最大并发咨询数">
              <el-slider
                v-model="profileForm.max_concurrent"
                :min="1"
                :max="10"
                :step="1"
                show-stops
                :marks="concurrentMarks"
                style="padding: 0 12px"
              />
              <span style="margin-left: 12px; color: #606266">当前: {{ profileForm.max_concurrent }}</span>
            </el-form-item>

            <el-form-item label="接诊状态">
              <el-switch
                v-model="profileForm.available"
                active-text="在线接诊"
                inactive-text="暂停接诊"
                active-color="#67C23A"
                inactive-color="#F56C6C"
              />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" @click="saveProfile">保存设置</el-button>
              <el-button @click="resetProfile">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- Right: Metrics -->
      <el-col :span="8">
        <el-card shadow="hover" style="margin-bottom: 16px">
          <template #header>
            <span>服务指标</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="平均响应时间">
              <span style="font-size: 18px; font-weight: bold; color: #409EFF">{{ metrics.avg_response_time }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="总咨询数">
              <span style="font-size: 18px; font-weight: bold; color: #67C23A">{{ metrics.total_consultations }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="满意度评分">
              <span style="font-size: 18px; font-weight: bold; color: #E6A23C">{{ metrics.satisfaction_score }}</span>
              <span style="color: #909399; margin-left: 4px">/ 5.0</span>
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <el-card shadow="hover">
          <template #header>
            <span>当前状态</span>
          </template>
          <div style="text-align: center; padding: 20px 0">
            <el-tag :type="profileForm.available ? 'success' : 'danger'" size="large" effect="dark">
              {{ profileForm.available ? '在线接诊中' : '暂停接诊' }}
            </el-tag>
            <p style="margin-top: 12px; color: #606266">
              并发上限: {{ profileForm.max_concurrent }} 个咨询
            </p>
            <p style="color: #909399">
              专业领域: {{ profileForm.specializations.length }} 项
            </p>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { ElMessage } from 'element-plus'

const specializationOptions = [
  '真菌病害',
  '细菌病害',
  '病毒病害',
  '虫害',
  '水稻',
  '小麦',
  '玉米',
  '番茄',
  '果树',
]

const regionOptions = [
  '华北地区',
  '华东地区',
  '华南地区',
  '华中地区',
  '西南地区',
  '西北地区',
  '东北地区',
]

const concurrentMarks = {
  1: '1',
  5: '5',
  10: '10',
}

const profileForm = reactive({
  specializations: ['真菌病害', '水稻', '小麦'],
  regions: ['华东地区', '华中地区'],
  max_concurrent: 5,
  available: true,
})

const metrics = ref({
  avg_response_time: '23分钟',
  total_consultations: 128,
  satisfaction_score: 4.7,
})

function removeSpecialization(tag) {
  profileForm.specializations = profileForm.specializations.filter(t => t !== tag)
}

function saveProfile() {
  ElMessage.success('资料保存成功')
}

function resetProfile() {
  profileForm.specializations = ['真菌病害', '水稻', '小麦']
  profileForm.regions = ['华东地区', '华中地区']
  profileForm.max_concurrent = 5
  profileForm.available = true
  ElMessage.info('已重置为默认设置')
}
</script>
