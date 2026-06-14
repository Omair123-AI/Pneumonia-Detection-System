import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const predictXRay = (formData, onProgress) =>
  api.post('/predict', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: e => onProgress && onProgress(Math.round((e.loaded * 100) / e.total)),
  })

export const getHistory    = (page = 1, search = '') =>
  api.get('/history', { params: { page, per_page: 10, search } })

export const getScan       = id => api.get(`/history/${id}`)
export const deleteScan    = id => api.delete(`/history/${id}`)
export const getDashboard  = ()  => api.get('/dashboard')
export const downloadReport = id => `/api/report/${id}`
export const getImageUrl    = filename => `/api/image/${filename}`

export default api
