<template>
  <div class="max-w-3xl mx-auto">
    <div class="card">
      <h3 class="text-lg font-semibold text-gray-800 mb-6">录入原石信息</h3>
      <form @submit.prevent="handleSubmit" class="space-y-6">
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">原石编号 *</label>
            <input v-model="form.code" type="text" class="input-field" placeholder="如: MAIN-001" required />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">原石名称</label>
            <input v-model="form.name" type="text" class="input-field" placeholder="给原石起个名字" />
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">场口 *</label>
            <select v-model="form.mine_field" class="input-field" required>
              <option value="切莫">切莫</option>
              <option value="后江">后江</option>
              <option value="帕敢">帕敢</option>
              <option value="木那">木那</option>
              <option value="会卡">会卡</option>
              <option value="抹岗">抹岗</option>
              <option value="其他">其他</option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">重量 (kg) *</label>
            <input v-model.number="form.weight" type="number" step="0.01" min="0.01" class="input-field" required />
          </div>
        </div>

        <div class="grid grid-cols-3 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">长 (cm)</label>
            <input v-model.number="form.length" type="number" step="0.1" class="input-field" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">宽 (cm)</label>
            <input v-model.number="form.width" type="number" step="0.1" class="input-field" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">高 (cm)</label>
            <input v-model.number="form.height" type="number" step="0.1" class="input-field" />
          </div>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">皮壳颜色</label>
            <input v-model="form.skin_color" type="text" class="input-field" placeholder="如: 黑皮、黄皮、白皮" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">存放仓库</label>
            <select v-model="form.warehouse_id" class="input-field">
              <option :value="null">请选择仓库</option>
              <option v-for="wh in warehouses" :key="wh.id" :value="wh.id">{{ wh.name }}</option>
            </select>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">皮壳特征</label>
          <textarea v-model="form.skin_feature" rows="3" class="input-field" placeholder="描述皮壳的特征，如翻砂、蜡皮、松花、莽带等"></textarea>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">备注说明</label>
          <textarea v-model="form.description" rows="3" class="input-field" placeholder="其他备注信息"></textarea>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">图片 URL</label>
          <input v-model="form.image_url" type="text" class="input-field" placeholder="https://..." />
        </div>

        <div class="flex items-center gap-4 pt-4">
          <button type="submit" class="btn-primary">保存录入</button>
          <router-link to="/stones" class="btn-secondary">取消</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useStoneStore } from '../../stores/stones'
import { useWarehouseStore } from '../../stores/warehouses'

const router = useRouter()
const stoneStore = useStoneStore()
const warehouseStore = useWarehouseStore()

const warehouses = ref([])

const form = reactive({
  code: '',
  name: '',
  mine_field: '切莫',
  weight: null,
  length: null,
  width: null,
  height: null,
  skin_color: '',
  skin_feature: '',
  description: '',
  image_url: '',
  warehouse_id: null,
})

const handleSubmit = async () => {
  const data = { ...form }
  if (data.warehouse_id === null) delete data.warehouse_id
  await stoneStore.createStone(data)
  router.push('/stones')
}

onMounted(async () => {
  warehouses.value = await warehouseStore.fetchWarehouses()
})
</script>
