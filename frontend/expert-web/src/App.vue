<template>
  <el-container class="app-container">
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <h2>专家诊断平台</h2>
      </div>
      <el-menu :default-active="$route.path" router>
        <el-menu-item index="/dashboard">
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/consultations">
          <span>会诊管理</span>
        </el-menu-item>
        <el-menu-item index="/diagnoses">
          <span>诊断审核</span>
        </el-menu-item>
        <el-menu-item index="/diseases">
          <span>病害知识库</span>
        </el-menu-item>
        <el-menu-item index="/reports">
          <span>报告管理</span>
        </el-menu-item>
        <el-menu-item index="/predictions">
          <span>风险预测</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
</script>

<style>
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.app-container { height: 100vh; }
.sidebar { background: #304156; overflow-y: auto; }
.sidebar .logo { padding: 20px; text-align: center; }
.sidebar .logo h2 { color: #fff; font-size: 16px; margin: 0; }
.sidebar .el-menu { border: none; background: #304156; }
.sidebar .el-menu-item { color: #bfcbd9; }
.sidebar .el-menu-item.is-active { background: #263445; color: #409eff; }
</style>
