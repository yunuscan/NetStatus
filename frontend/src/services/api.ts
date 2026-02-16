import axios from 'axios'
import { API_BASE_URL } from '../config'
import { Building, Device, Alert, DeviceMetric } from '../types'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Buildings API
export const buildingsApi = {
  getAll: () => api.get<Building[]>('/api/buildings'),
  getById: (id: number) => api.get<Building>(`/api/buildings/${id}`),
  create: (data: Partial<Building>) => api.post<Building>('/api/buildings', data),
  update: (id: number, data: Partial<Building>) => api.put<Building>(`/api/buildings/${id}`, data),
  delete: (id: number) => api.delete(`/api/buildings/${id}`)
}

// Devices API
export const devicesApi = {
  getAll: (params?: { building_id?: number; device_type?: string; status?: string }) => 
    api.get<Device[]>('/api/devices', { params }),
  getById: (id: number) => api.get<Device>(`/api/devices/${id}`),
  getForMap: () => api.get('/api/devices/map'),
  create: (data: Partial<Device>) => api.post<Device>('/api/devices', data),
  update: (id: number, data: Partial<Device>) => api.put<Device>(`/api/devices/${id}`, data),
  delete: (id: number) => api.delete(`/api/devices/${id}`)
}

// Alerts API
export const alertsApi = {
  getAll: (params?: { device_id?: number; severity?: string; is_resolved?: boolean }) =>
    api.get<Alert[]>('/api/alerts', { params }),
  getById: (id: number) => api.get<Alert>(`/api/alerts/${id}`),
  resolve: (id: number, resolved_by: string) =>
    api.put<Alert>(`/api/alerts/${id}/resolve`, { resolved_by }),
  delete: (id: number) => api.delete(`/api/alerts/${id}`)
}

// Metrics API
export const metricsApi = {
  getForDevice: (device_id: number, hours: number = 24) =>
    api.get<DeviceMetric[]>(`/api/metrics/device/${device_id}`, { params: { hours } }),
  getLatest: (device_id: number) =>
    api.get<DeviceMetric>(`/api/metrics/device/${device_id}/latest`)
}

export default api
