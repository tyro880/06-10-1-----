import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
}

export const diagnosisApi = {
  upload: (formData) => api.post('/diagnosis/upload', formData, { headers: { 'Content-Type': 'multipart/form-data' } }),
  history: (page = 1) => api.get(`/diagnosis/history?page=${page}`),
  get: (id) => api.get(`/diagnosis/${id}`),
  feedback: (id, data) => api.post(`/diagnosis/${id}/feedback`, data),
  reportUnknown: (data) => api.post('/diagnosis/report-unknown', data),
}

export const consultationApi = {
  list: () => api.get('/consultations/'),
  create: (data) => api.post('/consultations/', data),
  rate: (id, data) => api.post(`/consultations/${id}/rate`, data),
}

export const sensorApi = {
  devices: () => api.get('/sensors/devices'),
  readings: (deviceId) => api.get(`/sensors/readings?device_id=${deviceId}`),
}

export default api
