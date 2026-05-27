<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { AlertCircle, CheckCircle, Info, Clock, MapPin, Eye, FileText, X } from 'lucide-vue-next'

const alerts = ref([])
const loading = ref(true)
const showResolveModal = ref(false)
const showDetailModal = ref(false)
const selectedAlert = ref(null)
const activeFilter = ref('all')
const submitting = ref(false)
const resolutionForm = ref({
  cause: '',
  solution: ''
})

const fetchAlerts = async () => {
  try {
    const response = await axios.get('/api/v1/alert/list')
    alerts.value = response.data
  } catch (error) {
    console.error('Failed to fetch alerts:', error)
  } finally {
    loading.value = false
  }
}

const openResolveModal = (alert) => {
  selectedAlert.value = alert
  resolutionForm.value = { cause: '', solution: '' }
  showResolveModal.value = true
}

const submitResolution = async () => {
  if (!resolutionForm.value.cause || !resolutionForm.value.solution || submitting.value) return
  submitting.value = true
  try {
    await axios.post(`/api/v1/alert/${selectedAlert.value.id}/resolve`, resolutionForm.value)
    showResolveModal.value = false
    await fetchAlerts()
  } catch (error) {
    console.error('Failed to resolve alert:', error)
  } finally {
    submitting.value = false
  }
}

const viewResolution = async (alert) => {
  try {
    const { data } = await axios.get(`/api/v1/alert/${alert.id}/resolution`)
    selectedAlert.value = data
    showDetailModal.value = true
  } catch (error) {
    console.error('Failed to fetch resolution detail:', error)
  }
}

onMounted(fetchAlerts)

const filteredAlerts = () => {
  if (activeFilter.value === 'all') return alerts.value
  return alerts.value.filter((alert) => alert.status === activeFilter.value)
}

const getLevelConfig = (level) => {
  switch (level) {
    case 'critical': return { icon: AlertCircle, color: 'text-danger bg-danger/10 border-danger/20', label: '紧急' }
    case 'warning': return { icon: Info, color: 'text-warning bg-warning/10 border-warning/20', label: '警告' }
    case 'info': return { icon: CheckCircle, color: 'text-info bg-info/10 border-info/20', label: '提示' }
    default: return { icon: Info, color: 'text-slate-400 bg-slate-800 border-slate-700', label: '未知' }
  }
}
</script>

<template>
  <div class="space-y-8 max-w-5xl mx-auto p-6">
    <header class="flex justify-between items-end">
      <div>
        <h2 class="text-3xl font-bold text-white flex items-center gap-3">
          <AlertCircle class="w-8 h-8 text-danger" />
          实时告警中心
        </h2>
        <p class="text-slate-400 mt-1">处理仓储过程中发现的各类环境与设备异常</p>
      </div>
      <button 
        @click="fetchAlerts"
        class="px-4 py-2 bg-slate-900 border border-slate-800 text-slate-200 rounded-lg hover:bg-slate-800 transition-colors flex items-center gap-2"
      >
        刷新列表
      </button>
    </header>

    <div class="flex items-center gap-3">
      <button
        @click="activeFilter = 'all'"
        :class="activeFilter === 'all' ? 'bg-primary/15 border-primary/30 text-primary' : 'bg-slate-900 border-slate-800 text-slate-400'"
        class="px-4 py-2 rounded-xl border text-sm transition-colors"
      >
        全部
      </button>
      <button
        @click="activeFilter = 'active'"
        :class="activeFilter === 'active' ? 'bg-danger/15 border-danger/30 text-danger' : 'bg-slate-900 border-slate-800 text-slate-400'"
        class="px-4 py-2 rounded-xl border text-sm transition-colors"
      >
        未处理
      </button>
      <button
        @click="activeFilter = 'handled'"
        :class="activeFilter === 'handled' ? 'bg-accent/15 border-accent/30 text-accent' : 'bg-slate-900 border-slate-800 text-slate-400'"
        class="px-4 py-2 rounded-xl border text-sm transition-colors"
      >
        已处理
      </button>
    </div>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
    </div>

    <div v-else class="space-y-4">
      <div v-if="filteredAlerts().length === 0" class="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center text-slate-500">
        目前没有告警记录
      </div>

      <div 
        v-for="alert in filteredAlerts()" 
        :key="alert.id"
        :class="['bg-slate-900 border rounded-xl p-6 transition-all hover:translate-x-1', getLevelConfig(alert.level).color]"
      >
        <div class="flex gap-6 items-start">
          <div :class="['p-3 rounded-xl bg-white bg-opacity-10', getLevelConfig(alert.level).color]">
            <component :is="getLevelConfig(alert.level).icon" class="w-6 h-6" />
          </div>

          <div class="flex-1 min-w-0 space-y-2">
            <div class="flex justify-between items-center">
              <span class="text-xs font-bold uppercase tracking-wider px-2 py-0.5 rounded-md border" :class="getLevelConfig(alert.level).color">
                {{ getLevelConfig(alert.level).label }}
              </span>
              <span class="text-slate-500 text-sm flex items-center gap-1 shrink-0">
                <Clock class="w-3.5 h-3.5" />
                {{ new Date(alert.created_at).toLocaleString() }}
              </span>
            </div>

            <h3 class="text-sm font-bold text-white leading-relaxed">{{ alert.content }}</h3>
            
            <div class="flex items-center gap-6 text-sm text-slate-400">
              <span class="flex items-center gap-1.5">
                <MapPin class="w-4 h-4" />
                仓位: {{ alert.bin_id }}号仓
              </span>
              <span class="flex items-center gap-1.5">
                来源: {{ alert.source }}
              </span>
            </div>
          </div>

          <div class="flex flex-col gap-2">
            <button 
              v-if="alert.status === 'active'"
              @click="openResolveModal(alert)"
              class="px-4 py-2 bg-accent text-white rounded-lg hover:bg-accent/90 transition-colors text-sm font-medium shadow-lg shadow-accent/20 flex items-center gap-2"
            >
              <CheckCircle class="w-4 h-4" />
              确认处理
            </button>
            <button 
              v-else
              @click="viewResolution(alert)"
              class="px-4 py-2 bg-slate-800 text-slate-300 rounded-lg hover:bg-slate-700 transition-colors text-sm font-medium flex items-center gap-2"
            >
              <Eye class="w-4 h-4" />
              查看处理详情
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 处理弹窗 -->
    <div v-if="showResolveModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-lg overflow-hidden shadow-2xl">
        <div class="p-6 border-b border-slate-800 flex justify-between items-center">
          <h3 class="text-xl font-bold text-white flex items-center gap-2">
            <FileText class="w-5 h-5 text-accent" />
            处理方案录入
          </h3>
          <button @click="showResolveModal = false" class="text-slate-500 hover:text-white">
            <X class="w-6 h-6" />
          </button>
        </div>
        <div class="p-6 space-y-4">
          <div>
            <label class="block text-sm font-medium text-slate-400 mb-2">发生原因</label>
            <textarea 
              v-model="resolutionForm.cause"
              rows="3"
              class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-white focus:border-accent outline-none"
              placeholder="请输入本次异常发生的真实原因..."
            ></textarea>
          </div>
          <div>
            <label class="block text-sm font-medium text-slate-400 mb-2">处置方案</label>
            <textarea 
              v-model="resolutionForm.solution"
              rows="4"
              class="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-white focus:border-accent outline-none"
              placeholder="请输入采取的处置措施（该内容将同步至 AI 知识库）..."
            ></textarea>
          </div>
        </div>
        <div class="p-6 bg-slate-950/50 flex justify-end gap-3">
          <button @click="showResolveModal = false" class="px-6 py-2 text-slate-400 hover:text-white transition-colors">取消</button>
          <button @click="submitResolution" :disabled="submitting" class="px-6 py-2 bg-accent text-white rounded-xl font-bold hover:bg-accent/90 transition-all disabled:opacity-60">
            {{ submitting ? '处理中...' : '确认处理并入库' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 详情弹窗 -->
    <div v-if="showDetailModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
      <div class="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-lg overflow-hidden shadow-2xl">
        <div class="p-6 border-b border-slate-800 flex justify-between items-center">
          <h3 class="text-xl font-bold text-white flex items-center gap-2">
            <CheckCircle class="w-5 h-5 text-accent" />
            处理详情回溯
          </h3>
          <button @click="showDetailModal = false" class="text-slate-500 hover:text-white">
            <X class="w-6 h-6" />
          </button>
        </div>
        <div class="p-6 space-y-6">
          <div class="space-y-2">
            <span class="text-xs font-bold text-slate-500 uppercase tracking-widest">异常原因</span>
            <div class="p-4 bg-slate-950 rounded-xl border border-slate-800 text-slate-300 text-sm leading-relaxed whitespace-pre-wrap">
              {{ selectedAlert?.cause }}
            </div>
          </div>
          <div class="space-y-2">
            <span class="text-xs font-bold text-slate-500 uppercase tracking-widest">处置方案</span>
            <div class="p-4 bg-accent/5 rounded-xl border border-accent/20 text-accent text-sm leading-relaxed whitespace-pre-wrap">
              {{ selectedAlert?.solution }}
            </div>
          </div>
          <div class="flex justify-between items-center text-xs text-slate-500 pt-4 border-t border-slate-800">
            <span>处理时间: {{ new Date(selectedAlert?.handled_at).toLocaleString() }}</span>
            <span class="flex items-center gap-1 text-accent">
              <CheckCircle class="w-3 h-3" /> 知识库已同步
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
