import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for adding auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Sample API functions
export const samplesApi = {
  list: (params?: { page?: number; search?: string; status?: string }) =>
    api.get('/samples', { params }),
  
  get: (id: string) => api.get(`/samples/${id}`),
  
  create: (data: any) => api.post('/samples', data),
  
  update: (id: string, data: any) => api.put(`/samples/${id}`, data),
  
  delete: (id: string) => api.delete(`/samples/${id}`),
  
  getQR: (id: string) => `${API_URL}/api/samples/${id}/qr`,
  
  getChain: (id: string) => api.get(`/samples/${id}/chain`),
  
  addEvent: (id: string, data: any) => api.post(`/samples/${id}/events`, data),
  
  getAudit: (id: string) => api.get(`/samples/${id}/audit`),
  
  getReport: (id: string) => `${API_URL}/api/samples/${id}/report`,
}

export const reportsApi = {
  getStatistics: () => api.get('/reports/statistics'),
  getExpiring: (days?: number) => api.get('/reports/expiring', { params: { days } }),
}
