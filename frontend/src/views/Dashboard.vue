<template>
  <div class="space-y-6">
    <div class="grid grid-cols-4 gap-6">
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">原石总数</p>
            <p class="text-3xl font-bold text-gray-800 mt-1">{{ stats.totalStones }}</p>
          </div>
          <div class="w-12 h-12 bg-jade-100 rounded-full flex items-center justify-center">
            <Gem class="w-6 h-6 text-jade-600" />
          </div>
        </div>
      </div>
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">主石数量</p>
            <p class="text-3xl font-bold text-gray-800 mt-1">{{ stats.mainStones }}</p>
          </div>
          <div class="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
            <Box class="w-6 h-6 text-blue-600" />
          </div>
        </div>
      </div>
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">子石数量</p>
            <p class="text-3xl font-bold text-gray-800 mt-1">{{ stats.sliceStones }}</p>
          </div>
          <div class="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center">
            <Scissors class="w-6 h-6 text-purple-600" />
          </div>
        </div>
      </div>
      <div class="card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm text-gray-500">总重量 (kg)</p>
            <p class="text-3xl font-bold text-gray-800 mt-1">{{ stats.totalWeight.toFixed(2) }}</p>
          </div>
          <div class="w-12 h-12 bg-orange-100 rounded-full flex items-center justify-center">
            <Scale class="w-6 h-6 text-orange-600" />
          </div>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-6">
      <div v-for="wh in warehouseStats" :key="wh.warehouse_id" class="card">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center">
            <Warehouse class="w-5 h-5 text-gray-600" />
          </div>
          <div>
            <h3 class="font-semibold text-gray-800">{{ wh.warehouse_name }}</h3>
            <p class="text-sm text-gray-500">{{ wh.total_count }} 件 / {{ wh.total_weight.toFixed(2) }} kg</p>
          </div>
        </div>
        <div class="space-y-2">
          <div v-for="item in wh.items.slice(0, 3)" :key="item.stone_id" class="flex items-center justify-between text-sm">
            <span class="text-gray-600">{{ item.stone_code }}</span>
            <span class="text-gray-500">{{ item.weight }} kg</span>
          </div>
          <div v-if="wh.items.length > 3" class="text-xs text-gray-400 text-center pt-2 border-t">
            还有 {{ wh.items.length - 3 }} 件...
          </div>
          <div v-if="wh.items.length === 0" class="text-xs text-gray-400 text-center">
            暂无库存
          </div>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-2 gap-6">
      <div class="card">
        <h3 class="font-semibold text-gray-800 mb-4">最近调拨</h3>
        <div class="space-y-3">
          <div v-for="transfer in recentTransfers" :key="transfer.id" class="flex items-center justify-between py-2 border-b border-gray-50">
            <div class="flex items-center gap-3">
              <Truck class="w-4 h-4 text-gray-400" />
              <div>
                <p class="text-sm font-medium text-gray-800">{{ transfer.transfer_no }}</p>
                <p class="text-xs text-gray-500">原石 #{{ transfer.stone_id }}</p>
              </div>
            </div>
            <span :class="getStatusClass(transfer.status)" class="badge">
              {{ transfer.status }}
            </span>
          </div>
          <div v-if="recentTransfers.length === 0" class="text-sm text-gray-400 text-center py-4">
            暂无调拨记录
          </div>
        </div>
      </div>
      <div class="card">
        <h3 class="font-semibold text-gray-800 mb-4">状态分布</h3>
        <div class="space-y-4">
          <div v-for="item in statusDistribution" :key="item.status" class="space-y-1">
            <div class="flex justify-between text-sm">
              <span class="text-gray-600">{{ item.status }}</span>
              <span class="text-gray-800 font-medium">{{ item.count }}</span>
            </div>
            <div class="h-2 bg-gray-100 rounded-full overflow-hidden">
              <div
                class="h-full bg-jade-500 rounded-full transition-all"
                :style="{ width: `${item.percentage}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useStoneStore } from '../stores/stones'
import { useWarehouseStore } from '../stores/warehouses'
import { useTransferStore } from '../stores/transfers'
import { Gem, Box, Scissors, Scale, Warehouse, Truck } from 'lucide-vue-next'

const stoneStore = useStoneStore()
const warehouseStore = useWarehouseStore()
const transferStore = useTransferStore()

const loading = ref(true)

const stats = computed(() => {
  const stones = stoneStore.stones
  return {
    totalStones: stones.length,
    mainStones: stones.filter(s => s.type === '主石').length,
    sliceStones: stones.filter(s => s.type === '子石').length,
    totalWeight: stones.reduce((sum, s) => sum + s.weight, 0),
  }
})

const warehouseStats = computed(() => warehouseStore.inventories)
const recentTransfers = computed(() => transferStore.transfers.slice(0, 5))

const statusDistribution = computed(() => {
  const stones = stoneStore.stones
  const statusCounts = {}
  stones.forEach(s => {
    statusCounts[s.status] = (statusCounts[s.status] || 0) + 1
  })
  const total = stones.length || 1
  return Object.entries(statusCounts).map(([status, count]) => ({
    status,
    count,
    percentage: (count / total) * 100,
  }))
})

const getStatusClass = (status) => {
  const classes = {
    '在库': 'bg-green-100 text-green-800',
    '已切片': 'bg-purple-100 text-purple-800',
    '调拨中': 'bg-blue-100 text-blue-800',
    '待发货': 'bg-yellow-100 text-yellow-800',
    '已发货': 'bg-orange-100 text-orange-800',
    '已收货': 'bg-green-100 text-green-800',
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

onMounted(async () => {
  await Promise.all([
    stoneStore.fetchStones(),
    warehouseStore.fetchInventories(),
    transferStore.fetchTransfers(),
  ])
  loading.value = false
})
</script>
