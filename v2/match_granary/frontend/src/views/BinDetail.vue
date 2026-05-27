<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import {
  ArrowLeft, Thermometer, Droplets, Wind, ShieldCheck,
  Cpu, AlertCircle, Package, Radio,
  Zap, Settings, Info, Activity, Gauge, CloudLightning
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const binId = route.params.id
const bin = ref(null)
const loading = ref(true)
const analyzing = ref(false)
const live = ref(null)
const mqttTelemetry = ref(null)
const mqttError = ref(null)
let pollTimer = null
let mqttTimer = null

const fetchBinDetail = async () => {
  try {
    const response = await axios.get(`/api/v1/bin/${binId}`)
    bin.value = response.data
  } catch (error) {
    console.error('Failed to fetch bin detail:', error)
  } finally {
    loading.value = false
  }
}

const fetchLive = async () => {
  try {
    const { data } = await axios.get(`/api/v1/bin/${binId}/live`)
    live.value = data
  } catch (e) {
    console.error('live metrics failed', e)
  }
}

const fetchMqttTelemetry = async () => {
  try {
    const { data } = await axios.get(`/api/v1/mqtt/bin/${binId}/telemetry/latest`)
    if (data.error) {
      mqttError.value = data.error
      mqttTelemetry.value = null
      return
    }
    if (data.rows && data.rows.length > 0) {
      mqttTelemetry.value = data
      mqttError.value = null
    } else {
      mqttTelemetry.value = data
      mqttError.value = null
    }
  } catch (e) {
    console.error('mqtt telemetry failed', e)
    mqttError.value = 'MQTT 遥测接口请求失败，请检查后端服务'
  }
}

const fmt = (v, digits = 1) =>
  v === null || v === undefined ? '—' : Number(v).toFixed(digits)

const categoryGroups = computed(() => {
  if (!mqttTelemetry.value?.rows) return {}
  const groups = {}
  for (const r of mqttTelemetry.value.rows) {
    if (!groups[r.category]) groups[r.category] = []
    groups[r.category].push(r)
  }
  return groups
})

const categoryMeta = {
  '温湿度传感': { icon: Thermometer, color: 'text-cyan-400', bg: 'bg-cyan-500/10', border: 'border-cyan-500/20' },
  '水分检测':   { icon: Droplets,    color: 'text-blue-400',  bg: 'bg-blue-500/10',  border: 'border-blue-500/20' },
  '气体传感':   { icon: Wind,        color: 'text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/20' },
  '颗粒物':     { icon: Gauge,       color: 'text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/20' },
  '测温电缆':   { icon: Zap,         color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/20' },
}

const elapsed = computed(() => {
  if (!mqttTelemetry.value?.received_at) return ''
  const diff = Date.now() - new Date(mqttTelemetry.value.received_at).getTime()
  return diff < 60000 ? `${Math.floor(diff / 1000)}s 前` : `${Math.floor(diff / 60000)}min 前`
})

const triggerAIAnalysis = async () => {
  analyzing.value = true
  try {
    await axios.post('/api/v1/edge/report', {
      bin_id: parseInt(binId),
      readings: [
        { sensor_id: bin.value.sensors[0]?.id || 1, temperature: 27.5, humidity: 68.0 }
      ]
    })
    await fetchBinDetail()
    await fetchLive()
    alert('AI 分析触发成功，请前往"AI 智能体"页面查看决策流')
  } catch (error) {
    console.error('AI Analysis trigger failed:', error)
  } finally {
    analyzing.value = false
  }
}

onMounted(async () => {
  await fetchBinDetail()
  await fetchLive()
  await fetchMqttTelemetry()
  pollTimer = setInterval(fetchLive, 4000)
  mqttTimer = setInterval(fetchMqttTelemetry, 4000)
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
  if (mqttTimer) clearInterval(mqttTimer)
})
</script>

<template>
  <div class="space-y-8 max-w-7xl mx-auto">
    <button @click="router.back()" class="flex items-center gap-2 text-slate-400 hover:text-white transition-colors">
      <ArrowLeft class="w-4 h-4" />
      返回全库概览
    </button>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
    </div>

    <div v-else-if="bin" class="grid grid-cols-1 lg:grid-cols-3 gap-8">
      <!-- 左侧：仓位信息 -->
      <div class="space-y-8">
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8">
          <div class="flex justify-between items-start mb-8">
            <div>
              <h2 class="text-3xl font-bold text-white">{{ bin.name }}</h2>
              <p class="text-slate-500 mt-1 uppercase tracking-widest text-xs">{{ bin.type }}</p>
            </div>
            <div :class="['px-3 py-1 rounded-full text-xs font-bold border', bin.status === 'normal' ? 'bg-accent/10 text-accent border-accent/20' : 'bg-danger/10 text-danger border-danger/20']">
              {{ bin.status === 'normal' ? '运行正常' : '预警中' }}
            </div>
          </div>

          <div class="space-y-6">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 bg-slate-950 rounded-xl flex items-center justify-center border border-slate-800">
                <Package class="w-6 h-6 text-primary" />
              </div>
              <div>
                <p class="text-xs text-slate-500">当前存储</p>
                <p class="text-lg font-bold text-slate-200">{{ bin.grain_info?.grain_type || '空仓' }}</p>
              </div>
            </div>
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 bg-slate-950 rounded-xl flex items-center justify-center border border-slate-800">
                <ShieldCheck class="w-6 h-6 text-accent" />
              </div>
              <div>
                <p class="text-xs text-slate-500">批次编号</p>
                <p class="text-sm font-mono text-slate-400">{{ bin.grain_info?.batch_id || 'N/A' }}</p>
              </div>
            </div>
          </div>

          <div class="mt-8 pt-8 border-t border-slate-800">
            <button
              @click="triggerAIAnalysis"
              :disabled="analyzing"
              class="w-full py-4 bg-primary text-white rounded-xl font-bold hover:bg-primary/90 transition-all flex items-center justify-center gap-3 disabled:opacity-50 disabled:cursor-not-allowed shadow-xl shadow-primary/20"
            >
              <Cpu class="w-5 h-5" :class="{'animate-pulse': analyzing}" />
              {{ analyzing ? 'AI 推理中...' : '手动触发 AI 智能体分析' }}
            </button>
          </div>
        </div>

        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-6">
          <h3 class="text-sm font-bold text-slate-400 mb-6 flex items-center gap-2">
            <Settings class="w-4 h-4" />
            仓储设备状态
          </h3>
          <div class="space-y-4">
            <div v-for="device in bin.devices" :key="device.id" class="flex justify-between items-center p-4 bg-slate-950 rounded-xl border border-slate-800">
              <div class="flex items-center gap-3">
                <Wind class="w-5 h-5 text-primary" />
                <span class="text-sm font-medium">{{ device.model }} ({{ device.type }})</span>
              </div>
              <span :class="['px-2 py-1 rounded text-xs font-bold', device.status === 'on' ? 'bg-accent/20 text-accent' : 'bg-slate-800 text-slate-500']">
                {{ device.status === 'on' ? '运行中' : '空闲' }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：实时数据 -->
      <div class="lg:col-span-2 space-y-8">
        <p v-if="live?.updated_at" class="text-xs text-slate-500">
          数据更新时间：{{ new Date(live.updated_at).toLocaleString() }}（约每 4 秒刷新）
        </p>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8 relative overflow-hidden">
            <div class="absolute top-0 right-0 p-8 opacity-5">
              <Thermometer class="w-24 h-24" />
            </div>
            <p class="text-slate-500 font-bold uppercase tracking-widest text-xs mb-4">环境 · 温度</p>
            <div class="flex items-baseline gap-2">
              <span class="text-6xl font-mono font-bold text-white">{{ fmt(live?.temperature) }}</span>
              <span class="text-2xl text-slate-500">°C</span>
            </div>
            <div class="mt-6 flex items-center gap-2 text-accent text-sm">
              <Zap class="w-4 h-4" />
              MQTT / 时序库最新值
            </div>
          </div>

          <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8 relative overflow-hidden">
            <div class="absolute top-0 right-0 p-8 opacity-5">
              <Droplets class="w-24 h-24" />
            </div>
            <p class="text-slate-500 font-bold uppercase tracking-widest text-xs mb-4">环境 · 湿度</p>
            <div class="flex items-baseline gap-2">
              <span class="text-6xl font-mono font-bold text-white">{{ fmt(live?.humidity) }}</span>
              <span class="text-2xl text-slate-500">%</span>
            </div>
            <div class="mt-6 flex items-center gap-2 text-warning text-sm">
              <Info class="w-4 h-4" />
              CO₂：{{ fmt(live?.co2_ppm, 0) }} ppm · PH₃：{{ fmt(live?.ph3_ppm, 2) }} ppm
            </div>
          </div>
        </div>

        <!-- 感知网格 · MQTT 实时载荷 -->
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-8">
          <div class="flex items-center justify-between mb-6">
            <h3 class="text-xl font-bold text-white flex items-center gap-3">
              <Radio class="w-6 h-6 text-primary" />
              感知网格 · MQTT 实时载荷
            </h3>
            <div v-if="mqttTelemetry?.received_at" class="flex items-center gap-2 text-xs text-slate-400">
              <div class="w-2 h-2 rounded-full bg-accent animate-pulse"></div>
              <CloudLightning class="w-3.5 h-3.5 text-accent" />
              {{ elapsed }} · {{ mqttTelemetry.network_type || 'MQTT' }}
            </div>
          </div>

          <div v-if="mqttError" class="text-center py-12">
            <AlertCircle class="w-12 h-12 mx-auto mb-4 text-amber-400 opacity-80" />
            <p class="text-sm text-amber-400 font-medium mb-2">MQTT 映射未就绪</p>
            <p class="text-xs text-slate-500 max-w-md mx-auto">{{ mqttError }}</p>
            <p class="text-xs mt-3 text-slate-600">
              请在 <code class="bg-slate-800 px-1.5 py-0.5 rounded text-slate-400">.env</code> 中配置
              <code class="bg-slate-800 px-1.5 py-0.5 rounded text-primary">MQTT_DRIVER_BIN_MAP</code>
              <br/>格式示例：<code class="bg-slate-800 px-1.5 py-0.5 rounded text-slate-400">{"m2Yc2W_user01": 1}</code>
            </p>
          </div>

          <div v-else-if="!mqttTelemetry?.rows?.length" class="text-center py-12 text-slate-500">
            <Radio class="w-12 h-12 mx-auto mb-4 opacity-30" />
            <p class="text-sm">等待 MQTT 设备上报数据…</p>
            <p class="text-xs mt-2 text-slate-600">driver_id → bin_id 映射：{{ mqttTelemetry?.driver_id || '—' }} → {{ binId }}</p>
          </div>

          <div v-else class="space-y-6">
            <div v-for="(items, category) in categoryGroups" :key="category"
                 :class="['rounded-xl border p-5', (categoryMeta[category]?.bg || 'bg-slate-950'), (categoryMeta[category]?.border || 'border-slate-700')]">
              <div class="flex items-center gap-2 mb-4">
                <component :is="categoryMeta[category]?.icon || Activity"
                  :class="['w-5 h-5', categoryMeta[category]?.color || 'text-slate-400']" />
                <span class="font-bold text-sm text-white">{{ category }}</span>
                <span class="text-xs text-slate-500">× {{ items.length }} 个点位</span>
              </div>

              <div :class="['grid gap-4', items.length > 1 ? 'grid-cols-2' : 'grid-cols-1']">
                <div v-for="(row, ri) in items" :key="ri"
                     class="bg-slate-900/60 rounded-lg p-4 border border-slate-800/60">

                  <!-- 温湿度传感 -->
                  <template v-if="category === '温湿度传感'">
                    <p class="text-xs text-slate-500 mb-3">{{ row.label }}</p>
                    <div class="flex items-center gap-6">
                      <div class="flex items-center gap-2">
                        <Thermometer class="w-4 h-4 text-cyan-400" />
                        <span class="text-2xl font-mono font-bold text-white">{{ fmt(row.temp) }}</span>
                        <span class="text-xs text-slate-500">°C</span>
                      </div>
                      <div class="w-px h-8 bg-slate-700"></div>
                      <div class="flex items-center gap-2">
                        <Droplets class="w-4 h-4 text-blue-400" />
                        <span class="text-2xl font-mono font-bold text-white">{{ fmt(row.humidity) }}</span>
                        <span class="text-xs text-slate-500">%</span>
                      </div>
                    </div>
                    <div class="mt-3 flex gap-4">
                      <div class="flex-1">
                        <div class="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div class="h-full bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full"
                               :style="{ width: Math.min(100, (row.temp || 0) / 60 * 100) + '%' }"></div>
                        </div>
                      </div>
                      <div class="flex-1">
                        <div class="h-1.5 bg-slate-800 rounded-full overflow-hidden">
                          <div class="h-full bg-gradient-to-r from-blue-500 to-indigo-500 rounded-full"
                               :style="{ width: Math.min(100, (row.humidity || 0)) + '%' }"></div>
                        </div>
                      </div>
                    </div>
                  </template>

                  <!-- 水分检测 -->
                  <template v-else-if="category === '水分检测'">
                    <p class="text-xs text-slate-500 mb-3">{{ row.label }}</p>
                    <div class="flex items-center gap-6">
                      <div class="flex items-center gap-2">
                        <Droplets class="w-4 h-4 text-blue-400" />
                        <span class="text-2xl font-mono font-bold text-white">{{ fmt(row.moisture) }}</span>
                        <span class="text-xs text-slate-500">%</span>
                      </div>
                      <div class="w-px h-8 bg-slate-700"></div>
                      <div class="flex items-center gap-2">
                        <Thermometer class="w-4 h-4 text-slate-500" />
                        <span class="text-lg font-mono text-slate-400">{{ fmt(row.temp) }}°C</span>
                      </div>
                    </div>
                  </template>

                  <!-- 气体传感 -->
                  <template v-else-if="category === '气体传感'">
                    <p class="text-xs text-slate-500 mb-2">{{ row.label }}</p>
                    <div class="flex items-baseline gap-2">
                      <span class="text-2xl font-mono font-bold text-white">
                        {{ row.co2_ppm !== undefined ? fmt(row.co2_ppm, 0) + ' ppm' : '' }}
                        {{ row.ph3_ppm !== undefined ? fmt(row.ph3_ppm, 2) + ' ppm' : '' }}
                        {{ row.o2_pct !== undefined ? fmt(row.o2_pct, 1) + ' %' : '' }}
                      </span>
                    </div>
                    <div class="mt-2 flex items-center gap-1.5 text-xs" :class="row.co2_ppm > 600 ? 'text-amber-400' : 'text-emerald-400'">
                      <div :class="['w-1.5 h-1.5 rounded-full', row.co2_ppm > 600 ? 'bg-amber-400' : 'bg-emerald-400']"></div>
                      {{ row.co2_ppm > 600 ? '偏高' : '正常' }}
                    </div>
                  </template>

                  <!-- 颗粒物 -->
                  <template v-else-if="category === '颗粒物'">
                    <p class="text-xs text-slate-500 mb-3">{{ row.label }}</p>
                    <div class="grid grid-cols-3 gap-3 text-center">
                      <div>
                        <p class="text-lg font-mono font-bold text-white">{{ row.pm1_0 }}</p>
                        <p class="text-[10px] text-slate-500 uppercase">PM1.0</p>
                      </div>
                      <div>
                        <p class="text-lg font-mono font-bold text-white">{{ row.pm2_5 }}</p>
                        <p class="text-[10px] text-slate-500 uppercase">PM2.5</p>
                      </div>
                      <div>
                        <p class="text-lg font-mono font-bold text-white">{{ row.pm10 }}</p>
                        <p class="text-[10px] text-slate-500 uppercase">PM10</p>
                      </div>
                    </div>
                  </template>

                  <!-- 测温电缆 -->
                  <template v-else-if="category === '测温电缆'">
                    <p class="text-xs text-slate-500 mb-3">{{ row.label }} · 三点测温</p>
                    <div class="flex items-center gap-3">
                      <div class="flex-1 text-center">
                        <p class="text-lg font-mono font-bold text-orange-400">{{ fmt(row.t1) }}°C</p>
                        <p class="text-[10px] text-slate-500">T1 表层</p>
                      </div>
                      <div class="w-px h-10 bg-slate-700"></div>
                      <div class="flex-1 text-center">
                        <p class="text-lg font-mono font-bold text-orange-400">{{ fmt(row.t2) }}°C</p>
                        <p class="text-[10px] text-slate-500">T2 中层</p>
                      </div>
                      <div class="w-px h-10 bg-slate-700"></div>
                      <div class="flex-1 text-center">
                        <p class="text-lg font-mono font-bold text-orange-400">{{ fmt(row.t3) }}°C</p>
                        <p class="text-[10px] text-slate-500">T3 深层</p>
                      </div>
                    </div>
                  </template>

                </div>
              </div>
            </div>

            <p class="text-[10px] text-slate-600 text-right">
              MQTT 驱动 · {{ mqttTelemetry?.driver_id }} · 全量载荷 {{ mqttTelemetry?.total_records }} 条记录
            </p>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>
