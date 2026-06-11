<template>
  <div>
    <h1>病害知识库</h1>
    <el-input v-model="keyword" placeholder="搜索病害名称、症状..." prefix-icon="Search" style="margin-bottom: 20px; width: 400px" />
    <el-table :data="diseases" stripe>
      <el-table-column prop="name" label="名称" width="150" />
      <el-table-column prop="category" label="类别" width="100" />
      <el-table-column prop="affected_crops" label="影响作物" width="150" />
      <el-table-column prop="severity_level" label="严重等级" width="100">
        <template #default="{ row }">
          <el-rate :model-value="row.severity_level" disabled :max="5" />
        </template>
      </el-table-column>
      <el-table-column prop="symptoms" label="症状" show-overflow-tooltip />
    </el-table>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const keyword = ref('')
const diseases = ref([
  { name: '稻瘟病', category: '真菌病害', affected_crops: '水稻', severity_level: 4, symptoms: '叶片出现梭形病斑，中央灰白色，边缘褐色' },
  { name: '小麦锈病', category: '真菌病害', affected_crops: '小麦', severity_level: 3, symptoms: '叶片表面出现铁锈色粉状物' },
  { name: '番茄早疫病', category: '真菌病害', affected_crops: '番茄', severity_level: 3, symptoms: '叶片出现同心轮纹状黑褐色病斑' },
])
</script>
