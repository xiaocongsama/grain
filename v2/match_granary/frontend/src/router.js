import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from './views/Dashboard.vue'
import Alerts from './views/Alerts.vue'
import Agent from './views/Agent.vue'
import Trace from './views/Trace.vue'
import TraceVisual from './views/TraceVisual.vue'
import BinDetail from './views/BinDetail.vue'
import Admin from './views/Admin.vue'
import KnowledgeBase from './views/KnowledgeBase.vue'

const routes = [
  { path: '/', component: Dashboard },
  { path: '/alerts', component: Alerts },
  { path: '/agent', component: Agent },
  { path: '/trace', component: Trace },
  { path: '/trace/visual/:id', component: TraceVisual },
  { path: '/admin', component: Admin },
  { path: '/knowledge-base', component: KnowledgeBase },
  { path: '/bin/:id', component: BinDetail, name: 'BinDetail' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
