<template>
  <div class="space-y-6" v-if="stone">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <router-link to="/stones" class="text-gray-400 hover:text-gray-600">
          <ArrowLeft class="w-5 h-5" />
        </router-link>
        <div>
          <h2 class="text-xl font-semibold text-gray-800">{{ stone.name || stone.code }}</h2>
          <p class="text-sm text-gray-500">{{ stone.code }}</p>
        </div>
        <span :class="getStatusClass(stone.status)" class="badge">
          {{ stone.status }}
        </span>
        <span :class="stone.type === '主石' ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'" class="badge">
          {{ stone.type }}
        </span>
      </div>
      <div class="flex items-center gap-3">
        <button v-if="canSlice" @click="showSliceModal = true" class="btn-primary flex items-center gap-2">
          <Scissors class="w-4 h-4" />
          确认切片
        </button>
        <button @click="handleDelete" class="btn-danger">删除</button>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-6">
      <div class="col-span-2 space-y-6">
        <div class="card">
          <h3 class="font-semibold text-gray-800 mb-4">基本信息</h3>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="text-sm text-gray-500">场口</label>
              <p class="text-gray-800">{{ stone.mine_field }}</p>
            </div>
            <div>
              <label class="text-sm text-gray-500">重量</label>
              <p class="text-gray-800">{{ stone.weight }} kg</p>
            </div>
            <div>
              <label class="text-sm text-gray-500">尺寸</label>
              <p class="text-gray-800">{{ stone.length || '-' }} x {{ stone.width || '-' }} x {{ stone.height || '-' }} cm</p>
            </div>
            <div>
              <label class="text-sm text-gray-500">当前仓库</label>
              <p class="text-gray-800">{{ getWarehouseName(stone.warehouse_id) }}</p>
            </div>
            <div>
              <label class="text-sm text-gray-500">皮壳颜色</label>
              <p class="text-gray-800">{{ stone.skin_color || '-' }}</p>
            </div>
            <div>
              <label class="text-sm text-gray-500">切片顺序</label>
              <p class="text-gray-800">{{ stone.slice_order ? `第 ${stone.slice_order} 片` : '-' }}</p>
            </div>
          </div>
        </div>

        <div class="card">
          <h3 class="font-semibold text-gray-800 mb-4">皮壳特征</h3>
          <p class="text-gray-600">{{ stone.skin_feature || '暂无描述' }}</p>
        </div>

        <div class="card">
          <h3 class="font-semibold text-gray-800 mb-4">备注说明</h3>
          <p class="text-gray-600">{{ stone.description || '暂无备注' }}</p>
        </div>

        <div v-if="stone.children && stone.children.length > 0" class="card">
          <h3 class="font-semibold text-gray-800 mb-4">子石列表</h3>
          <div class="space-y-3">
            <router-link
              v-for="child in stone.children"
              :key="child.id"
              :to="`/stones/${child.id}`"
              class="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
            >
              <div class="flex items-center gap-3">
                <div class="w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
                  <Gem class="w-4 h-4 text-purple-600" />
                </div>
                <div>
                  <p class="font-medium text-gray-800">{{ child.code }}</p>
                  <p class="text-sm text-gray-500">{{ child.name || '未命名' }}</p>
                </div>
              </div>
              <div class="text-right">
                <p class="text-gray-800">{{ child.weight }} kg</p>
                <span :class="getStatusClass(child.status)" class="badge">
                  {{ child.status }}
                </span>
              </div>
            </router-link>
          </div>
        </div>
      </div>

      <div class="space-y-6">
        <div class="card">
          <h3 class="font-semibold text-gray-800 mb-4">图片</h3>
          <div v-if="stone.image_url" class="aspect-square bg-gray-100 rounded-lg overflow-hidden">
            <img :src="stone.image_url" :alt="stone.name" class="w-full h-full object-cover" />
          </div>
          <div v-else class="aspect-square bg-gray-100 rounded-lg flex items-center justify-center">
            <ImageIcon class="w-12 h-12 text-gray-300" />
          </div>
        </div>

        <div v-if="stone.parent_id" class="card">
          <h3 class="font-semibold text-gray-800 mb-4">上级主石</h3>
          <router-link
            v-if="parentStone"
            :to="`/stones/${parentStone.id}`"
            class="flex items-center gap-3 p-3 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors"
          >
            <div class="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
              <Box class="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <p class="font-medium text-gray-800">{{ parentStone.code }}</p>
              <p class="text-sm text-gray-500">{{ parentStone.name || '未命名' }}</p>
            </div>
          </router-link>
        </div>

        <div class="card">
          <h3 class="font-semibold text-gray-800 mb-4">系统信息</h3>
          <div class="space-y-2 text-sm">
            <div class="flex justify-between">
              <span class="text-gray-500">创建时间</span>
              <span class="text-gray-800">{{ formatDate(stone.created_at) }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-gray-500">更新时间</span>
              <span class="text-gray-800">{{ formatDate(stone.updated_at) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showSliceModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl p-6 w-full max-w-2xl max-h-[80vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-lg font-semibold text-gray-800">开料切片</h3>
          <button @click="showSliceModal = false" class="text-gray-400 hover:text-gray-600">
            <X class="w-5 h-5" />
          </button>
        </div>

        <div class="mb-6 p-4 bg-yellow-50 rounded-lg">
          <div class="flex items-start gap-3">
            <AlertTriangle class="w-5 h-5 text-yellow-600 mt-0.5" />
            <div>
              <p class="font-medium text-yellow-800">重要提示</p>
              <p class="text-sm text-yellow-700">当前主石重量: <strong>{{ stone.weight }} kg</strong>。子石总重量不能超过主石重量。切片后主石状态将变为"已切片"，此操作不可撤销。</p>
            </div>
          </div>
        </div>

        <div class="space-y-4 mb-6">
          <div
            v-for="(child, index) in sliceForm.children"
            :key="index"
            class="p-4 bg-gray-50 rounded-lg space-y-3"
          >
            <div class="flex items-center justify-between">
              <h4 class="font-medium text-gray-700">子石 {{ index + 1 }}</h4>
              <button
                v-if="sliceForm.children.length > 1"
                @click="removeChild(index)"
                class="text-red-500 hover:text-red-600 text-sm"
              >
                移除
              </button>
            </div>
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label class="block text-sm text-gray-600 mb-1">重量 (kg) *</label>
                <input v-model.number="child.weight" type="number" step="0.01" min="0.01" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-gray-600 mb-1">预计编号</label>
                <p class="input-field bg-gray-100 text-gray-500">{{ stone.code }}-ST-{{ String(index + 1).padStart(2, '0') }}</p>
              </div>
            </div>
            <div class="grid grid-cols-3 gap-3">
              <div>
                <label class="block text-sm text-gray-600 mb-1">长 (cm)</label>
                <input v-model.number="child.length" type="number" step="0.1" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-gray-600 mb-1">宽 (cm)</label>
                <input v-model.number="child.width" type="number" step="0.1" class="input-field" />
              </div>
              <div>
                <label class="block text-sm text-gray-600 mb-1">高 (cm)</label>
                <input v-model.number="child.height" type="number" step="0.1" class="input-field" />
              </div>
            </div>
            <div>
              <label class="block text-sm text-gray-600 mb-1">备注</label>
              <textarea v-model="child.description" rows="2" class="input-field" placeholder="子石特征描述"></textarea>
            </div>
          </div>
        </div>

        <div class="flex items-center justify-between mb-6">
          <button @click="addChild" class="btn-secondary flex items-center gap-2">
            <Plus class="w-4 h-4" />
            添加子石
          </button>
          <div class="text-sm">
            <span :class="totalChildrenWeight > stone.weight ? 'text-red-600' : 'text-gray-600'">
              子石总重: {{ totalChildrenWeight.toFixed(2) }} kg
            </span>
            <span class="text-gray-400"> / {{ stone.weight }} kg</span>
          </div>
        </div>

        <div class="flex items-center gap-3 justify-end">
          <button @click="showSliceModal = false" class="btn-secondary">取消</button>
          <button @click="confirmSlice" class="btn-primary" :disabled="!canConfirmSlice">
            确认切片
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStoneStore } from '../../stores/stones'
import { useWarehouseStore } from '../../stores/warehouses'
import { ArrowLeft, Scissors, X, Plus, Gem, Box, AlertTriangle, Image as ImageIcon } from 'lucide-vue-next'

const route = useRoute()
const router = useRouter()
const stoneStore = useStoneStore()
const warehouseStore = useWarehouseStore()

const stone = ref(null)
const parentStone = ref(null)
const showSliceModal = ref(false)

const sliceForm = reactive({
  children: [{ weight: null, length: null, width: null, height: null, description: '' }]
})

const canSlice = computed(() => stone.value && stone.value.type === '主石' && stone.value.status === '在库')

const totalChildrenWeight = computed(() => {
  return sliceForm.children.reduce((sum, c) => sum + (c.weight || 0), 0)
})

const canConfirmSlice = computed(() => {
  if (!stone.value) return false
  const allWeightsValid = sliceForm.children.every(c => c.weight > 0)
  return allWeightsValid && totalChildrenWeight.value <= stone.value.weight && sliceForm.children.length > 0
})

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

const getWarehouseName = (id) => {
  const wh = warehouseStore.warehouses.find(w => w.id === id)
  return wh?.name || '-'
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

const addChild = () => {
  sliceForm.children.push({ weight: null, length: null, width: null, height: null, description: '' })
}

const removeChild = (index) => {
  sliceForm.children.splice(index, 1)
}

const confirmSlice = async () => {
  if (!canConfirmSlice.value) return

  const invalidIndex = sliceForm.children.findIndex(c => !c.weight || c.weight <= 0)
  if (invalidIndex !== -1) {
    alert(`第 ${invalidIndex + 1} 个子石的重量无效，请填写大于 0 的数值`)
    return
  }

  if (!stone.value.mine_field) {
    alert('主石场口数据缺失，无法进行切片操作')
    return
  }

  try {
    const children = sliceForm.children.map(c => ({
      weight: c.weight,
      length: c.length || undefined,
      width: c.width || undefined,
      height: c.height || undefined,
      description: c.description || undefined,
    }))
    await stoneStore.sliceStone(stone.value.id, { children })
    showSliceModal.value = false
    sliceForm.children = [{ weight: null, length: null, width: null, height: null, description: '' }]
    await loadStone()
  } catch (error) {
    console.error('切片失败:', error)
  }
}

const handleDelete = async () => {
  if (confirm('确定要删除该原石吗？')) {
    await stoneStore.deleteStone(stone.value.id)
    router.push('/stones')
  }
}

const loadStone = async () => {
  const id = parseInt(route.params.id)
  stone.value = await stoneStore.fetchStone(id)
  if (stone.value?.parent_id) {
    parentStone.value = await stoneStore.fetchStone(stone.value.parent_id)
  }
}

onMounted(async () => {
  await warehouseStore.fetchWarehouses()
  await loadStone()
})
</script>
