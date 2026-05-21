import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/stones'

export const useStoneStore = defineStore('stones', () => {
  const stones = ref([])
  const familyTrees = ref([])
  const currentStone = ref(null)
  const loading = ref(false)

  const fetchStones = async (params = {}) => {
    loading.value = true
    try {
      stones.value = await api.getStones(params)
    } finally {
      loading.value = false
    }
  }

  const fetchFamilyTrees = async () => {
    loading.value = true
    try {
      familyTrees.value = await api.getAllFamilyTrees()
    } finally {
      loading.value = false
    }
  }

  const fetchStone = async (id) => {
    loading.value = true
    try {
      currentStone.value = await api.getStone(id)
    } finally {
      loading.value = false
    }
  }

  const createStone = async (data) => {
    const stone = await api.createStone(data)
    stones.value.unshift(stone)
    return stone
  }

  const updateStone = async (id, data) => {
    const updated = await api.updateStone(id, data)
    const index = stones.value.findIndex(s => s.id === id)
    if (index !== -1) {
      stones.value[index] = updated
    }
    return updated
  }

  const deleteStone = async (id) => {
    await api.deleteStone(id)
    stones.value = stones.value.filter(s => s.id !== id)
  }

  const sliceStone = async (id, data) => {
    const children = await api.sliceStone(id, data)
    await fetchFamilyTrees()
    return children
  }

  return {
    stones,
    familyTrees,
    currentStone,
    loading,
    fetchStones,
    fetchFamilyTrees,
    fetchStone,
    createStone,
    updateStone,
    deleteStone,
    sliceStone,
  }
})
