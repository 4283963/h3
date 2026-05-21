<template>
  <div class="space-y-6">
    <div class="card">
      <h3 class="font-semibold text-gray-800 mb-4">原石家族树</h3>
      <p class="text-sm text-gray-500 mb-6">展示所有主石及其切片子石的家族关系</p>

      <div v-if="loading" class="text-center py-12 text-gray-400">
        加载中...
      </div>

      <div v-else-if="safeFamilyTrees.length === 0" class="text-center py-12 text-gray-400">
        暂无原石数据
      </div>

      <div v-else class="space-y-6">
        <div
          v-for="root in safeFamilyTrees"
          :key="root.id"
          class="border border-gray-200 rounded-xl overflow-hidden"
        >
          <div class="bg-gradient-to-r from-jade-50 to-green-50 p-4 border-b border-gray-200">
            <div class="flex items-center gap-4">
              <div class="w-12 h-12 bg-jade-100 rounded-full flex items-center justify-center">
                <Gem class="w-6 h-6 text-jade-600" />
              </div>
              <div class="flex-1">
                <div class="flex items-center gap-3">
                  <router-link
                    :to="`/stones/${root.id}`"
                    class="font-semibold text-gray-800 hover:text-jade-600"
                  >
                    {{ root.code }}
                  </router-link>
                  <span class="badge bg-blue-100 text-blue-800">主石</span>
                  <span :class="getStatusClass(root.status)" class="badge">
                    {{ root.status }}
                  </span>
                </div>
                <p class="text-sm text-gray-500">
                  {{ root.name || '未命名' }} · {{ root.mine_field || '未知场口' }} · {{ root.weight }} kg
                </p>
              </div>
              <div class="text-right text-sm text-gray-500">
                <p>{{ getChildrenCount(root) }} 个子石</p>
              </div>
            </div>
          </div>

          <div v-if="root.children && root.children.length > 0" class="p-4 bg-white">
            <div class="space-y-2">
              <StoneTreeNode
                v-for="child in root.children.slice(0, 50)"
                :key="child.id"
                :node="child"
                :max-depth="5"
                :is-root="false"
              />
            </div>
          </div>

          <div v-else class="p-8 text-center text-gray-400">
            <Scissors class="w-8 h-8 mx-auto mb-2 text-gray-300" />
            <p>尚未切片</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useStoneStore } from '../../stores/stones'
import { Gem, Scissors } from 'lucide-vue-next'
import StoneTreeNode from '../../components/StoneTreeNode.vue'

const stoneStore = useStoneStore()
const loading = ref(true)

const safeFamilyTrees = computed(() => {
  const trees = stoneStore.familyTrees
  if (!trees || !Array.isArray(trees)) {
    return []
  }
  return trees.slice(0, 100)
})

const getChildrenCount = (node) => {
  if (!node.children || !Array.isArray(node.children)) {
    return 0
  }
  return node.children.length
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
  loading.value = true
  try {
    await stoneStore.fetchFamilyTrees()
  } finally {
    loading.value = false
  }
})
</script>
