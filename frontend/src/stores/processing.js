import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/processing'

export const useProcessingStore = defineStore('processing', () => {
  const records = ref([])
  const loading = ref(false)

  const fetchRecords = async (params = {}) => {
    loading.value = true
    try {
      records.value = await api.getProcessingRecords(params)
    } finally {
      loading.value = false
    }
  }

  const createRecord = async (data) => {
    return await api.createProcessingRecord(data)
  }

  const updateStone = async (id, data) => {
    return await api.updateStoneProcessing(id, data)
  }

  const markFinished = async (id) => {
    return await api.markStoneFinished(id)
  }

  return {
    records,
    loading,
    fetchRecords,
    createRecord,
    updateStone,
    markFinished,
  }
})
