<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import { History, Search, Package, MapPin, Calendar, Tag, Activity, FileText, LayoutDashboard, Share2 } from 'lucide-vue-next'

const router = useRouter()
const batches = ref([])
const loading = ref(true)
const searchQuery = ref('')

const fetchBatches = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/v1/trace/list')
    batches.value = response.data
  } catch (err) {
    console.error('Failed to fetch batches:', err)
  } finally {
    loading.value = false
  }
}

onMounted(fetchBatches)

const goToVisual = (id) => {
  router.push(`/trace/visual/${id}`)
}

const matchBatch = (batch) => {
  const keyword = searchQuery.value.trim().toLowerCase()
  if (!keyword) return true
  return [
    batch.id,
    batch.grain_type,
    batch.origin,
    batch.variety,
  ]
    .filter(Boolean)
    .some((item) => String(item).toLowerCase().includes(keyword))
}
</script>

<template>
  <div class="space-y-8 max-w-6xl mx-auto">
    <header class="flex justify-between items-end">
      <div>
        <h2 class="text-3xl font-bold text-white flex items-center gap-3">
          <History class="w-8 h-8 text-primary" />
          全链路溯源中心
        </h2>
        <p class="text-slate-400 mt-1">追溯每一粒粮食的数字足迹与生命周期</p>
      </div>
    </header>

    <!-- Filter & Summary -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="md:col-span-3 relative">
        <Search class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500" />
        <input 
          v-model="searchQuery"
          type="text" 
          placeholder="搜索批次编号、粮种或产地..."
          class="w-full pl-12 pr-4 py-3 bg-slate-900 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-primary transition-all"
        />
      </div>
      <div class="bg-primary/10 border border-primary/20 rounded-xl p-3 flex items-center justify-between">
        <div class="text-xs text-primary font-bold uppercase tracking-wider">在库批次</div>
        <div class="text-2xl font-black text-white">{{ batches.length }}</div>
      </div>
    </div>

    <!-- Batch Table -->
    <div class="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="bg-slate-950/50 border-b border-slate-800">
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest">批次编号</th>
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest">粮种/品种</th>
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest">原产地</th>
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest">入库日期</th>
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest">当前重量</th>
            <th class="px-6 py-4 text-xs font-bold text-slate-500 uppercase tracking-widest text-right">操作</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-800">
          <tr v-if="loading" v-for="i in 3" :key="i" class="animate-pulse">
            <td colspan="6" class="px-6 py-4 bg-slate-900/50"></td>
          </tr>
          <tr 
            v-else
            v-for="batch in batches.filter(matchBatch)" 
            :key="batch.id"
            class="hover:bg-slate-800/30 transition-colors group"
          >
            <td class="px-6 py-5">
              <div class="flex items-center gap-3">
                <div class="p-2 bg-slate-800 rounded-lg text-slate-400 group-hover:text-primary transition-colors">
                  <Package class="w-4 h-4" />
                </div>
                <span class="font-mono font-bold text-white">{{ batch.id }}</span>
              </div>
            </td>
            <td class="px-6 py-5 text-slate-300">
              <div class="flex flex-col">
                <span class="text-white font-medium">{{ batch.grain_type }}</span>
                <span class="text-xs text-slate-500">{{ batch.variety }}</span>
              </div>
            </td>
            <td class="px-6 py-5 text-slate-400">
              <div class="flex items-center gap-1">
                <MapPin class="w-3.5 h-3.5" />
                {{ batch.origin }}
              </div>
            </td>
            <td class="px-6 py-5 text-slate-400 text-sm">
              {{ batch.harvest_date ? new Date(batch.harvest_date).toLocaleDateString() : '—' }}
            </td>
            <td class="px-6 py-5">
              <span class="px-2 py-1 bg-slate-950 text-accent rounded text-xs font-bold border border-slate-800">
                {{ batch.weight }} 吨
              </span>
            </td>
            <td class="px-6 py-5 text-right">
              <button 
                @click="goToVisual(batch.id)"
                class="inline-flex items-center gap-2 px-4 py-2 bg-primary/10 text-primary border border-primary/20 rounded-lg hover:bg-primary hover:text-white transition-all text-sm font-bold shadow-lg shadow-primary/5"
              >
                <Share2 class="w-4 h-4" />
                链路可视化
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      
      <div v-if="!loading && batches.length === 0" class="p-20 text-center text-slate-600">
        <Package class="w-12 h-12 mx-auto mb-4 opacity-20" />
        暂无粮食批次数据
      </div>
    </div>
  </div>
</template>
