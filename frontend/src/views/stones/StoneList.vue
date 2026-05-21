<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <select v-model="filters.status" class="input-field w-40">
          <option value="">全部状态</option>
          <option value="在库">在库</option>
          <option value="已切片">已切片</option>
          <option value="调拨中">调拨中</option>
          <option value="已售出">已售出</option>
        </select>
        <select v-model="filters.mine_field" class="input-field w-40">
          <option value="">全部场口</option>
          <option value="切莫">切莫</option>
          <option value="后江">后江</option>
          <option value="帕敢">帕敢</option>
          <option value="木那">木那</option>
          <option value="会卡">会卡</option>
          <option value="抹岗">抹岗</option>
        </select>
        <select v-model="filters.warehouse_id" class="input-field w-40">
          <option :value="null">全部仓库</option>
          <option v-for="wh in warehouses" :key="wh.id" :value="wh.id">{{ wh.name }}</option>
        </select>
      </div>
      <router-link to="/stones/create" class="btn-primary flex items-center gap-2">
        <Plus class="w-4 h-4" />
        录入原石
      </router-link>
    </div>

    <div class="card">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-100">
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">编号</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">名称</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">类型</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">场口</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">重量</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">仓库</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">状态</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="stone in filteredStones" :key="stone.id" class="border-b border-gray-50 hover:bg-gray-50">
            <td class="py-3 px-4">
              <span class="font-mono text-sm font-medium text-jade-700">{{ stone.code }}</span>
            </td>
            <td class="py-3 px-4 text-sm text-gray-800">{{ stone.name || '-' }}</td>
            <td class="py-3 px-4">
              <span :class="stone.type === '主石' ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'" class="badge">
                {{ stone.type }}
              </span>
            </td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ stone.mine_field }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ stone.weight }} kg</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ getWarehouseName(stone.warehouse_id) }}</td>
            <td class="py-3 px-4">
              <span :class="getStatusClass(stone.status)" class="badge">
                {{ stone.status }}
              </span>
            </td>
            <td class="py-3 px-4">
              <div class="flex items-center gap-2">
                <router-link :to="`/stones/${stone.id}`" class="text-jade-600 hover:text-jade-700 text-sm">
                  详情
                </router-link>
              </div>
            </td>
          </tr>
          <tr v-if="filteredStones.length === 0">
            <td colspan="8" class="py-12 text-center text-gray-400">
              暂无原石数据
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useStoneStore } from '../../stores/stones'
import { useWarehouseStore } from '../../stores/warehouses'
import { Plus } from 'lucide-vue-next'

const stoneStore = useStoneStore()
const warehouseStore = useWarehouseStore()

const filters = ref({
  status: '',
  mine_field: '',
  warehouse_id: null,
})

const warehouses = computed(() => warehouseStore.warehouses)

const filteredStones = computed(() => {
  let stones = stoneStore.stones
  if (filters.value.status) {
    stones = stones.filter(s => s.status === filters.value.status)
  }
  if (filters.value.mine_field) {
    stones = stones.filter(s => s.mine_field === filters.value.mine_field)
  }
  if (filters.value.warehouse_id) {
    stones = stones.filter(s => s.warehouse_id === filters.value.warehouse_id)
  }
  return stones
})

const getWarehouseName = (id) => {
  const wh = warehouses.value.find(w => w.id === id)
  return wh?.name || '-'
}

const getStatusClass = (status) => {
  const classes = {
    '在库': 'bg-green-100 text-green-800',
    '已切片': 'bg-purple-100 text-purple-800',
    '调拨中': 'bg-blue-100 text-blue-800',
    '已售出': 'bg-gray-100 text-gray-800',
    '已报废': 'bg-red-100 text-red-800',
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

onMounted(async () => {
  await Promise.all([
    stoneStore.fetchStones(),
    warehouseStore.fetchWarehouses(),
  ])
})
</script>
