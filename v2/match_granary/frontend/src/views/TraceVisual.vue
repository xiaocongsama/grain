<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import {
  ArrowLeft,
  Package,
  ShieldCheck,
  Activity,
  Info,
  CheckCircle2,
  ZoomIn,
  ZoomOut,
  ScanSearch,
  ArrowRightLeft,
  Download,
  Move,
} from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const batchId = route.params.id
const traceData = ref(null)
const loading = ref(true)
const selectedNode = ref(null)
const orientation = ref('horizontal')
const zoom = ref(1)
const panX = ref(0)
const panY = ref(0)
const isDragging = ref(false)
const dragStart = ref({ x: 0, y: 0, panX: 0, panY: 0 })

const fetchTrace = async () => {
  try {
    const response = await axios.get(`/api/v1/trace/${batchId}`)
    if (response.data?.error) {
      traceData.value = null
      return
    }
    traceData.value = response.data
    selectedNode.value = { type: 'batch', data: traceData.value.batch }
  } catch (err) {
    console.error('Failed to fetch trace data:', err)
  } finally {
    loading.value = false
  }
}

const nodeList = computed(() => {
  if (!traceData.value) return []
  const nodes = [
    {
      key: `batch-${traceData.value.batch.id}`,
      type: 'batch',
      title: `批次 ${traceData.value.batch.id}`,
      subtitle: `${traceData.value.batch.grain_type} / ${traceData.value.batch.origin}`,
      data: traceData.value.batch,
    },
  ]

  ;(traceData.value.events || []).forEach((event, index) => {
    nodes.push({
      key: `event-${event.id}`,
      type: 'event',
      title: event.event_type,
      subtitle: new Date(event.timestamp).toLocaleString(),
      data: event,
      index,
    })
  })
  return nodes
})

const positionedNodes = computed(() => {
  const spacing = 260
  const cross = 180
  return nodeList.value.map((node, index) => {
    if (orientation.value === 'horizontal') {
      return {
        ...node,
        x: 120 + index * spacing,
        y: 180 + (index % 2 === 0 ? 0 : cross),
      }
    }
    return {
      ...node,
      x: 180 + (index % 2 === 0 ? 0 : cross),
      y: 100 + index * spacing,
    }
  })
})

const canvasWidth = computed(() => {
  if (!positionedNodes.value.length) return 1200
  return Math.max(...positionedNodes.value.map((item) => item.x)) + 420
})

const canvasHeight = computed(() => {
  if (!positionedNodes.value.length) return 900
  return Math.max(...positionedNodes.value.map((item) => item.y)) + 320
})

const latestEnvSnapshots = computed(() => {
  return (traceData.value?.environment_snapshot || []).slice(0, 8)
})

const selectNode = (node) => {
  selectedNode.value = { type: node.type, data: node.data }
}

const getNodeColor = (nodeType, eventType) => {
  if (nodeType === 'batch') return 'border-primary/30 bg-primary/10 text-primary'
  switch (eventType) {
    case 'INBOUND':
      return 'border-emerald-400/30 bg-emerald-400/10 text-emerald-300'
    case 'STORAGE_CHECK':
      return 'border-cyan-400/30 bg-cyan-400/10 text-cyan-300'
    case 'DISPOSAL':
      return 'border-orange-400/30 bg-orange-400/10 text-orange-300'
    default:
      return 'border-slate-700 bg-slate-900 text-slate-300'
  }
}

const zoomIn = () => {
  zoom.value = Math.min(zoom.value + 0.1, 1.8)
}

const zoomOut = () => {
  zoom.value = Math.max(zoom.value - 0.1, 0.6)
}

const resetCanvas = () => {
  zoom.value = 1
  panX.value = 0
  panY.value = 0
}

const startDrag = (event) => {
  isDragging.value = true
  dragStart.value = {
    x: event.clientX,
    y: event.clientY,
    panX: panX.value,
    panY: panY.value,
  }
}

const onDrag = (event) => {
  if (!isDragging.value) return
  panX.value = dragStart.value.panX + (event.clientX - dragStart.value.x)
  panY.value = dragStart.value.panY + (event.clientY - dragStart.value.y)
}

const stopDrag = () => {
  isDragging.value = false
}

const exportReport = () => {
  window.print()
}

onMounted(fetchTrace)
</script>

<template>
  <div class="h-[calc(100vh-120px)] flex flex-col gap-6">
    <header class="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
      <div class="flex items-center gap-4">
        <button
          @click="router.back()"
          class="p-2 hover:bg-slate-800 rounded-full transition-colors text-slate-400"
        >
          <ArrowLeft class="w-6 h-6" />
        </button>
        <div>
          <h2 class="text-2xl font-bold text-white">可视化链路分析: {{ batchId }}</h2>
          <div class="flex items-center gap-2 text-xs text-slate-500 mt-1">
            <ShieldCheck class="w-3.5 h-3.5 text-accent" />
            链路状态: {{ traceData?.status || '加载中' }} | 区块链哈希: {{ traceData?.blockchain_tx || '未返回' }}
          </div>
        </div>
      </div>

      <div class="flex flex-wrap gap-3">
        <button @click="orientation = orientation === 'horizontal' ? 'vertical' : 'horizontal'" class="toolbar-btn">
          <ArrowRightLeft class="w-4 h-4" />
          切换{{ orientation === 'horizontal' ? '纵向' : '横向' }}排序
        </button>
        <button @click="zoomOut" class="toolbar-btn">
          <ZoomOut class="w-4 h-4" />
          缩小
        </button>
        <button @click="zoomIn" class="toolbar-btn">
          <ZoomIn class="w-4 h-4" />
          放大
        </button>
        <button @click="resetCanvas" class="toolbar-btn">
          <Move class="w-4 h-4" />
          复位画布
        </button>
      </div>
    </header>

    <div v-if="loading" class="flex-1 flex justify-center items-center">
      <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
    </div>

    <div v-else-if="!traceData" class="flex-1 flex items-center justify-center bg-slate-950 rounded-2xl border border-slate-800 text-slate-500">
      未找到该批次的全链路数据
    </div>

    <div v-else class="flex-1 flex gap-6 overflow-hidden">
      <div
        class="flex-1 rounded-2xl border border-slate-800 overflow-hidden bg-grid relative"
        @mousemove="onDrag"
        @mouseup="stopDrag"
        @mouseleave="stopDrag"
      >
        <div class="absolute top-4 left-4 z-20 px-3 py-2 rounded-xl bg-slate-950/80 border border-slate-800 text-xs text-slate-400 flex items-center gap-2">
          <ScanSearch class="w-4 h-4 text-primary" />
          当前缩放 {{ (zoom * 100).toFixed(0) }}%
        </div>

        <div class="w-full h-full overflow-hidden cursor-grab active:cursor-grabbing select-none" @mousedown="startDrag">
          <div
            class="relative origin-top-left transition-transform duration-200"
            :style="{
              width: `${canvasWidth}px`,
              height: `${canvasHeight}px`,
              transform: `translate(${panX}px, ${panY}px) scale(${zoom})`,
            }"
          >
            <svg class="absolute inset-0 pointer-events-none" :width="canvasWidth" :height="canvasHeight">
              <defs>
                <marker id="flow-arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto">
                  <path d="M0,0 L12,6 L0,12 z" fill="#38bdf8" />
                </marker>
              </defs>
              <line
                v-for="(node, index) in positionedNodes.slice(0, -1)"
                :key="`${node.key}-line`"
                :x1="node.x + 150"
                :y1="node.y + 60"
                :x2="positionedNodes[index + 1].x + 20"
                :y2="positionedNodes[index + 1].y + 60"
                stroke="#38bdf8"
                stroke-width="3"
                stroke-linecap="round"
                stroke-dasharray="10 10"
                marker-end="url(#flow-arrow)"
                class="flow-line"
              />
            </svg>

            <div
              v-for="node in positionedNodes"
              :key="node.key"
              class="absolute w-[300px] rounded-2xl border shadow-[0_20px_50px_rgba(15,23,42,0.4)] backdrop-blur-sm cursor-pointer transition-all duration-300 hover:-translate-y-1"
              :class="[
                getNodeColor(node.type, node.data.event_type),
                selectedNode?.data?.id === node.data.id ? 'ring-4 ring-primary/20 border-primary' : '',
              ]"
              :style="{ left: `${node.x}px`, top: `${node.y}px` }"
              @click="selectNode(node)"
            >
              <div class="p-5">
                <div class="flex items-start justify-between gap-3">
                  <div>
                    <div class="text-xs uppercase tracking-[0.25em] opacity-70 font-bold">
                      {{ node.type === 'batch' ? '源头批次' : '事件节点' }}
                    </div>
                    <div class="text-lg font-bold mt-1">{{ node.title }}</div>
                    <div class="text-xs mt-2 opacity-80 leading-5">{{ node.subtitle }}</div>
                  </div>
                  <div class="w-11 h-11 rounded-xl bg-slate-950/50 border border-white/10 flex items-center justify-center">
                    <Package v-if="node.type === 'batch'" class="w-5 h-5" />
                    <Activity v-else class="w-5 h-5" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="w-[380px] bg-slate-900 border border-slate-800 rounded-2xl flex flex-col overflow-hidden shadow-2xl">
        <div class="p-6 border-b border-slate-800 bg-slate-950/50 flex items-center gap-3">
          <Info class="w-5 h-5 text-primary" />
          <h3 class="font-bold text-white">节点详情</h3>
        </div>

        <div class="flex-1 overflow-auto p-6 space-y-6">
          <div class="grid grid-cols-2 gap-3">
            <div class="stat-card">
              <div class="stat-title">事件数</div>
              <div class="stat-value">{{ traceData.events.length }}</div>
            </div>
            <div class="stat-card">
              <div class="stat-title">环境快照</div>
              <div class="stat-value">{{ traceData.environment_snapshot.length }}</div>
            </div>
          </div>

          <template v-if="selectedNode?.type === 'batch'">
            <div class="panel-card">
              <div class="panel-title">批次基础档案</div>
              <div class="detail-row"><span>批次编号</span><strong>{{ selectedNode.data.id }}</strong></div>
              <div class="detail-row"><span>粮种</span><strong>{{ selectedNode.data.grain_type }}</strong></div>
              <div class="detail-row"><span>产地</span><strong>{{ selectedNode.data.origin }}</strong></div>
              <div class="detail-row"><span>品种</span><strong>{{ selectedNode.data.variety }}</strong></div>
              <div class="detail-row"><span>重量</span><strong>{{ selectedNode.data.weight }} 吨</strong></div>
            </div>
          </template>

          <template v-else-if="selectedNode?.type === 'event'">
            <div class="panel-card">
              <div class="panel-title">当前事件</div>
              <div class="detail-row"><span>事件类型</span><strong>{{ selectedNode.data.event_type }}</strong></div>
              <div class="detail-row"><span>发生时间</span><strong>{{ new Date(selectedNode.data.timestamp).toLocaleString() }}</strong></div>
            </div>

            <div class="panel-card">
              <div class="panel-title">环节数据记录</div>
              <div class="grid grid-cols-1 gap-3">
                <div
                  v-for="(val, key) in selectedNode.data.event_data_json"
                  :key="key"
                  class="rounded-xl border border-slate-800 bg-slate-950 p-3"
                >
                  <div class="text-[10px] text-slate-500 uppercase font-bold tracking-[0.2em]">{{ key }}</div>
                  <div class="text-sm text-white font-bold mt-1 break-all">{{ val }}</div>
                </div>
              </div>
            </div>
          </template>

          <div class="panel-card">
            <div class="panel-title">最新环境快照</div>
            <div class="space-y-2">
              <div
                v-for="(snapshot, index) in latestEnvSnapshots"
                :key="index"
                class="rounded-xl border border-slate-800 bg-slate-950 p-3"
              >
                <div class="text-[11px] text-slate-500">{{ new Date(snapshot.time).toLocaleString() }}</div>
                <div class="mt-1 flex gap-4 text-sm">
                  <span class="text-orange-300">温度 {{ snapshot.t !== null && snapshot.t !== undefined ? Number(snapshot.t).toFixed(2) : '—' }}°C</span>
                  <span class="text-cyan-300">湿度 {{ snapshot.h !== null && snapshot.h !== undefined ? Number(snapshot.h).toFixed(2) : '—' }}%</span>
                </div>
              </div>
            </div>
          </div>

          <div class="flex items-center gap-3 p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-xl">
            <CheckCircle2 class="w-5 h-5 text-emerald-400" />
            <div class="text-xs font-bold text-emerald-400">区块链状态 {{ traceData.status }}，链上哈希 {{ traceData.blockchain_tx }}</div>
          </div>
        </div>

        <div class="p-6 border-t border-slate-800 bg-slate-950/30">
          <button
            @click="exportReport"
            class="w-full py-3 bg-slate-800 hover:bg-slate-700 text-white rounded-xl text-sm font-bold transition-all flex items-center justify-center gap-2"
          >
            <Download class="w-4 h-4" />
            导出溯源报告
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.bg-grid {
  background-color: #020617;
  background-image:
    linear-gradient(rgba(51, 65, 85, 0.35) 1px, transparent 1px),
    linear-gradient(90deg, rgba(51, 65, 85, 0.35) 1px, transparent 1px);
  background-size: 32px 32px;
}

.toolbar-btn {
  @apply inline-flex items-center gap-2 rounded-xl border border-slate-800 bg-slate-900 px-4 py-2 text-sm text-slate-200 transition-colors hover:bg-slate-800;
}

.panel-card {
  @apply rounded-2xl border border-slate-800 bg-slate-950/70 p-4 space-y-3;
}

.panel-title {
  @apply text-xs font-bold uppercase tracking-[0.25em] text-slate-500;
}

.detail-row {
  @apply flex items-center justify-between gap-4 text-sm text-slate-300;
}

.detail-row span {
  @apply text-slate-500;
}

.stat-card {
  @apply rounded-2xl border border-slate-800 bg-slate-950/70 p-4;
}

.stat-title {
  @apply text-xs uppercase tracking-[0.25em] text-slate-500;
}

.stat-value {
  @apply mt-2 text-2xl font-bold text-white;
}

.flow-line {
  animation: dash 1.2s linear infinite;
}

@keyframes dash {
  to {
    stroke-dashoffset: -40;
  }
}
</style>
