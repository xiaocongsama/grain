<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import {
  Building2, Box, PackageSearch, Link2, Cpu, Cog, Plus, Trash2, Edit3, X, Save,
  RefreshCw, AlertCircle, CheckCircle, MapPin, Radio, LayoutDashboard, Activity, ShieldCheck, Database
} from 'lucide-vue-next'

const API = '/api/v1/admin'

const activeTab = ref('dashboard')
const summary = ref(null)
const loading = ref(false)

// --- data stores ---
const warehouses = ref([])
const bins = ref([])
const grainBatches = ref([])
const binGrains = ref([])
const sensors = ref([])
const devices = ref([])

// --- form state ---
const showModal = ref(false)
const modalMode = ref('create')
const editId = ref(null)
const form = ref({})

// --- feedback ---
const toast = ref(null)
const showToast = (msg, ok = true) => {
  toast.value = { msg, ok }
  setTimeout(() => { toast.value = null }, 2500)
}

// --- FETCH helpers ---
const fetchSummary = async () => {
  try {
    const res = await axios.get(`${API}/summary`)
    summary.value = res.data
  } catch (e) {
    console.error('Failed to fetch summary:', e)
  }
}

const fetchAll = async () => {
  loading.value = true
  try {
    await fetchSummary()
    const [w, b, g, bg, s, d] = await Promise.all([
      axios.get(`${API}/warehouse`),
      axios.get(`${API}/bin`),
      axios.get(`${API}/grain-batch`),
      axios.get(`${API}/bin-grain`),
      axios.get(`${API}/sensor`),
      axios.get(`${API}/device`),
    ])
    warehouses.value = w.data
    bins.value = b.data
    grainBatches.value = g.data
    binGrains.value = bg.data
    sensors.value = s.data
    devices.value = d.data
  } catch (e) {
    showToast('数据加载失败', false)
    console.error(e)
  } finally {
    loading.value = false
  }
}

// ============================================================
//  TAB config
// ============================================================
const tabs = [
  { key: 'dashboard',   label: '概览', icon: LayoutDashboard },
  { key: 'warehouse',   label: '粮库', icon: Building2 },
  { key: 'bin',         label: '仓位', icon: Box },
  { key: 'grain-batch', label: '批次', icon: PackageSearch },
  { key: 'bin-grain',   label: '绑定', icon: Link2 },
  { key: 'sensor',      label: '传感器', icon: Radio },
  { key: 'device',      label: '设备', icon: Cog },
]

const listFor = key => {
  const map = { warehouse: warehouses, bin: bins, 'grain-batch': grainBatches, 'bin-grain': binGrains, sensor: sensors, device: devices }
  return map[key]?.value ?? []
}

// ============================================================
//  FORM helpers (generic CRUD)
// ============================================================
const entityUrl = key => {
  if (key === 'grain-batch') return `${API}/grain-batch`
  if (key === 'bin-grain') return `${API}/bin-grain`
  return `${API}/${key}`
}

const buildCreateFields = () => {
  const key = activeTab.value
  if (key === 'warehouse')   return { name: '', location: '', capacity: 0, contact: '' }
  if (key === 'bin')         return { warehouse_id: 0, name: '', type: '', capacity: 0, status: 'normal' }
  if (key === 'grain-batch') return { id: '', grain_type: '', origin: '', harvest_date: '', variety: '', weight: 0 }
  if (key === 'bin-grain')   return { bin_id: 0, batch_id: '', grain_type: '', weight: 0 }
  if (key === 'sensor')      return { bin_id: 0, type: '', position: '', model: '', status: 'active' }
  if (key === 'device')      return { bin_id: 0, type: '', model: '', protocol: '', status: 'off' }
  return {}
}

const openCreate = () => {
  modalMode.value = 'create'
  editId.value = null
  form.value = buildCreateFields()
  showModal.value = true
}

const openEdit = (item) => {
  modalMode.value = 'edit'
  editId.value = item.id
  form.value = { ...item }
  if (form.value.harvest_date) form.value.harvest_date = form.value.harvest_date?.slice(0, 16)
  showModal.value = true
}

const closeModal = () => {
  showModal.value = false
  form.value = {}
}

const submitForm = async () => {
  try {
    const url = entityUrl(activeTab.value)
    const payload = { ...form.value }
    if (modalMode.value === 'create') {
      await axios.post(url, payload)
      showToast('创建成功')
    } else {
      await axios.put(`${url}/${editId.value}`, payload)
      showToast('更新成功')
    }
    closeModal()
    await fetchAll()
  } catch (e) {
    const msg = e.response?.data?.detail ?? '操作失败'
    showToast(msg, false)
  }
}

const removeItem = async (item) => {
  if (!confirm('确定要删除吗？')) return
  try {
    const url = entityUrl(activeTab.value)
    await axios.delete(`${url}/${item.id}`)
    showToast('已删除')
    await fetchAll()
  } catch (e) {
    showToast(e.response?.data?.detail ?? '删除失败', false)
  }
}

onMounted(fetchAll)
</script>

<template>
  <div class="space-y-6">
    <!-- Header -->
    <header class="flex justify-between items-end">
      <div>
        <h2 class="text-3xl font-bold text-white flex items-center gap-3">
          <Cog class="w-8 h-8 text-primary" />
          系统管理后台
        </h2>
        <p class="text-slate-400 mt-1">粮储物联网设备、仓储档案及 AI 智能体参数统一配置</p>
      </div>
      <div class="flex gap-3">
        <button @click="fetchAll" class="btn-secondary">
          <RefreshCw class="w-4 h-4" /> 刷新数据
        </button>
        <button v-if="activeTab !== 'dashboard' && activeTab !== 'bin-grain'" @click="openCreate" class="btn-primary">
          <Plus class="w-4 h-4" /> 新增配置
        </button>
      </div>
    </header>

    <!-- Tab bar -->
    <nav class="flex gap-1 bg-slate-900 rounded-xl p-1.5 border border-slate-800">
      <button
        v-for="tab in tabs" :key="tab.key"
        @click="activeTab = tab.key"
        :class="['flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all',
          activeTab === tab.key ? 'bg-primary text-white shadow-lg' : 'text-slate-400 hover:text-white hover:bg-slate-800']"
      >
        <component :is="tab.icon" class="w-4 h-4" />
        {{ tab.label }}
      </button>
    </nav>

    <!-- Toast -->
    <transition>
      <div v-if="toast" :class="['fixed top-6 right-6 z-50 px-5 py-3 rounded-xl text-sm font-medium shadow-2xl', toast.ok ? 'bg-accent text-white' : 'bg-danger text-white']">
        {{ toast.msg }}
      </div>
    </transition>

    <!-- Loading -->
    <div v-if="loading" class="flex justify-center py-24">
      <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary"></div>
    </div>

    <!-- Dashboard View -->
    <div v-else-if="activeTab === 'dashboard'" class="space-y-6">
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div v-for="(val, key) in summary" :key="key" v-show="!['system_status', 'last_sync'].includes(key)" class="bg-slate-900 border border-slate-800 p-6 rounded-2xl">
          <div class="text-xs font-bold text-slate-500 uppercase mb-2">{{ key }} 总数</div>
          <div class="text-3xl font-black text-white">{{ val }}</div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div class="bg-slate-900 border border-slate-800 p-6 rounded-2xl">
          <h3 class="font-bold text-white mb-4 flex items-center gap-2">
            <Activity class="w-4 h-4 text-primary" />
            系统健康度
          </h3>
          <div class="space-y-4">
            <div class="flex justify-between p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span class="text-slate-400">核心引擎状态</span>
              <span class="text-accent font-bold">运行中</span>
            </div>
            <div class="flex justify-between p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span class="text-slate-400">MQTT 连接</span>
              <span class="text-accent font-bold">已连接</span>
            </div>
            <div class="flex justify-between p-3 bg-slate-950 rounded-lg border border-slate-800">
              <span class="text-slate-400">活动告警</span>
              <span class="text-danger font-bold">{{ summary?.active_alerts || 0 }}</span>
            </div>
          </div>
        </div>

        <div class="bg-slate-900 border border-slate-800 p-6 rounded-2xl">
          <h3 class="font-bold text-white mb-4 flex items-center gap-2">
            <ShieldCheck class="w-4 h-4 text-accent" />
            快速操作
          </h3>
          <div class="grid grid-cols-2 gap-3">
             <button @click="activeTab = 'grain-batch'; openCreate()" class="p-4 bg-slate-950 hover:bg-slate-800 border border-slate-800 rounded-xl text-left transition-all">
                <div class="text-white font-bold text-sm">新粮入库</div>
                <div class="text-[10px] text-slate-500 mt-1">登记批次档案</div>
             </button>
             <button @click="activeTab = 'bin-grain'; openCreate()" class="p-4 bg-slate-950 hover:bg-slate-800 border border-slate-800 rounded-xl text-left transition-all">
                <div class="text-white font-bold text-sm">仓位分配</div>
                <div class="text-[10px] text-slate-500 mt-1">建立批次-仓位绑定</div>
             </button>
             <button @click="activeTab = 'sensor'; openCreate()" class="p-4 bg-slate-950 hover:bg-slate-800 border border-slate-800 rounded-xl text-left transition-all">
                <div class="text-white font-bold text-sm">挂载传感器</div>
                <div class="text-[10px] text-slate-500 mt-1">接入新硬件终端</div>
             </button>
             <button @click="activeTab = 'device'; openCreate()" class="p-4 bg-slate-950 hover:bg-slate-800 border border-slate-800 rounded-xl text-left transition-all">
                <div class="text-white font-bold text-sm">配置设备</div>
                <div class="text-[10px] text-slate-500 mt-1">管控风机/谷冷机</div>
             </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Table View -->
    <div v-else class="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl">
      <table class="w-full text-sm">
        <thead class="bg-slate-950 text-slate-400 text-xs uppercase tracking-wider">
          <tr v-if="activeTab === 'warehouse'">
            <th class="px-6 py-4 text-left">ID</th><th class="px-6 py-4 text-left">名称</th><th class="px-6 py-4 text-left">位置</th><th class="px-6 py-4 text-left">容量(吨)</th><th class="px-6 py-4 text-left">联系人</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
          <tr v-if="activeTab === 'bin'">
            <th class="px-6 py-4 text-left">ID</th><th class="px-6 py-4 text-left">名称</th><th class="px-6 py-4 text-left">所属粮库ID</th><th class="px-6 py-4 text-left">类型</th><th class="px-6 py-4 text-left">容量</th><th class="px-6 py-4 text-left">状态</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
          <tr v-if="activeTab === 'grain-batch'">
            <th class="px-6 py-4 text-left">批次号</th><th class="px-6 py-4 text-left">粮种</th><th class="px-6 py-4 text-left">产地</th><th class="px-6 py-4 text-left">收获日期</th><th class="px-6 py-4 text-left">品种</th><th class="px-6 py-4 text-left">重量</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
          <tr v-if="activeTab === 'bin-grain'">
            <th class="px-6 py-4 text-left">ID</th><th class="px-6 py-4 text-left">仓位</th><th class="px-6 py-4 text-left">批次号</th><th class="px-6 py-4 text-left">粮种</th><th class="px-6 py-4 text-left">重量</th><th class="px-6 py-4 text-left">入库日期</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
          <tr v-if="activeTab === 'sensor'">
            <th class="px-6 py-4 text-left">ID</th><th class="px-6 py-4 text-left">仓位</th><th class="px-6 py-4 text-left">类型</th><th class="px-6 py-4 text-left">位置</th><th class="px-6 py-4 text-left">型号</th><th class="px-6 py-4 text-left">状态</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
          <tr v-if="activeTab === 'device'">
            <th class="px-6 py-4 text-left">ID</th><th class="px-6 py-4 text-left">仓位</th><th class="px-6 py-4 text-left">类型</th><th class="px-6 py-4 text-left">型号</th><th class="px-6 py-4 text-left">协议</th><th class="px-6 py-4 text-left">状态</th><th class="px-6 py-4 text-right">操作</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-slate-800">
          <template v-if="activeTab === 'warehouse'">
            <tr v-for="item in warehouses" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-slate-400 font-mono">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.name }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.location }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.capacity }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.contact }}</td>
              <td class="px-6 py-4 text-right">
                <button @click="openEdit(item)" class="text-primary hover:text-white mr-3"><Edit3 class="w-4 h-4 inline" /></button>
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>

          <template v-if="activeTab === 'bin'">
            <tr v-for="item in bins" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-slate-400 font-mono">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.name }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.warehouse_id }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.type }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.capacity }}</td>
              <td class="px-6 py-4"><span :class="['px-2 py-1 rounded text-xs font-bold', item.status === 'normal' ? 'bg-accent/10 text-accent' : 'bg-danger/10 text-danger']">{{ item.status }}</span></td>
              <td class="px-6 py-4 text-right">
                <button @click="openEdit(item)" class="text-primary hover:text-white mr-3"><Edit3 class="w-4 h-4 inline" /></button>
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>

          <template v-if="activeTab === 'grain-batch'">
            <tr v-for="item in grainBatches" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-primary font-mono font-bold">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.grain_type }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.origin }}</td>
              <td class="px-6 py-4 text-slate-300">{{ (item.harvest_date ?? '').slice(0, 10) }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.variety }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.weight }} 吨</td>
              <td class="px-6 py-4 text-right">
                <button @click="openEdit(item)" class="text-primary hover:text-white mr-3"><Edit3 class="w-4 h-4 inline" /></button>
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>

          <template v-if="activeTab === 'bin-grain'">
            <tr v-for="item in binGrains" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-slate-400 font-mono">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.bin_id }}号仓</td>
              <td class="px-6 py-4 text-primary font-mono">{{ item.batch_id }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.grain_type }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.weight }} 吨</td>
              <td class="px-6 py-4 text-slate-300">{{ (item.inbound_date ?? '').slice(0, 16) }}</td>
              <td class="px-6 py-4 text-right">
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>

          <template v-if="activeTab === 'sensor'">
            <tr v-for="item in sensors" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-slate-400 font-mono">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.bin_id }}号仓</td>
              <td class="px-6 py-4 text-slate-300">{{ item.type === 'temp_humi' ? '温湿度' : item.type === 'gas' ? '气体' : item.type }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.position }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.model }}</td>
              <td class="px-6 py-4"><span :class="['px-2 py-1 rounded text-xs font-bold', item.status === 'active' ? 'bg-accent/10 text-accent' : 'bg-slate-800 text-slate-500']">{{ item.status }}</span></td>
              <td class="px-6 py-4 text-right">
                <button @click="openEdit(item)" class="text-primary hover:text-white mr-3"><Edit3 class="w-4 h-4 inline" /></button>
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>

          <template v-if="activeTab === 'device'">
            <tr v-for="item in devices" :key="item.id" class="hover:bg-slate-800/50 transition-colors">
              <td class="px-6 py-4 text-slate-400 font-mono">{{ item.id }}</td>
              <td class="px-6 py-4 text-white font-medium">{{ item.bin_id }}号仓</td>
              <td class="px-6 py-4 text-slate-300">{{ item.type === 'fan' ? '风机' : item.type === 'fumigation' ? '熏蒸设备' : item.type === 'cooling' ? '谷冷机' : item.type }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.model }}</td>
              <td class="px-6 py-4 text-slate-300">{{ item.protocol }}</td>
              <td class="px-6 py-4"><span :class="['px-2 py-1 rounded text-xs font-bold', item.status === 'on' ? 'bg-accent/10 text-accent' : item.status === 'off' ? 'bg-slate-800 text-slate-500' : 'bg-danger/10 text-danger']">{{ item.status }}</span></td>
              <td class="px-6 py-4 text-right">
                <button @click="openEdit(item)" class="text-primary hover:text-white mr-3"><Edit3 class="w-4 h-4 inline" /></button>
                <button @click="removeItem(item)" class="text-danger hover:text-red-300"><Trash2 class="w-4 h-4 inline" /></button>
              </td>
            </tr>
          </template>
        </tbody>
      </table>

      <div v-if="listFor(activeTab).length === 0" class="py-16 text-center text-slate-500">
        暂无数据，点击右上角「新增」按钮添加
      </div>
    </div>

    <!-- ========================== MODAL ========================== -->
    <teleport to="body">
      <transition>
        <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm" @click.self="closeModal">
          <div class="bg-slate-900 border border-slate-700 rounded-2xl w-full max-w-lg p-6 shadow-2xl">
            <div class="flex justify-between items-center mb-6">
              <h3 class="text-lg font-bold text-white">{{ modalMode === 'create' ? '新增配置' : '编辑配置' }}</h3>
              <button @click="closeModal" class="text-slate-500 hover:text-white"><X class="w-5 h-5" /></button>
            </div>

            <div v-if="activeTab === 'warehouse'" class="space-y-4">
              <div><label class="label">名称</label><input v-model="form.name" class="input" placeholder="例: 第一储备粮库" /></div>
              <div><label class="label">位置</label><input v-model="form.location" class="input" placeholder="例: 山东省济南市" /></div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">容量(吨)</label><input v-model.number="form.capacity" type="number" class="input" /></div>
                <div><label class="label">联系人</label><input v-model="form.contact" class="input" placeholder="例: 张三 13800138000" /></div>
              </div>
            </div>

            <div v-if="activeTab === 'bin'" class="space-y-4">
              <div><label class="label">所属粮库ID</label><input v-model.number="form.warehouse_id" type="number" class="input" /></div>
              <div><label class="label">名称</label><input v-model="form.name" class="input" placeholder="例: 1号仓" /></div>
              <div class="grid grid-cols-3 gap-4">
                <div><label class="label">类型</label><input v-model="form.type" class="input" placeholder="平房仓/浅圆仓/立筒仓" /></div>
                <div><label class="label">容量(吨)</label><input v-model.number="form.capacity" type="number" class="input" /></div>
                <div><label class="label">状态</label><select v-model="form.status" class="input"><option value="normal">normal</option><option value="alert">alert</option><option value="maintenance">maintenance</option></select></div>
              </div>
            </div>

            <div v-if="activeTab === 'grain-batch'" class="space-y-4">
              <div><label class="label">批次号</label><input v-model="form.id" class="input" placeholder="例: BATCH20260403" :disabled="modalMode==='edit'" /></div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">粮种</label><input v-model="form.grain_type" class="input" placeholder="小麦 / 稻谷" /></div>
                <div><label class="label">品种</label><input v-model="form.variety" class="input" placeholder="例: 郑麦123" /></div>
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">产地</label><input v-model="form.origin" class="input" placeholder="例: 河南郑州" /></div>
                <div><label class="label">重量(吨)</label><input v-model.number="form.weight" type="number" class="input" /></div>
              </div>
              <div><label class="label">收获日期</label><input v-model="form.harvest_date" type="datetime-local" class="input" /></div>
            </div>

            <div v-if="activeTab === 'bin-grain'" class="space-y-4">
              <div><label class="label">仓位ID</label><input v-model.number="form.bin_id" type="number" class="input" /></div>
              <div><label class="label">批次号</label><input v-model="form.batch_id" class="input" placeholder="例: BATCH20260403" /></div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">粮种</label><input v-model="form.grain_type" class="input" /></div>
                <div><label class="label">重量(吨)</label><input v-model.number="form.weight" type="number" class="input" /></div>
              </div>
            </div>

            <div v-if="activeTab === 'sensor'" class="space-y-4">
              <div><label class="label">仓位ID</label><input v-model.number="form.bin_id" type="number" class="input" /></div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">类型</label><select v-model="form.type" class="input"><option value="temp_humi">temp_humi (温湿度)</option><option value="gas">gas (气体)</option></select></div>
                <div><label class="label">型号</label><input v-model="form.model" class="input" placeholder="例: DHT22" /></div>
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">位置</label><input v-model="form.position" class="input" placeholder="例: center_top" /></div>
                <div><label class="label">状态</label><select v-model="form.status" class="input"><option value="active">active</option><option value="inactive">inactive</option></select></div>
              </div>
            </div>

            <div v-if="activeTab === 'device'" class="space-y-4">
              <div><label class="label">仓位ID</label><input v-model.number="form.bin_id" type="number" class="input" /></div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">类型</label><select v-model="form.type" class="input"><option value="fan">fan (风机)</option><option value="cooling">cooling (谷冷机)</option><option value="fumigation">fumigation (熏蒸设备)</option></select></div>
                <div><label class="label">型号</label><input v-model="form.model" class="input" placeholder="例: V-100" /></div>
              </div>
              <div class="grid grid-cols-2 gap-4">
                <div><label class="label">协议</label><input v-model="form.protocol" class="input" placeholder="例: MQTT" /></div>
                <div><label class="label">状态</label><select v-model="form.status" class="input"><option value="off">off</option><option value="on">on</option><option value="error">error</option></select></div>
              </div>
            </div>

            <div class="flex justify-end gap-3 mt-6">
              <button @click="closeModal" class="btn-secondary">取消</button>
              <button @click="submitForm" class="btn-primary"><Save class="w-4 h-4" /> 保存配置</button>
            </div>
          </div>
        </div>
      </transition>
    </teleport>
  </div>
</template>

<style scoped>
.label { @apply block text-xs text-slate-400 mb-1.5 font-bold uppercase tracking-wider; }
.input { @apply w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-primary transition-all; }
.btn-primary { @apply inline-flex items-center gap-2 px-6 py-2.5 bg-primary text-white rounded-xl text-sm font-bold hover:bg-primary/90 transition-all shadow-lg shadow-primary/20; }
.btn-secondary { @apply inline-flex items-center gap-2 px-6 py-2.5 bg-slate-800 text-slate-200 rounded-xl text-sm font-bold hover:bg-slate-700 transition-all; }
</style>
