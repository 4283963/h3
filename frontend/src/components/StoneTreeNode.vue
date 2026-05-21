<template>
  <div class="stone-tree-node">
    <div
      class="flex items-center gap-4 p-3 bg-gray-50 rounded-lg hover:bg-jade-50 transition-colors"
      :class="{ 'bg-jade-50': isRoot }"
    >
      <div
        class="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
        :class="node.type === '主石' ? 'bg-blue-100' : 'bg-purple-100'"
      >
        <span v-if="!isRoot" class="text-xs font-bold" :class="node.type === '主石' ? 'text-blue-600' : 'text-purple-600'">
          {{ node.slice_order || '?' }}
        </span>
        <Gem v-else class="w-4 h-4" :class="node.type === '主石' ? 'text-blue-600' : 'text-purple-600'" />
      </div>
      <div class="flex-1 min-w-0">
        <div class="flex items-center gap-3">
          <router-link
            :to="`/stones/${node.id}`"
            class="font-medium text-gray-800 hover:text-jade-600 truncate"
          >
            {{ node.code }}
          </router-link>
          <span
            class="badge flex-shrink-0"
            :class="node.type === '主石' ? 'bg-blue-100 text-blue-800' : 'bg-purple-100 text-purple-800'"
          >
            {{ node.type }}
          </span>
          <span :class="getStatusClass(node.status)" class="badge flex-shrink-0">
            {{ node.status }}
          </span>
        </div>
        <p class="text-sm text-gray-500 truncate">{{ node.name || '未命名' }} · {{ node.weight }} kg</p>
      </div>
      <div class="flex items-center gap-2 text-sm text-gray-400 flex-shrink-0">
        <Scale class="w-4 h-4" />
        {{ node.weight }} kg
      </div>
    </div>

    <div
      v-if="safeChildren && safeChildren.length > 0 && maxDepth > 0"
      class="ml-8 mt-2 space-y-2 border-l-2 border-jade-200 pl-4"
    >
      <StoneTreeNode
        v-for="child in safeChildren"
        :key="child.id"
        :node="child"
        :max-depth="maxDepth - 1"
        :is-root="false"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { Gem, Scale } from 'lucide-vue-next'

const props = defineProps({
  node: {
    type: Object,
    required: true
  },
  maxDepth: {
    type: Number,
    default: 5
  },
  isRoot: {
    type: Boolean,
    default: false
  }
})

const safeChildren = computed(() => {
  if (!props.node.children || !Array.isArray(props.node.children)) {
    return []
  }
  return props.node.children.slice(0, 50)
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
</script>
