/**
 * TypeScript Type Definitions
 */

export enum DeviceType {
  SWITCH = 'switch',
  ROUTER = 'router',
  ACCESS_POINT = 'access_point',
  FIREWALL = 'firewall',
  SERVER = 'server',
  OTHER = 'other'
}

export enum DeviceStatus {
  ONLINE = 'online',
  OFFLINE = 'offline',
  WARNING = 'warning',
  CRITICAL = 'critical',
  UNKNOWN = 'unknown'
}

export enum AlertSeverity {
  INFO = 'info',
  WARNING = 'warning',
  CRITICAL = 'critical'
}

export interface Building {
  id: number
  name: string
  code?: string
  latitude: number
  longitude: number
  description?: string
  floor_count: number
  created_at: string
  updated_at?: string
  device_count: number
  online_devices: number
  offline_devices: number
}

export interface Device {
  id: number
  name: string
  device_type: DeviceType
  ip_address: string
  mac_address?: string
  model?: string
  vendor?: string
  location?: string
  status: DeviceStatus
  building_id: number
  is_monitored: boolean
  snmp_enabled: boolean
  last_seen?: string
  uptime_seconds: number
  created_at: string
  updated_at?: string
}

export interface DeviceMetric {
  id: number
  device_id: number
  timestamp: string
  cpu_usage?: number
  memory_usage?: number
  traffic_in?: number
  traffic_out?: number
  bandwidth_in?: number
  bandwidth_out?: number
  ping_latency?: number
  packet_loss?: number
}

export interface Alert {
  id: number
  device_id: number
  severity: AlertSeverity
  title: string
  message: string
  is_resolved: boolean
  resolved_at?: string
  resolved_by?: string
  created_at: string
}

export interface DeviceMapInfo {
  id: number
  name: string
  device_type: string
  status: string
  ip_address: string
  building_id: number
  building_name: string
  latitude: number
  longitude: number
}

export interface DashboardStats {
  total_buildings: number
  total_devices: number
  online_devices: number
  offline_devices: number
  critical_alerts: number
  warning_alerts: number
}

export interface WebSocketMessage {
  type: 'device_update' | 'alert' | 'building_update'
  device_id?: number
  building_id?: number
  status?: string
  timestamp?: string
  data?: any
}
