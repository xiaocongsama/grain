<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
import axios from 'axios'
import {
  Cpu,
  Brain,
  Activity,
  Clock,
  Terminal,
  CheckCircle2,
  AlertCircle,
  BookOpen,
  ChevronDown,
  MessageSquare,
  Send,
  Sparkles,
} from 'lucide-vue-next'

const decisions = ref([])
const capabilities = ref([])
const loading = ref(true)
const expandedIds = ref([])
const pollingTimer = ref(null)
const chatLoading = ref(false)
const chatInput = ref('')
const chatMessages = ref([
  {
    role: 'assistant',
    content: '请输入一个粮仓现场问题，例如“温度持续升高应该怎么处理？”，我会结合知识库与百炼模型给出建议。',
    references: [],
  },
])

const fetchDecisions = async () => {
  try {
    const response = await axios.get('/api/v1/agent/decisions/latest', {
      params: { limit: 10 },
    })
    decisions.value = response.data
    if (!expandedIds.value.length && decisions.value.length) {
      expandedIds.value = [decisions.value[0].id]
    }
  } catch (error) {
    console.error('Failed to fetch agent decisions:', error)
  }
}

const fetchCapabilities = async () => {
  try {
    const response = await axios.get('/api/v1/agent/capabilities')
    capabilities.value = response.data
  } catch (error) {
    console.error('Failed to fetch agent capabilities:', error)
  }
}

const toggleDecision = (decisionId) => {
  if (expandedIds.value.includes(decisionId)) {
    expandedIds.value = expandedIds.value.filter((id) => id !== decisionId)
    return
  }
  expandedIds.value.push(decisionId)
}

const isExpanded = (decisionId) => expandedIds.value.includes(decisionId)

const sendChat = async () => {
  const query = chatInput.value.trim()
  if (!query || chatLoading.value) return

  chatMessages.value.push({
    role: 'user',
    content: query,
    references: [],
  })
  chatInput.value = ''
  chatLoading.value = true

  try {
    const { data } = await axios.post('/api/v1/agent/chat', { query })
    chatMessages.value.push({
      role: 'assistant',
      content: data.answer,
      references: data.references || [],
    })
  } catch (error) {
    chatMessages.value.push({
      role: 'assistant',
      content: '问答接口调用失败，请检查百炼配置或网络连接。',
      references: [],
    })
    console.error('Failed to send chat message:', error)
  } finally {
    chatLoading.value = false
  }
}

const getStepIcon = (step) => {
  switch (step.step) {
    case 'Thought':
      return Brain
    case 'Action':
      return Terminal
    case 'Observation':
      return Activity
    case 'KnowledgeRetrieval':
      return BookOpen
    default:
      return CheckCircle2
  }
}

const getStepColor = (step) => {
  switch (step.step) {
    case 'Thought':
      return 'text-primary'
    case 'Action':
      return 'text-accent'
    case 'Observation':
      return 'text-warning'
    case 'KnowledgeRetrieval':
      return 'text-emerald-400'
    default:
      return 'text-slate-500'
  }
}

const averageConfidence = computed(() => {
  if (!decisions.value.length) return '0.0%'
  const sum = decisions.value.reduce((acc, item) => acc + (item.confidence || 0), 0)
  return `${((sum / decisions.value.length) * 100).toFixed(1)}%`
})

const ragMatchRate = computed(() => {
  if (!decisions.value.length) return '0.0%'
  const matched = decisions.value.filter((decision) =>
    (decision.reasoning_chain_json || []).some((step) => step.step === 'KnowledgeRetrieval' && step.reference)
  ).length
  return `${((matched / decisions.value.length) * 100).toFixed(1)}%`
})

onMounted(async () => {
  await Promise.all([fetchDecisions(), fetchCapabilities()])
  loading.value = false
  pollingTimer.value = setInterval(fetchDecisions, 30000)
})

onUnmounted(() => {
  if (pollingTimer.value) clearInterval(pollingTimer.value)
})
</script>

<template>
  <div class="space-y-8 max-w-7xl mx-auto">
    <header class="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
      <div>
        <h2 class="text-3xl font-bold text-white flex items-center gap-3">
          <Cpu class="w-8 h-8 text-primary" />
          AI 智能体决策中心
        </h2>
        <p class="text-slate-400 mt-1">真实百炼推理 + RAG 知识库 + Tool Call 决策闭环</p>
      </div>
      <div class="flex items-center gap-4">
        <span class="px-3 py-1 bg-primary/10 text-primary rounded-full text-xs font-bold border border-primary/20 flex items-center gap-2">
          <Activity class="w-3.5 h-3.5" />
          推理引擎运行中 (30s 周期)
        </span>
        <button
          @click="fetchDecisions"
          class="px-4 py-2 bg-slate-900 border border-slate-800 text-slate-200 rounded-lg hover:bg-slate-800 transition-colors"
        >
          手动同步
        </button>
      </div>
    </header>

    <div v-if="loading" class="flex justify-center items-center h-64">
      <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary"></div>
    </div>

    <div v-else class="grid grid-cols-1 xl:grid-cols-[minmax(0,1.7fr)_380px] gap-8">
      <div class="space-y-5">
        <div v-if="decisions.length === 0" class="bg-slate-900 border border-slate-800 rounded-xl p-12 text-center text-slate-500">
          目前还没有 AI 决策记录
        </div>

        <div
          v-for="decision in decisions"
          :key="decision.id"
          class="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-2xl"
        >
          <button
            @click="toggleDecision(decision.id)"
            class="w-full p-6 bg-slate-900/60 hover:bg-slate-900 text-left transition-colors"
          >
            <div class="flex items-start justify-between gap-4">
              <div class="flex items-center gap-4 min-w-0">
                <div class="p-2 rounded-lg bg-primary/20 text-primary shrink-0">
                  <Brain class="w-5 h-5" />
                </div>
                <div class="min-w-0">
                  <h3 class="font-bold text-white text-lg truncate">仓位 {{ decision.bin_id }} 自动管控决策</h3>
                  <div class="text-xs text-slate-500 flex items-center gap-1 mt-1">
                    <Clock class="w-3 h-3" />
                    {{ new Date(decision.decision_time).toLocaleString() }}
                  </div>
                  <div class="text-sm text-slate-300 mt-2 truncate">
                    {{ decision.plan_json?.reason || '系统自动巡检，状态正常' }}
                  </div>
                </div>
              </div>
              <div class="flex items-center gap-3 shrink-0">
                <div class="flex items-center gap-2 bg-slate-950 px-3 py-1 rounded-full border border-slate-800">
                  <span class="text-xs text-slate-500">置信度</span>
                  <span class="text-sm font-bold text-accent">{{ (decision.confidence * 100).toFixed(1) }}%</span>
                </div>
                <ChevronDown
                  class="w-5 h-5 text-slate-400 transition-transform"
                  :class="isExpanded(decision.id) ? 'rotate-180' : ''"
                />
              </div>
            </div>
          </button>

          <div v-if="isExpanded(decision.id)" class="px-6 pb-6">
            <div class="flex items-start gap-4 p-4 bg-accent/10 border border-accent/20 rounded-xl mb-6">
              <div class="p-2 rounded-lg bg-accent/20 text-accent">
                <CheckCircle2 class="w-6 h-6" />
              </div>
              <div>
                <h4 class="font-bold text-accent">最终决策: {{ decision.action_type === 'none' ? '维持现状' : decision.action_type }}</h4>
                <p class="text-slate-300 mt-1 text-sm">{{ decision.plan_json?.reason || '系统自动巡检，状态正常' }}</p>
              </div>
            </div>

            <div class="space-y-5">
              <h4 class="text-xs font-bold uppercase tracking-widest text-slate-500 border-b border-slate-800 pb-2 flex items-center gap-2">
                <Terminal class="w-4 h-4" />
                ReAct 推理链路追踪
              </h4>

              <div class="relative pl-6 space-y-6 before:content-[''] before:absolute before:left-0 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
                <div v-for="(step, idx) in decision.reasoning_chain_json" :key="idx" class="relative">
                  <div
                    class="absolute -left-[25px] top-1 w-3 h-3 rounded-full border-2 border-slate-950"
                    :class="[idx === 0 ? 'bg-primary' : 'bg-slate-700']"
                  ></div>

                  <div class="space-y-2">
                    <div class="flex items-center gap-2 text-sm font-bold uppercase tracking-wider" :class="getStepColor(step)">
                      <component :is="getStepIcon(step)" class="w-4 h-4" />
                      {{ step.step }}
                    </div>

                    <div v-if="step.step === 'KnowledgeRetrieval'" class="space-y-2">
                      <p class="text-slate-400 text-xs italic">查询关键词: "{{ step.query }}"</p>
                      <div class="bg-emerald-500/5 border border-emerald-500/20 p-3 rounded-lg text-emerald-100 text-sm">
                        <div class="flex items-center gap-2 mb-1 text-xs font-bold text-emerald-400">
                          <BookOpen class="w-3 h-3" />
                          参考知识
                        </div>
                        {{ step.reference || '本次未命中知识库。' }}
                      </div>
                    </div>

                    <p v-else class="text-slate-300 text-sm leading-relaxed">{{ step.content || step.tool || '无附加内容' }}</p>

                    <div v-if="step.tool" class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 border border-primary/20 text-primary text-xs font-bold">
                      Tool Call: {{ step.tool }}
                    </div>

                    <div v-if="step.input" class="bg-slate-950 p-3 rounded-lg text-xs font-mono text-slate-400 border border-slate-800">
                      调用参数: {{ JSON.stringify(step.input) }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="space-y-6">
        <div class="bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-2xl">
          <div class="flex items-center gap-2 text-white font-bold mb-4">
            <MessageSquare class="w-5 h-5 text-primary" />
            智能问答测试
          </div>
          <div class="rounded-xl border border-slate-800 bg-slate-950 overflow-hidden">
            <div class="h-72 overflow-auto p-4 space-y-4">
              <div
                v-for="(message, index) in chatMessages"
                :key="index"
                class="space-y-2"
              >
                <div class="flex" :class="message.role === 'user' ? 'justify-end' : 'justify-start'">
                  <div
                    class="max-w-[90%] rounded-2xl px-4 py-3 text-sm leading-6"
                    :class="message.role === 'user'
                      ? 'bg-primary text-white'
                      : 'bg-slate-900 border border-slate-800 text-slate-200'"
                  >
                    {{ message.content }}
                  </div>
                </div>
                <div
                  v-if="message.references && message.references.length"
                  class="ml-1 rounded-xl bg-emerald-500/5 border border-emerald-500/20 p-3 text-xs text-emerald-200"
                >
                  <div class="font-bold text-emerald-400 mb-1 flex items-center gap-1">
                    <Sparkles class="w-3 h-3" />
                    知识库参考
                  </div>
                  <div v-for="(reference, refIndex) in message.references" :key="refIndex">
                    {{ reference }}
                  </div>
                </div>
              </div>
            </div>
            <div class="border-t border-slate-800 p-4 space-y-3">
              <textarea
                v-model="chatInput"
                rows="3"
                class="w-full bg-slate-900 border border-slate-800 rounded-xl px-4 py-3 text-sm text-white resize-none focus:outline-none focus:border-primary"
                placeholder="输入一个现场问题，例如：温度太高且湿度偏大，应该怎么处理？"
              ></textarea>
              <button
                @click="sendChat"
                :disabled="chatLoading"
                class="w-full flex items-center justify-center gap-2 px-4 py-3 bg-primary text-white rounded-xl font-bold hover:bg-primary/90 disabled:opacity-60"
              >
                <Send class="w-4 h-4" />
                {{ chatLoading ? '正在请求百炼模型...' : '发送问题' }}
              </button>
            </div>
          </div>
        </div>

        <div class="bg-slate-900 border border-slate-800 rounded-xl p-6">
          <h3 class="text-sm font-bold text-slate-400 mb-6 flex items-center gap-2">
            <Activity class="w-4 h-4" />
            决策统计概览
          </h3>
          <div class="space-y-6">
            <div class="flex justify-between items-end">
              <div class="text-xs text-slate-500">近端决策记录数</div>
              <div class="text-3xl font-bold text-white">{{ decisions.length }}</div>
            </div>
            <div class="flex justify-between items-end">
              <div class="text-xs text-slate-500">平均决策置信度</div>
              <div class="text-3xl font-bold text-accent">{{ averageConfidence }}</div>
            </div>
            <div class="flex justify-between items-end">
              <div class="text-xs text-slate-500">RAG 命中率</div>
              <div class="text-3xl font-bold text-primary">{{ ragMatchRate }}</div>
            </div>
          </div>
        </div>

        <div class="bg-slate-900 border border-slate-800 rounded-xl p-6">
          <h3 class="text-sm font-bold text-slate-400 mb-6 flex items-center gap-2">
            <AlertCircle class="w-4 h-4" />
            智能体核心挂载能力
          </h3>
          <div class="space-y-3">
            <div
              v-for="tool in capabilities"
              :key="tool.name"
              class="p-3 bg-slate-950 rounded-lg border border-slate-800 hover:border-primary/50 transition-colors"
            >
              <div class="flex items-center gap-2 text-sm font-bold text-white mb-1">
                <CheckCircle2 class="w-4 h-4 text-accent" />
                {{ tool.name }}
              </div>
              <p class="text-xs text-slate-500 leading-tight">{{ tool.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
