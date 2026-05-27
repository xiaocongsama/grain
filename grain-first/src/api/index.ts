const BASE = '/api/v1'

async function request<T>(url: string): Promise<T> {
  const res = await fetch(`${BASE}${url}`)
  if (!res.ok) throw new Error(`API error: ${res.status} ${res.statusText}`)
  return res.json()
}

// ---- 仓位 & 实时数据 ----

export interface BinLiveMetrics {
  bin_id: number
  warehouse_id: number
  temperature: number | null
  humidity: number | null
  co2_ppm: number | null
  ph3_ppm: number | null
  updated_at: string | null
}

export function fetchBinsLiveMetrics() {
  return request<BinLiveMetrics[]>('/bins/live-metrics')
}

// ---- 粮库 & 仓位详情 ----

export interface WarehouseItem {
  id: number
  name: string
  location: string
  capacity: number
}

export function fetchWarehouses() {
  return request<WarehouseItem[]>('/warehouse/list')
}

export interface BinGrain {
  batch_id: string
  grain_type: string
  weight: number
  inbound_date: string
}

export interface SensorItem {
  id: number
  type: string
  position: string
  model: string
  status: string
}

export interface DeviceItem {
  id: number
  type: string
  model: string
  protocol: string
  status: string
}

export interface BinDetail {
  id: number
  warehouse_id: number
  name: string
  type: string
  capacity: number
  status: string
  grain_info: BinGrain | null
  sensors: SensorItem[]
  devices: DeviceItem[]
}

export function fetchBins(warehouseId: number) {
  return request<BinDetail[]>(`/warehouse/${warehouseId}/bins`)
}

// ---- 设备 ----

export interface AdminDevice {
  id: number
  bin_id: number
  type: string
  model: string
  protocol: string
  status: string
}

export function fetchDevices(binId?: number) {
  const qs = binId ? `?bin_id=${binId}` : ''
  return request<AdminDevice[]>(`/admin/device${qs}`)
}

// ---- 粮食批次 ----

export interface GrainBatchItem {
  id: string
  grain_type: string
  origin: string
  harvest_date: string
  variety: string
  weight: number
}

export function fetchGrainBatches() {
  return request<GrainBatchItem[]>('/admin/grain-batch')
}

// ---- 告警 ----

export interface AlertItem {
  id: number
  bin_id: number
  type: string
  level: string
  content: string
  source: string
  status: string
  created_at: string
  handled_at: string | null
}

export function fetchAlerts(status?: string) {
  const qs = status ? `?status=${status}` : ''
  return request<AlertItem[]>(`/alert/list${qs}`)
}

// ---- 仓位基本信息 ----

export interface BinBasic {
  id: number
  warehouse_id: number
  name: string
  type: string
  capacity: number
  status: string
}

export function fetchAllBins(warehouseId?: number) {
  const qs = warehouseId ? `?warehouse_id=${warehouseId}` : ''
  return request<BinBasic[]>(`/admin/bin${qs}`)
}
