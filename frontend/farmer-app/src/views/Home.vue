<template>
  <div class="home">
    <header class="header">
      <h1>智慧农业诊断平台</h1>
      <p>AI赋能农作物病虫害防治</p>
    </header>
    <div class="features">
      <div class="feature-card" @click="$router.push('/diagnosis')">
        <div class="icon">📷</div>
        <h3>拍照诊断</h3>
        <p>上传叶片照片，AI智能识别病虫害</p>
      </div>
      <div class="feature-card" @click="$router.push('/history')">
        <div class="icon">📋</div>
        <h3>诊断记录</h3>
        <p>查看历史诊断结果和报告</p>
      </div>
      <div class="feature-card" @click="$router.push('/consultation')">
        <div class="icon">👨‍🌾</div>
        <h3>专家会诊</h3>
        <p>在线咨询农技专家</p>
      </div>
      <div class="feature-card" @click="$router.push('/profile')">
        <div class="icon">👤</div>
        <h3>个人中心</h3>
        <p>管理个人信息和设备</p>
      </div>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped>
.home { min-height: 100vh; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); padding: 20px; }
.header { text-align: center; padding: 40px 0; color: #fff; }
.header h1 { font-size: 24px; margin-bottom: 8px; }
.header p { font-size: 14px; opacity: 0.9; }
.features { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; max-width: 400px; margin: 0 auto; }
.feature-card { background: #fff; border-radius: 12px; padding: 20px; text-align: center; cursor: pointer; transition: transform 0.2s; }
.feature-card:active { transform: scale(0.95); }
.icon { font-size: 36px; margin-bottom: 8px; }
.feature-card h3 { font-size: 16px; color: #333; margin-bottom: 4px; }
.feature-card p { font-size: 12px; color: #666; }
</style>
