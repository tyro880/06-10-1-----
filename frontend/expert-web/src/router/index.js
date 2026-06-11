import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
  { path: '/consultations', name: 'Consultations', component: () => import('../views/Consultations.vue') },
  { path: '/diagnoses', name: 'Diagnoses', component: () => import('../views/Diagnoses.vue') },
  { path: '/diseases', name: 'Diseases', component: () => import('../views/Diseases.vue') },
  { path: '/reports', name: 'Reports', component: () => import('../views/Reports.vue') },
  { path: '/predictions', name: 'Predictions', component: () => import('../views/Predictions.vue') },
  { path: '/profile', name: 'ExpertProfile', component: () => import('../views/ExpertProfile.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
