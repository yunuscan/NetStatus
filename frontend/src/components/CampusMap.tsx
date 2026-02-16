import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet'
import L from 'leaflet'
import { Building, Device, DeviceStatus } from '../types'
import { devicesApi } from '../services/api'

// Fix Leaflet default marker icons
import 'leaflet/dist/leaflet.css'
delete (L.Icon.Default.prototype as any)._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
})

// Custom marker icons based on status
const createCustomIcon = (status: string) => {
  const colors: { [key: string]: string } = {
    online: '#22c55e',
    offline: '#ef4444',
    warning: '#f59e0b',
    critical: '#dc2626',
    unknown: '#6b7280'
  }

  const color = colors[status] || colors.unknown

  return L.divIcon({
    className: 'custom-marker',
    html: `
      <div style="
        background-color: ${color};
        width: 30px;
        height: 30px;
        border-radius: 50%;
        border: 3px solid white;
        box-shadow: 0 2px 4px rgba(0,0,0,0.3);
        display: flex;
        align-items: center;
        justify-content: center;
      ">
        <div style="
          width: 8px;
          height: 8px;
          background-color: white;
          border-radius: 50%;
        "></div>
      </div>
    `,
    iconSize: [30, 30],
    iconAnchor: [15, 15],
    popupAnchor: [0, -15]
  })
}

interface CampusMapProps {
  onBuildingClick?: (building: Building) => void
}

const CampusMap = ({ onBuildingClick }: CampusMapProps) => {
  const [buildings, setBuildings] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  // Default Akdeniz University coordinates
  const defaultCenter: [number, number] = [36.8969, 30.7133]
  const defaultZoom = 15

  useEffect(() => {
    loadDevices()
  }, [])

  const loadDevices = async () => {
    try {
      const response = await devicesApi.getForMap()
      
      // Group devices by building
      const buildingMap = new Map()
      response.data.forEach((device: any) => {
        const key = `${device.building_id}`
        if (!buildingMap.has(key)) {
          buildingMap.set(key, {
            id: device.building_id,
            name: device.building_name,
            latitude: device.latitude,
            longitude: device.longitude,
            devices: []
          })
        }
        buildingMap.get(key).devices.push(device)
      })

      setBuildings(Array.from(buildingMap.values()))
      setLoading(false)
    } catch (error) {
      console.error('Error loading devices:', error)
      setLoading(false)
    }
  }

  const getBuildingStatus = (devices: any[]): string => {
    const hasOffline = devices.some(d => d.status === 'offline')
    const hasCritical = devices.some(d => d.status === 'critical')
    const hasWarning = devices.some(d => d.status === 'warning')
    const allOnline = devices.every(d => d.status === 'online')

    if (hasCritical) return 'critical'
    if (hasOffline) return 'offline'
    if (hasWarning) return 'warning'
    if (allOnline) return 'online'
    return 'unknown'
  }

  if (loading) {
    return (
      <div className="h-full flex items-center justify-center bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading campus map...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full">
      <MapContainer
        center={defaultCenter}
        zoom={defaultZoom}
        className="h-full w-full"
        style={{ height: '100%', width: '100%' }}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {buildings.map((building) => {
          const status = getBuildingStatus(building.devices)
          const onlineCount = building.devices.filter((d: any) => d.status === 'online').length
          const totalCount = building.devices.length

          return (
            <Marker
              key={building.id}
              position={[building.latitude, building.longitude]}
              icon={createCustomIcon(status)}
            >
              <Popup>
                <div className="p-2 min-w-[250px]">
                  <h3 className="font-bold text-lg mb-2">{building.name}</h3>
                  <div className="space-y-1 text-sm">
                    <p>
                      <span className="font-semibold">Status:</span>{' '}
                      <span className={`status-${status} font-semibold uppercase`}>
                        {status}
                      </span>
                    </p>
                    <p>
                      <span className="font-semibold">Devices:</span> {onlineCount}/{totalCount} Online
                    </p>
                  </div>
                  
                  <div className="mt-3 border-t pt-2">
                    <p className="font-semibold mb-1 text-sm">Devices:</p>
                    <div className="space-y-1 max-h-40 overflow-y-auto">
                      {building.devices.map((device: any) => (
                        <div key={device.id} className="flex items-center justify-between text-xs">
                          <span>{device.name}</span>
                          <span className={`status-${device.status} font-semibold uppercase`}>
                            {device.status}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </Popup>
            </Marker>
          )
        })}
      </MapContainer>
    </div>
  )
}

export default CampusMap
