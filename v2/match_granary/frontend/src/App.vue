<script setup>
import { LayoutDashboard, AlertTriangle, History, Settings, Package, Cpu, Database } from 'lucide-vue-next'
</script>

<template>
  <div class="flex h-screen bg-slate-950 text-slate-200">
    <!-- Sidebar -->
    <aside class="w-64 bg-slate-900 border-r border-slate-800 flex flex-col">
      <div class="p-6">
        <h1 class="text-xl font-bold text-primary flex items-center gap-2">
          <Package class="w-6 h-6" />
          智慧粮库系统
        </h1>
      </div>
      
      <nav class="flex-1 px-4 space-y-2">
        <router-link 
          to="/" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <LayoutDashboard class="w-5 h-5" />
          全库概览
        </router-link>
        
        <router-link 
          to="/alerts" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <AlertTriangle class="w-5 h-5" />
          实时告警
        </router-link>
        
        <router-link 
          to="/agent" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <Cpu class="w-5 h-5" />
          AI 智能体
        </router-link>
        
        <router-link 
          to="/trace" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <History class="w-5 h-5" />
          全链路溯源
        </router-link>
        
        <router-link 
          to="/admin" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <Settings class="w-5 h-5" />
          管理后台
        </router-link>

        <router-link 
          to="/knowledge-base" 
          class="flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-800 transition-colors"
          active-class="bg-primary/10 text-primary border border-primary/20"
        >
          <Database class="w-5 h-5" />
          知识库管理
        </router-link>
      </nav>
      
      <div class="p-4 border-t border-slate-800">
        <div class="text-xs text-slate-600 text-center">智慧粮库 v1.0</div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 overflow-auto bg-slate-950 p-8">
      <router-view></router-view>
    </main>
  </div>
</template>

<style>
.router-link-active {
  @apply font-medium;
}
</style>
