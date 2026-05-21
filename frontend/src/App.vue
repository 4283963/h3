<template>
  <div class="min-h-screen bg-gray-50">
    <aside class="fixed left-0 top-0 h-full w-64 bg-white border-r border-gray-200 shadow-sm z-30">
      <div class="p-6 border-b border-gray-100">
        <h1 class="text-xl font-bold text-jade-700 flex items-center gap-2">
          <Gem class="w-6 h-6" />
          玉石原石 ERP
        </h1>
      </div>
      <nav class="p-4 space-y-1">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          class="flex items-center gap-3 px-4 py-3 rounded-lg text-gray-600 hover:bg-jade-50 hover:text-jade-700 transition-colors"
          :class="{ 'bg-jade-50 text-jade-700': $route.path === item.path }"
        >
          <component :is="item.icon" class="w-5 h-5" />
          {{ item.label }}
        </router-link>
      </nav>
    </aside>
    <main class="ml-64 min-h-screen">
      <header class="bg-white border-b border-gray-200 sticky top-0 z-20">
        <div class="px-8 py-4 flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-800">{{ $route.name }}</h2>
          <div class="flex items-center gap-4">
            <span class="text-sm text-gray-500">{{ currentDate }}</span>
          </div>
        </div>
      </header>
      <div class="p-8">
        <router-view />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Gem, LayoutDashboard, Box, GitBranch, Warehouse, Truck, Hammer, LineChart } from 'lucide-vue-next'

const menuItems = [
  { path: '/', label: '数据概览', icon: LayoutDashboard },
  { path: '/stones', label: '原石管理', icon: Box },
  { path: '/family-tree', label: '家族树', icon: GitBranch },
  { path: '/processing', label: '加工管理', icon: Hammer },
  { path: '/warehouses', label: '库存查询', icon: Warehouse },
  { path: '/transfers', label: '调拨管理', icon: Truck },
  { path: '/cost-dashboard', label: '成本看板', icon: LineChart },
]

const currentDate = computed(() => {
  return new Date().toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long',
  })
})
</script>
