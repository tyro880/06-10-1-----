import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/overview' },
  { path: '/overview', name: 'Overview', component: () => import('../views/Overview.vue') },
  { path: '/map', name: 'Map', component: () => import('../views/Map.vue') },
  { path: '/alerts', name: 'Alerts', component: () => import('../views/Alerts.vue') },
  { path: '/statistics', name: 'Statistics', component: () => import('../views/Statistics.vue') },
  { path: '/spread-simulation', name: 'SpreadSimulation', component: () => import('../views/SpreadSimulation.vue') },
  { path: '/model-monitoring', name: 'ModelMonitoring', component: () => import('../views/ModelMonitoring.vue') },
  { path: '/disease-management', name: 'DiseaseManagement', component: () => import('../views/DiseaseManagement.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
