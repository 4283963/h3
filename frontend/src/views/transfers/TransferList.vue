<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <select v-model="filters.status" class="input-field w-40">
          <option value="">全部状态</option>
          <option value="待发货">待发货</option>
          <option value="已发货">已发货</option>
          <option value="运输中">运输中</option>
          <option value="已收货">已收货</option>
          <option value="已取消">已取消</option>
        </select>
      </div>
      <router-link to="/transfers/create" class="btn-primary flex items-center gap-2">
        <Plus class="w-4 h-4" />
        新建调拨
      </router-link>
    </div>

    <div class="card">
      <table class="w-full">
        <thead>
        <tr class="border-b border-gray-100">
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">调拨单号</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">原石</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">调出仓库</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">调入仓库</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">重量</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">状态</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">创建时间</th>
          <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">操作</th>
        </tr>
        </thead>
        <tbody>
          <tr v-for="transfer in filteredTransfers" :key="transfer.id" class="border-b border-gray-50 hover:bg-gray-50">
            <td class="py-3 px-4">
              <span class="font-mono text-sm font-medium text-jade-700">{{ transfer.transfer_no }}</span>
            </td>
            <td class="py-3 px-4 text-sm text-gray-800">#{{ transfer.stone_id }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ getWarehouseName(transfer.from_warehouse_id) }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ getWarehouseName(transfer.to_warehouse_id) }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ transfer.weight || '-' }} kg</td>
            <td class="py-3 px-4">
              <span :class="getStatusClass(transfer.status)" class="badge">{{ transfer.status }}</span>
            </td>
            <td class="py-3 px-4 text-sm text-gray-500">{{ formatDate(transfer.created_at) }}</td>
            <td class="py-3 px-4">
              <div class="flex items-center gap-2">
                <select
                  v-if="transfer.status === '待发货'"
                  @change="(e) => updateStatus(transfer.id, e.target.value)"
                  class="text-xs border border-gray-200 rounded px-2 py-1"
                >
                  <option value="">操作</option>
                  <option value="已发货">发货</option>
                  <option value="已取消">取消</option>
                </select>
                <select
                  v-if="transfer.status === '已发货' || transfer.status === '运输中'"
                  @change="(e) => updateStatus(transfer.id, e.target.value)"
                  class="text-xs border border-gray-200 rounded px-2 py-1"
                >
                  <option value="">操作</option>
                  <option value="运输中">运输中</option>
                  <option value="已收货">收货</option>
                </select>
              </div>
            </td>
          </tr>
          <tr v-if="filteredTransfers.length === 0">
            <td colspan="8" class="py-12 text-center text-gray-400">
              暂无调拨记录
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useTransferStore } from '../../stores/transfers'
import { useWarehouseStore } from '../../stores/warehouses'
import { Plus } from 'lucide-vue-next'

const transferStore = useTransferStore()
const warehouseStore = useWarehouseStore()

const filters = ref({ status: '' })

const filteredTransfers = computed(() => {
  let transfers = transferStore.transfers
  if (filters.value.status) {
    transfers = transfers.filter(t => t.status === filters.value.status)
  }
  return transfers
})

const getWarehouseName = (id) => {
  const wh = warehouseStore.warehouses.find(w => w.id === id)
  return wh?.name || '-'
}

const getStatusClass = (status) => {
  const classes = {
    '待发货': 'bg-yellow-100 text-yellow-800',
    '已发货': 'bg-orange-100 text-orange-800',
    '运输中': 'bg-blue-100 text-blue-800',
    '已收货': 'bg-green-100 text-green-800',
    '已取消': 'bg-gray-100 text-gray-800',
  }
  return classes[status] || 'bg-gray-100 text-gray-800'
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

const updateStatus = async (id, status) => {
  if (!status) return
  if (confirm(`确认将调拨单状态更新为"${status}"吗？`)) {
    await transferStore.updateStatus(id, status)
  }
}

onMounted(async () => {
  await Promise.all([
    transferStore.fetchTransfers(),
    warehouseStore.fetchWarehouses(),
  ])
})
</script>
