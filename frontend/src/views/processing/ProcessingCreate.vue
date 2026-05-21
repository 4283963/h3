<template>
  <div class="max-w-2xl mx-auto">
    <div class="card">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">录入加工记录</h3>
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">选择子石 *</label>
          <select v-model="form.stone_id" class="input-field" required>
            <option :value="null">请选择要加工的子石</option>
            <option v-for="stone in availableStones" :key="stone.id" :value="stone.id">
              {{ stone.code }} - {{ stone.name || '未命名' }} (当前: {{ stone.weight }} kg)
            </option>
          </select>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">雕刻师</label>
            <input v-model="form.operator" type="text" class="input-field" placeholder="雕刻师姓名" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">加工类型</label>
            <select v-model="form.processing_type" class="input-field">
              <option value="去皮">去皮</option>
              <option value="粗磨">粗磨</option>
              <option value="细磨">细磨</option>
              <option value="抛光">抛光</option>
              <option value="雕刻">雕刻</option>
              <option value="其他">其他</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">预期成品类型 *</label>
          <select v-model="form.target_type" class="input-field" required>
            <option value="">请选择成品类型</option>
            <option value="戒面">戒面</option>
            <option value="手镯">手镯</option>
            <option value="挂件">挂件</option>
            <option value="珠子">珠子</option>
            <option value="雕件">雕件</option>
            <option value="原石">原石</option>
            <option value="其他">其他</option>
          </select>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">加工前重量 (kg) *</label>
            <input
              v-model.number="form.weight_before"
              type="number"
              step="0.01"
              min="0.01"
              class="input-field"
              :value="selectedStone ? selectedStone.weight : ''"
              @input="updateWeightBefore"
              required
            />
            <p v-if="selectedStone" class="text-xs text-gray-500 mt-1">子石当前重量: {{ selectedStone.weight }} kg</p>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">加工后重量 (kg) *</label>
            <input
              v-model.number="form.weight_after"
              type="number"
              step="0.01"
              min="0.01"
              class="input-field"
              placeholder="加工后的重量"
              required
            />
          </div>
        </div>

        <div v-if="form.weight_before && form.weight_after" class="p-4 bg-gray-50 rounded-lg">
          <div class="grid grid-cols-3 gap-4 text-center">
            <div>
              <p class="text-sm text-gray-500">损耗重量</p>
              <p class="text-lg font-semibold text-red-600">
                {{ (form.weight_before - form.weight_after).toFixed(2) }} kg
              </p>
            </div>
            <div>
              <p class="text-sm text-gray-500">损耗率</p>
              <p
                class="text-lg font-semibold"
                :class="lossRate >= 0.6 ? 'text-red-600' : lossRate >= 0.4 ? 'text-yellow-600' : 'text-green-600'"
              >
                {{ (lossRate * 100).toFixed(1) }}%
              </p>
            </div>
            <div>
              <p class="text-sm text-gray-500">状态</p>
              <p class="text-lg font-semibold" :class="lossRate >= 0.6 ? 'text-red-600' : 'text-green-600'">
                {{ lossRate >= 0.6 ? '⚠️ 高损耗' : lossRate >= 0.4 ? '⚡ 中损耗' : '✅ 正常' }}
              </p>
            </div>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">备注</label>
          <textarea v-model="form.remarks" rows="3" class="input-field" placeholder="加工过程中的备注信息"></textarea>
        </div>

        <div v-if="lossRate >= 0.6" class="p-4 bg-red-50 border border-red-200 rounded-lg">
          <div class="flex items-start gap-3">
            <AlertTriangle class="w-5 h-5 text-red-600 mt-0.5" />
            <div>
              <p class="font-medium text-red-800">高损耗预警</p>
              <p class="text-sm text-red-700">本次损耗率超过 60%，系统将自动记录并推送预警消息。请确认数据是否正确。</p>
            </div>
          </div>
        </div>

        <div class="flex items-center gap-4 pt-4">
          <button type="submit" class="btn-primary" :disabled="!canSubmit">
            提交加工记录
          </button>
          <router-link to="/processing" class="btn-secondary">取消</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useProcessingStore } from '../../stores/processing'
import { useStoneStore } from '../../stores/stones'
import { AlertTriangle } from 'lucide-vue-next'

const router = useRouter()
const processingStore = useProcessingStore()
const stoneStore = useStoneStore()

const form = reactive({
  stone_id: null,
  operator: '',
  processing_type: '去皮',
  target_type: '',
  weight_before: null,
  weight_after: null,
  remarks: '',
})

const availableStones = computed(() => {
  return stoneStore.stones.filter(s =>
    s.type === '子石' &&
    s.status !== '已售出' &&
    s.status !== '已报废'
  )
})

const selectedStone = computed(() => {
  if (!form.stone_id) return null
  return stoneStore.stones.find(s => s.id === form.stone_id)
})

const lossRate = computed(() => {
  if (!form.weight_before || !form.weight_after) return 0
  if (form.weight_after >= form.weight_before) return 0
  return (form.weight_before - form.weight_after) / form.weight_before
})

const canSubmit = computed(() => {
  return form.stone_id &&
    form.target_type &&
    form.weight_before > 0 &&
    form.weight_after > 0 &&
    form.weight_after < form.weight_before
})

const updateWeightBefore = (e) => {
  form.weight_before = parseFloat(e.target.value)
}

const handleSubmit = async () => {
  if (!canSubmit.value) return

  try {
    const data = { ...form }
    if (data.operator === '') delete data.operator
    if (data.remarks === '') delete data.remarks

    await processingStore.createRecord(data)
    router.push('/processing')
  } catch (e) {
    console.error(e)
  }
}

onMounted(async () => {
  await stoneStore.fetchStones()
})
</script>
