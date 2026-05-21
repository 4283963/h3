<template>
  <div class="max-w-2xl mx-auto">
    <div class="card">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">新建调拨单</h3>
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">选择原石 *</label>
            <select v-model="form.stone_id" class="input-field" required>
              <option :value="null">请选择原石</option>
              <option v-for="stone in availableStones" :key="stone.id" :value="stone.id">
                {{ stone.code }} - {{ stone.name || '未命名' }} ({{ stone.weight }} kg)
              </option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">重量 (kg)</label>
            <input v-model.number="form.weight" type="number" step="0.01" class="input-field" />
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">调出仓库 *</label>
            <select v-model="form.from_warehouse_id" class="input-field" required>
              <option :value="null">请选择仓库</option>
              <option v-for="wh in warehouses" :key="wh.id" :value="wh.id">{{ wh.name }}</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">调入仓库 *</label>
            <select v-model="form.to_warehouse_id" class="input-field" required>
              <option :value="null">请选择仓库</option>
              <option v-for="wh in warehouses" :key="wh.id" :value="wh.id">{{ wh.name }}</option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">物流公司</label>
            <input v-model="form.shipper" type="text" class="input-field" placeholder="如: 顺丰物流" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">运单号</label>
            <input v-model="form.tracking_no" type="text" class="input-field" placeholder="物流单号" />
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">备注</label>
          <textarea v-model="form.remarks" rows="3" class="input-field" placeholder="调拨备注信息"></textarea>
        </div>

        <div class="flex items-center gap-4 pt-4">
          <button type="submit" class="btn-primary">创建调拨单</button>
          <router-link to="/transfers" class="btn-secondary">取消</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useTransferStore } from '../../stores/transfers'
import { useWarehouseStore } from '../../stores/warehouses'
import { useStoneStore } from '../../stores/stones'

const router = useRouter()
const transferStore = useTransferStore()
const warehouseStore = useWarehouseStore()
const stoneStore = useStoneStore()

const warehouses = ref([])
const availableStones = ref([])

const form = reactive({
  stone_id: null,
  from_warehouse_id: null,
  to_warehouse_id: null,
  weight: null,
  shipper: '',
  tracking_no: '',
  remarks: '',
})

const handleSubmit = async () => {
  if (form.from_warehouse_id === form.to_warehouse_id) {
    alert('调入调出仓库不能相同')
    return
  }
  const data = { ...form }
  if (!data.weight) delete data.weight
  await transferStore.createTransfer(data)
  router.push('/transfers')
}

onMounted(async () => {
  warehouses.value = await warehouseStore.fetchWarehouses()
  await stoneStore.fetchStones({ type: '主石' })
  await stoneStore.fetchStones()
  availableStones.value = stoneStore.stones.filter(s => s.status === '在库' && s.warehouse_id)
})
</script>
