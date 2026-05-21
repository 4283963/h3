<template>
  <div class="space-y-6">
    <div class="grid grid-cols-3 gap-6">
      <div v-for="inv in inventories" :key="inv.warehouse_id" class="card">
        <div class="flex items-center justify-between mb-4">
          <div class="flex items-center gap-3">
            <div class="w-12 h-12 bg-jade-100 rounded-xl flex items-center justify-center">
              <Warehouse class="w-6 h-6 text-jade-600" />
            </div>
            <div>
              <h3 class="font-semibold text-gray-800">{{ inv.warehouse_name }}</h3>
              <p class="text-sm text-gray-500">{{ inv.total_count }} 件原石</p>
            </div>
          </div>
          <div class="text-right">
            <p class="text-lg font-bold text-gray-800">{{ inv.total_weight.toFixed(2) }}</p>
            <p class="text-xs text-gray-500">kg 总重</p>
          </div>
        </div>

        <div class="space-y-2">
          <div class="flex items-center justify-between text-sm">
            <span class="text-gray-500">主石</span>
            <span class="text-gray-800">{{ countByType(inv, '主石') }} 件</span>
          </div>
          <div class="flex items-center justify-between text-sm">
            <span class="text-gray-500">子石</span>
            <span class="text-gray-800">{{ countByType(inv, '子石') }} 件</span>
          </div>
          <div class="h-2 bg-gray-100 rounded-full overflow-hidden mt-3">
            <div
              class="h-full bg-jade-500 rounded-full"
              :style="{ width: `${getFillRate(inv)}%` }
            ></div>
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <h3 class="font-semibold text-gray-800 mb-4">库存明细</h3>
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead>
          <tr class="border-b border-gray-100">
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">仓库</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">原石编号</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">名称</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">类型</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">场口</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">重量</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">状态</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">操作</th>
          </tr>
          </thead>
          <tbody>
            <template v-for="inv in inventories" :key="inv.warehouse_id">
              <tr v-for="item in inv.items" :key="item.stone_id" class="border-b border-gray-50 hover:bg-gray-50">
                <td class="py-3 px-4 text-sm text-gray-600">{{ inv.warehouse_name }}</td>
                <td class="py-3 px-4">
                  <span class="font-mono text-sm font-medium text-jade-700">{{ item.stone_code }}</span>
                </td>
                <td class="py-3 px-4 text-sm text-gray-800">{{ item.stone_name || '-' }}</td>
                <td class="py-3 px-4">
                  <span :class="item.stone_type === '主石' ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'" class="badge">{{ item.stone_type }}</span>
                </td>
                <td class="py-3 px-4 text-sm text-gray-600">{{ item.mine_field || '-' }}</td>
                <td class="py-3 px-4 text-sm text-gray-600">{{ item.weight }} kg</td>
                <td class="py-3 px-4">
                  <span :class="getStatusClass(item.status)" class="badge">{{ item.status }}</span>
                </td>
                <td class="py-3 px-4">
                  <router-link :to="`/stones/${item.stone_id}`" class="text-jade-600 hover:text-jade-700 text-sm">查看</router-link>
                </td>
              </tr>
            </template>
            <tr v-if="totalItems === 0">
              <td colspan="8" class="py-12 text-center text-gray-400">
                暂无库存数据
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useWarehouseStore } from '../../stores/warehouses'
import { Warehouse } from 'lucide-vue-next'

const warehouseStore = useWarehouseStore()
const inventories = computed(() => warehouseStore.inventories)

const totalItems = computed(() => {
  return inventories.value.reduce((sum, inv) => sum + inv.items.length, 0)
})

const countByType = (inv, type) => {
  return inv.items.filter(i => i.stone_type === type).length
}

const getFillRate = (inv) => {
  const maxCount = 50
  return Math.min((inv.total_count / maxCount) * 100, 100)
}

const getStatusClass = (status) => {
  const classes = {
    '在库': 'bg-green-100 text-green-800',
    '已切片': 'bg-purple-100 text-purple-800',
    '调拨中': 'bg-blue-100 text-blue-800',
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

onMounted(async () => {
  await warehouseStore.fetchInventories()
})
</script>
