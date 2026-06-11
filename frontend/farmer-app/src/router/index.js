import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/diagnosis', name: 'Diagnosis', component: () => import('../views/Diagnosis.vue') },
  { path: '/history', name: 'History', component: () => import('../views/History.vue') },
  { path: '/consultation', name: 'Consultation', component: () => import('../views/Consultation.vue') },
  { path: '/profile', name: 'Profile', component: () => import('../views/Profile.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
