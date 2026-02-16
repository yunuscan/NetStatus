import { useEffect, useState } from 'react'
import CampusMap from '../components/CampusMap'
import { Building, Device, Alert } from '../types'
import { buildingsApi, devicesApi, alertsApi } from '../services/api'
import { useWebSocket } from '../hooks/useWebSocket'
import {
  ServerIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  XCircleIcon
} from '@heroicons/react/24/outline'

const Dashboard = () => {
  const [stats, setStats] = useState({
    total_buildings: 0,
    total_devices: 0,
    online_devices: 0,
    offline_devices: 0,
    critical_alerts: 0,
    warning_alerts: 0
  })
  const [recentAlerts, setRecentAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)

  // WebSocket connection
  const { isConnected } = useWebSocket((message) => {
    console.log('WebSocket message received:', message)
    if (message.type === 'device_update' || message.type === 'alert') {
      loadData()
    }
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [buildingsRes, devicesRes, alertsRes] = await Promise.all([
        buildingsApi.getAll(),
        devicesApi.getAll(),
        alertsApi.getAll({ is_resolved: false })
      ])

      const buildings = buildingsRes.data
      const devices = devicesRes.data
      const alerts = alertsRes.data

      setStats({
        total_buildings: buildings.length,
        total_devices: devices.length,
        online_devices: devices.filter(d => d.status === 'online').length,
        offline_devices: devices.filter(d => d.status === 'offline').length,
        critical_alerts: alerts.filter(a => a.severity === 'critical').length,
        warning_alerts: alerts.filter(a => a.severity === 'warning').length
      })

      setRecentAlerts(alerts.slice(0, 5))
      setLoading(false)
    } catch (error) {
      console.error('Error loading dashboard data:', error)
      setLoading(false)
    }
  }

  const statCards = [
    {
      name: 'Total Devices',
      value: stats.total_devices,
      icon: ServerIcon,
      color: 'bg-blue-500'
    },
    {
      name: 'Online',
      value: stats.online_devices,
      icon: CheckCircleIcon,
      color: 'bg-green-500'
    },
    {
      name: 'Offline',
      value: stats.offline_devices,
      icon: XCircleIcon,
      color: 'bg-red-500'
    },
    {
      name: 'Critical Alerts',
      value: stats.critical_alerts,
      icon: ExclamationTriangleIcon,
      color: 'bg-red-600'
    }
  ]

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="h-screen flex flex-col">
      {/* Stats Bar */}
      <div className="bg-white shadow">
        <div className="px-4 py-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {statCards.map((stat) => {
              const Icon = stat.icon
              return (
                <div
                  key={stat.name}
                  className="relative overflow-hidden rounded-lg bg-white px-4 py-5 shadow sm:px-6"
                >
                  <dt>
                    <div className={`absolute rounded-md ${stat.color} p-3`}>
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                    <p className="ml-16 truncate text-sm font-medium text-gray-500">
                      {stat.name}
                    </p>
                  </dt>
                  <dd className="ml-16 flex items-baseline">
                    <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
                  </dd>
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Map and Alerts */}
      <div className="flex-1 flex overflow-hidden">
        {/* Map */}
        <div className="flex-1">
          <CampusMap />
        </div>

        {/* Alerts Panel */}
        <div className="w-96 bg-white shadow-lg overflow-y-auto">
          <div className="p-4 border-b border-gray-200">
            <h2 className="text-lg font-semibold text-gray-900">Recent Alerts</h2>
            <p className="text-sm text-gray-500">
              {isConnected ? (
                <span className="text-green-600">● Real-time updates active</span>
              ) : (
                <span className="text-red-600">● Disconnected</span>
              )}
            </p>
          </div>

          <div className="divide-y divide-gray-200">
            {recentAlerts.length === 0 ? (
              <div className="p-4 text-center text-gray-500">
                No active alerts
              </div>
            ) : (
              recentAlerts.map((alert) => (
                <div
                  key={alert.id}
                  className={`p-4 hover:bg-gray-50 ${
                    alert.severity === 'critical' ? 'border-l-4 border-red-500' : ''
                  }`}
                >
                  <div className="flex items-start">
                    <div className="flex-shrink-0">
                      {alert.severity === 'critical' ? (
                        <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
                      ) : (
                        <ExclamationTriangleIcon className="h-6 w-6 text-yellow-600" />
                      )}
                    </div>
                    <div className="ml-3 flex-1">
                      <p className="text-sm font-medium text-gray-900">{alert.title}</p>
                      <p className="mt-1 text-sm text-gray-500">{alert.message}</p>
                      <p className="mt-1 text-xs text-gray-400">
                        {new Date(alert.created_at).toLocaleString('tr-TR')}
                      </p>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
