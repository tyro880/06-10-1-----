<template>
  <div class="dashboard-app">
    <header class="top-bar">
      <h1>农作物病虫害智能监控平台</h1>
      <div class="time">{{ currentTime }}</div>
    </header>
    <nav class="nav-bar">
      <router-link to="/overview">总览</router-link>
      <router-link to="/map">区域地图</router-link>
      <router-link to="/alerts">预警中心</router-link>
      <router-link to="/statistics">数据统计</router-link>
      <router-link to="/spread-simulation">扩散模拟</router-link>
      <router-link to="/model-monitoring">模型监控</router-link>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const currentTime = ref(new Date().toLocaleString('zh-CN'))
let timer
onMounted(() => { timer = setInterval(() => { currentTime.value = new Date().toLocaleString('zh-CN') }, 1000) })
onUnmounted(() => clearInterval(timer))
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #0f1923; color: #fff; font-family: 'Microsoft YaHei', sans-serif; }
.dashboard-app { height: 100vh; display: flex; flex-direction: column; }
.top-bar { display: flex; justify-content: space-between; align-items: center; padding: 12px 30px; background: linear-gradient(90deg, #0a1628, #1a3a5c); border-bottom: 1px solid #1e4a7a; }
.top-bar h1 { font-size: 22px; background: linear-gradient(90deg, #00d4ff, #00ff88); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.time { color: #5ab8e8; font-size: 14px; }
.nav-bar { display: flex; gap: 0; background: #0a1628; border-bottom: 1px solid #1e4a7a; }
.nav-bar a { padding: 12px 24px; color: #7eb8d8; text-decoration: none; font-size: 14px; border-bottom: 2px solid transparent; }
.nav-bar a.router-link-active { color: #00d4ff; border-bottom-color: #00d4ff; }
.main-content { flex: 1; padding: 20px; overflow-y: auto; }
</style>
