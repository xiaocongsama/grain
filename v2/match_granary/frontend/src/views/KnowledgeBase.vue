<script setup>
import { computed, onMounted, ref } from 'vue'
import axios from 'axios'
import {
  Database,
  RefreshCw,
  Search,
  Plus,
  Trash2,
  X,
  Save,
  Sparkles,
  BookOpen,
  Brain,
} from 'lucide-vue-next'

const stats = ref({
  collection_name: 'grain_knowledge',
  total: 0,
  sources: {},
  types: {},
})
const entries = ref([])
const searchQuery = ref('')
const searchLoading = ref(false)
const loading = ref(true)
const showCreateModal = ref(false)
const createForm = ref({
  title: '',
  text: '',
  type: 'general',
  source: 'manual',
})
const searchResults = ref([])

const fetchStats = async () => {
  const { data } = await axios.get('/api/v1/knowledge-base/stats')
  stats.value = data
}

const fetchEntries = async () => {
  const { data } = await axios.get('/api/v1/knowledge-base/entries', {
    params: { limit: 200 },
  })
  entries.value = data
}

const fetchAll = async () => {
  loading.value = true
  try {
    await Promise.all([fetchStats(), fetchEntries()])
  } catch (error) {
    console.error('Failed to fetch knowledge base:', error)
  } finally {
    loading.value = false
  }
}

const runSearch = async () => {
  if (!searchQuery.value.trim()) {
    searchResults.value = []
    return
  }
  searchLoading.value = true
  try {
    const { data } = await axios.post('/api/v1/knowledge-base/search', {
      query: searchQuery.value,
      limit: 8,
    })
    searchResults.value = data.items || []
  } catch (error) {
    console.error('Failed to search knowledge:', error)
    searchResults.value = []
  } finally {
    searchLoading.value = false
  }
}

const submitCreate = async () => {
  try {
    await axios.post('/api/v1/knowledge-base/entries', createForm.value)
    showCreateModal.value = false
    createForm.value = {
      title: '',
      text: '',
      type: 'general',
      source: 'manual',
    }
    await fetchAll()
  } catch (error) {
    console.error('Failed to create knowledge:', error)
  }
}

const removeEntry = async (id) => {
  if (!confirm('确定删除这条知识吗？')) return
  try {
    await axios.delete(`/api/v1/knowledge-base/entries/${id}`)
    await fetchAll()
    if (searchQuery.value.trim()) {
      await runSearch()
    }
  } catch (error) {
    console.error('Failed to delete knowledge:', error)
  }
}

const sourceSummary = computed(() => Object.entries(stats.value.sources || {}))
const typeSummary = computed(() => Object.entries(stats.value.types || {}))

onMounted(fetchAll)
</script>

<template>
  <div class="space-y-6">
    <header class="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div>
        <h2 class="text-3xl font-bold text-white flex items-center gap-3">
          <Database class="w-8 h-8 text-primary" />
          Qdrant 知识库管理
        </h2>
        <p class="text-slate-400 mt-1">查看 `grain_knowledge` 集合、手动维护知识条目，并实时测试 RAG 检索效果</p>
      </div>
      <div class="flex gap-3">
        <button @click="fetchAll" class="btn-secondary">
          <RefreshCw class="w-4 h-4" />
          刷新数据
        </button>
        <button @click="showCreateModal = true" class="btn-primary">
          <Plus class="w-4 h-4" />
          新增知识
        </button>
      </div>
    </header>

    <div v-if="loading" class="flex justify-center py-24">
      <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-primary"></div>
    </div>

    <template v-else>
      <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div class="stat-card">
          <div class="stat-title">集合名称</div>
          <div class="stat-value text-primary break-all">{{ stats.collection_name }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-title">知识总数</div>
          <div class="stat-value">{{ stats.total }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-title">来源种类</div>
          <div class="stat-value">{{ sourceSummary.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-title">类型种类</div>
          <div class="stat-value">{{ typeSummary.length }}</div>
        </div>
      </div>

      <div class="grid grid-cols-1 xl:grid-cols-[minmax(0,1.6fr)_420px] gap-6">
        <div class="space-y-6">
          <div class="panel-card">
            <div class="flex items-center justify-between gap-4 mb-4">
              <div class="panel-title">知识条目列表</div>
              <div class="text-xs text-slate-500">当前展示 {{ entries.length }} 条</div>
            </div>

            <div class="space-y-4 max-h-[620px] overflow-auto pr-2">
              <div
                v-for="item in entries"
                :key="item.id"
                class="rounded-2xl border border-slate-800 bg-slate-950/80 p-5"
              >
                <div class="flex items-start justify-between gap-4">
                  <div class="min-w-0">
                    <div class="flex items-center gap-2 mb-2">
                      <span class="px-2 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary text-[11px] font-bold uppercase tracking-wider">
                        {{ item.type }}
                      </span>
                      <span class="px-2 py-1 rounded-full bg-slate-900 border border-slate-800 text-slate-400 text-[11px]">
                        {{ item.source }}
                      </span>
                    </div>
                    <h3 class="text-lg font-bold text-white">{{ item.title }}</h3>
                    <p class="text-sm text-slate-300 mt-2 leading-6 whitespace-pre-wrap">{{ item.text }}</p>
                    <div class="text-xs text-slate-500 mt-3 break-all">
                      ID: {{ item.id }}
                    </div>
                  </div>
                  <button @click="removeEntry(item.id)" class="p-2 rounded-xl bg-danger/10 text-danger hover:bg-danger/20">
                    <Trash2 class="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div v-if="entries.length === 0" class="rounded-2xl border border-dashed border-slate-800 py-16 text-center text-slate-500">
                当前集合中还没有知识条目
              </div>
            </div>
          </div>
        </div>

        <div class="space-y-6">
          <div class="panel-card">
            <div class="panel-title mb-4">知识统计</div>
            <div class="space-y-4">
              <div>
                <div class="text-xs text-slate-500 uppercase tracking-wider mb-2">来源分布</div>
                <div class="space-y-2">
                  <div v-for="[key, value] in sourceSummary" :key="key" class="summary-row">
                    <span>{{ key }}</span>
                    <strong>{{ value }}</strong>
                  </div>
                </div>
              </div>
              <div>
                <div class="text-xs text-slate-500 uppercase tracking-wider mb-2">类型分布</div>
                <div class="space-y-2">
                  <div v-for="[key, value] in typeSummary" :key="key" class="summary-row">
                    <span>{{ key }}</span>
                    <strong>{{ value }}</strong>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="panel-card">
            <div class="flex items-center gap-2 mb-4">
              <Sparkles class="w-4 h-4 text-primary" />
              <div class="panel-title !mb-0">RAG 检索测试</div>
            </div>
            <div class="space-y-3">
              <div class="relative">
                <Search class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                <input
                  v-model="searchQuery"
                  class="input pl-11"
                  placeholder="输入问题，例如：仓内湿度过高怎么办？"
                  @keyup.enter="runSearch"
                />
              </div>
              <button @click="runSearch" class="btn-primary w-full justify-center" :disabled="searchLoading">
                <Brain class="w-4 h-4" />
                {{ searchLoading ? '检索中...' : '执行向量检索' }}
              </button>
            </div>

            <div class="mt-5 space-y-3 max-h-[360px] overflow-auto pr-2">
              <div
                v-for="item in searchResults"
                :key="`${item.id}-${item.score}`"
                class="rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4"
              >
                <div class="flex items-center justify-between gap-3">
                  <div class="font-bold text-emerald-300">{{ item.title }}</div>
                  <div class="text-xs text-emerald-400">相似度 {{ item.score?.toFixed(4) ?? '—' }}</div>
                </div>
                <div class="text-sm text-slate-200 mt-2 leading-6 whitespace-pre-wrap">{{ item.text }}</div>
              </div>

              <div v-if="searchQuery && !searchLoading && searchResults.length === 0" class="rounded-xl border border-dashed border-slate-800 py-10 text-center text-slate-500">
                当前查询没有检索到结果
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>

    <teleport to="body">
      <div
        v-if="showCreateModal"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4"
        @click.self="showCreateModal = false"
      >
        <div class="w-full max-w-2xl rounded-2xl border border-slate-700 bg-slate-900 p-6 shadow-2xl">
          <div class="flex items-center justify-between mb-6">
            <h3 class="text-lg font-bold text-white flex items-center gap-2">
              <BookOpen class="w-5 h-5 text-primary" />
              新增知识条目
            </h3>
            <button @click="showCreateModal = false" class="text-slate-500 hover:text-white">
              <X class="w-5 h-5" />
            </button>
          </div>

          <div class="space-y-4">
            <div>
              <label class="label">标题</label>
              <input v-model="createForm.title" class="input" placeholder="例如：高湿风险控制" />
            </div>
            <div class="grid grid-cols-2 gap-4">
              <div>
                <label class="label">类型</label>
                <input v-model="createForm.type" class="input" placeholder="例如：humidity_control" />
              </div>
              <div>
                <label class="label">来源</label>
                <input v-model="createForm.source" class="input" placeholder="例如：manual" />
              </div>
            </div>
            <div>
              <label class="label">知识正文</label>
              <textarea
                v-model="createForm.text"
                rows="7"
                class="input min-h-[180px]"
                placeholder="请输入希望写入 Qdrant 的知识内容"
              ></textarea>
            </div>
          </div>

          <div class="flex justify-end gap-3 mt-6">
            <button @click="showCreateModal = false" class="btn-secondary">取消</button>
            <button @click="submitCreate" class="btn-primary">
              <Save class="w-4 h-4" />
              写入知识库
            </button>
          </div>
        </div>
      </div>
    </teleport>
  </div>
</template>

<style scoped>
.btn-primary { @apply inline-flex items-center gap-2 px-5 py-2.5 bg-primary text-white rounded-xl text-sm font-bold hover:bg-primary/90 transition-all shadow-lg shadow-primary/20 disabled:opacity-60; }
.btn-secondary { @apply inline-flex items-center gap-2 px-5 py-2.5 bg-slate-800 text-slate-200 rounded-xl text-sm font-bold hover:bg-slate-700 transition-all; }
.panel-card { @apply rounded-2xl border border-slate-800 bg-slate-900 p-5 shadow-2xl; }
.panel-title { @apply text-xs uppercase tracking-[0.25em] text-slate-500 font-bold; }
.stat-card { @apply rounded-2xl border border-slate-800 bg-slate-900 p-6 shadow-2xl; }
.stat-title { @apply text-xs uppercase tracking-[0.25em] text-slate-500 font-bold; }
.stat-value { @apply mt-3 text-3xl font-black text-white; }
.label { @apply block text-xs text-slate-400 mb-1.5 font-bold uppercase tracking-wider; }
.input { @apply w-full bg-slate-950 border border-slate-800 rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-primary transition-all; }
.summary-row { @apply flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950 px-4 py-3 text-sm text-slate-300; }
</style>
