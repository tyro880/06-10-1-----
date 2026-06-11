<template>
  <div class="profile">
    <header class="page-header">
      <button @click="$router.back()" class="back-btn">&lt; 返回</button>
      <h2>个人中心</h2>
    </header>
    <div class="content">
      <div class="user-info">
        <div class="avatar">👤</div>
        <h3>{{ user.username || '未登录' }}</h3>
        <p>{{ user.region || '未设置地区' }}</p>
      </div>
      <div class="menu-list">
        <div class="menu-item">我的设备</div>
        <div class="menu-item">传感器数据</div>
        <div class="menu-item">风险预警</div>
        <div class="menu-item">系统设置</div>
        <div class="menu-item" @click="logout">退出登录</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const user = ref({ username: '张三', region: '山东省济南市' })

function logout() {
  localStorage.removeItem('token')
  window.location.href = '/'
}
</script>

<style scoped>
.profile { min-height: 100vh; background: #f5f5f5; }
.page-header { display: flex; align-items: center; padding: 16px; background: #fff; gap: 12px; }
.back-btn { border: none; background: none; font-size: 16px; cursor: pointer; }
.user-info { text-align: center; padding: 30px; background: linear-gradient(135deg, #43e97b, #38f9d7); color: #fff; }
.avatar { font-size: 48px; margin-bottom: 8px; }
.user-info h3 { margin-bottom: 4px; }
.menu-list { margin: 16px; background: #fff; border-radius: 12px; overflow: hidden; }
.menu-item { padding: 16px; border-bottom: 1px solid #f0f0f0; cursor: pointer; }
.menu-item:last-child { border: none; color: #e74c3c; }
</style>
