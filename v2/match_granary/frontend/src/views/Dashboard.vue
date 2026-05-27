<script setup>
/**
 * [讲解词]：
 * “大家好，我负责前端系统的开发。为了实现数据驱动的实时监控，
 * 我采用了 Vue 3 的组合式 API。
 * 现在我正在编写 Dashboard 组件的核心逻辑，通过 Axios 异步获取全库仓位状态。”
 */
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { Thermometer, Droplets, Wind, AlertCircle, CheckCircle, Clock } from 'lucide-vue-next'

const router = useRouter()
const warehouses = ref([])
const loading = ref(true)
const liveByBinId = ref({})
const currentTime = ref(new Date())
let pollTimer = null
let clockTimer = null

const fetchDashboardData = async () => {
  try {
    const response = await axios.get('/api/v1/warehouse/list')
    warehouses.value = response.data

    for (const warehouse of warehouses.value) {
      const binsResponse = await axios.get(`/api/v1/warehouse/${warehouse.id}/bins`)
      warehouse.bins = binsResponse.data
    }
    
    await loadLiveMetrics()
  } catch (error) {
    console.error('数据加载失败:', error)
  } finally {
    loading.value = false
  }
}

const loadLiveMetrics = async () => {
  const { data } = await axios.get('/api/v1/bins/live-metrics')
  const m = {}
  data.forEach(row => { m[row.bin_id] = row })
  liveByBinId.value = m
}

const getStatusStyle = (status) => {
  return status === 'normal' 
    ? 'bg-accent text-accent' 
    : 'bg-danger text-danger animate-pulse'
}

const viewBinDetail = (id) => {
  router.push({ name: 'BinDetail', params: { id } })
}

const fmt = (v, digits = 1) =>
  v === null || v === undefined ? '—' : Number(v).toFixed(digits)

const formattedTime = computed(() => {
  const now = currentTime.value
  return now.toLocaleDateString() + ' ' + now.toLocaleTimeString()
})

onMounted(async () => {
  await fetchDashboardData()
  pollTimer = setInterval(loadLiveMetrics, 5000)
  clockTimer = setInterval(() => {
    currentTime.value = new Date()
  }, 1000)
})

onUnmounted(() => {
  if (pollTimer) clearInterval(pollTimer)
  if (clockTimer) clearInterval(clockTimer)
})
</script>

<template>
  <div class="space-y-8 p-6">
    <header class="flex justify-between items-center">
      <div>
        <h2 class="text-3xl font-bold text-white">全库概览</h2>
        <p class="text-slate-400 mt-1">智能感知与安全管控中心</p>
      </div>
      <div class="flex items-center gap-4 text-sm bg-slate-900 p-2 rounded-lg border border-slate-800">
        <Clock class="w-4 h-4 text-primary" />
        <span class="text-slate-300">{{ formattedTime }}</span>
        <span class="px-3 py-1 bg-accent/10 text-accent rounded font-medium">系统运行中</span>
      </div>
    </header>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
    </div>

    <div v-else class="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-8">
      <template v-for="warehouse in warehouses" :key="warehouse.id">
        <div v-for="bin in warehouse.bins" :key="bin.id" 
             @click="viewBinDetail(bin.id)"
             class="bg-slate-900 border border-slate-800 rounded-2xl p-6 hover:border-primary/50 transition-all cursor-pointer group relative overflow-hidden">
          
          <div class="flex justify-between items-start mb-6">
            <div>
              <h4 class="text-xl font-bold text-white group-hover:text-primary transition-colors">{{ bin.name }}</h4>
              <p class="text-xs text-slate-500 mt-1 uppercase tracking-widest">{{ bin.type }}</p>
            </div>
            <div :class="['p-2.5 rounded-xl bg-opacity-10', getStatusStyle(bin.status)]">
              <CheckCircle v-if="bin.status === 'normal'" class="w-6 h-6" />
              <AlertCircle v-else class="w-6 h-6" />
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4 mb-6">
            <div class="bg-slate-950 p-4 rounded-xl border border-slate-800/50">
              <div class="flex items-center gap-2 text-slate-500 text-xs mb-2">
                <Thermometer class="w-4 h-4" /> 温度
              </div>
              <div class="text-2xl font-mono text-white flex items-baseline h-8 overflow-hidden">
                <transition name="flip" mode="out-in">
                  <span :key="fmt(liveByBinId[bin.id]?.temperature)">{{ fmt(liveByBinId[bin.id]?.temperature) }}</span>
                </transition>
                <span class="text-sm text-slate-500 ml-1">°C</span>
              </div>
            </div>
            <div class="bg-slate-950 p-4 rounded-xl border border-slate-800/50">
              <div class="flex items-center gap-2 text-slate-500 text-xs mb-2">
                <Droplets class="w-4 h-4" /> 湿度
              </div>
              <div class="text-2xl font-mono text-white flex items-baseline h-8 overflow-hidden">
                <transition name="flip" mode="out-in">
                  <span :key="fmt(liveByBinId[bin.id]?.humidity)">{{ fmt(liveByBinId[bin.id]?.humidity) }}</span>
                </transition>
                <span class="text-sm text-slate-500 ml-1">%</span>
              </div>
            </div>
          </div>

          <div class="flex items-center justify-between pt-4 border-t border-slate-800/50 text-sm">
            <div class="flex items-center gap-2 text-slate-400">
              <Wind class="w-4 h-4" />
              风机: <span :class="bin.devices?.[0]?.status === 'on' ? 'text-accent' : 'text-slate-500'">{{ bin.devices?.[0]?.status === 'on' ? '开启' : '关闭' }}</span>
            </div>
            <div class="text-primary group-hover:translate-x-1 transition-transform text-xs font-bold uppercase tracking-wider">
              查看详情 →
            </div>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>

<style scoped>
.flip-enter-active, .flip-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.flip-enter-from {
  transform: translateY(-100%);
  opacity: 0;
}
.flip-leave-to {
  transform: translateY(100%);
  opacity: 0;
}
</style>