<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <select v-model="filters.stone_id" class="input-field w-60">
          <option :value="null">全部原石</option>
          <option v-for="stone in sliceStones" :key="stone.id" :value="stone.id">
            {{ stone.code }} - {{ stone.name || '未命名' }}
          </option>
        </select>
      </div>
      <router-link to="/processing/create" class="btn-primary flex items-center gap-2">
        <Plus class="w-4 h-4" />
        录入加工记录
      </router-link>
    </div>

    <div class="card">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-100">
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">原石编号</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">雕刻师</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">加工类型</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">成品类型</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">加工前</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">加工后</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">损耗</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">损耗率</th>
            <th class="text-left py-3 px-4 text-sm font-medium text-gray-500">时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="record in records" :key="record.id" class="border-b border-gray-50 hover:bg-gray-50">
            <td class="py-3 px-4">
              <router-link :to="`/stones/${record.stone_id}`" class="font-mono text-sm font-medium text-jade-700 hover:underline">
                {{ getStoneCode(record.stone_id) }}
              </router-link>
            </td>
            <td class="py-3 px-4 text-sm text-gray-800">{{ record.operator || '-' }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ record.processing_type || '-' }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ record.target_type || '-' }}</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ record.weight_before }} kg</td>
            <td class="py-3 px-4 text-sm text-gray-600">{{ record.weight_after }} kg</td>
            <td class="py-3 px-4 text-sm text-red-600">-{{ record.loss_weight.toFixed(2) }} kg</td>
            <td class="py-3 px-4">
              <span
                class="badge"
                :class="record.loss_rate >= 0.6 ? 'bg-red-100 text-red-800' : record.loss_rate >= 0.4 ? 'bg-yellow-100 text-yellow-800' : 'bg-green-100 text-green-800'"
              >
                {{ (record.loss_rate * 100).toFixed(1) }}%
              </span>
            </td>
            <td class="py-3 px-4 text-sm text-gray-500">{{ formatDate(record.created_at) }}</td>
          </tr>
          <tr v-if="records.length === 0">
            <td colspan="9" class="py-12 text-center text-gray-400">
              暂无加工记录
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useProcessingStore } from '../../stores/processing'
import { useStoneStore } from '../../stores/stones'
import { Plus } from 'lucide-vue-next'

const processingStore = useProcessingStore()
const stoneStore = useStoneStore()

const filters = ref({
  stone_id: null,
})

const records = computed(() => processingStore.records)
const sliceStones = computed(() => stoneStore.stones.filter(s => s.type === '子石' && s.status !== '已售出' && s.status !== '已报废'))

const getStoneCode = (id) => {
  const stone = stoneStore.stones.find(s => s.id === id)
  return stone?.code || `#${id}`
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

const loadRecords = async () => {
  const params = {}
  if (filters.value.stone_id) params.stone_id = filters.value.stone_id
  await processingStore.fetchRecords(params)
}

watch(filters, loadRecords, { deep: true })

onMounted(async () => {
  await stoneStore.fetchStones()
  await loadRecords()
})
</script>
