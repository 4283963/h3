import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/transfers'

export const useTransferStore = defineStore('transfers', () => {
  const transfers = ref([])
  const loading = ref(false)

  const fetchTransfers = async (params = {}) => {
    loading.value = true
    try {
      transfers.value = await api.getTransfers(params)
    } finally {
      loading.value = false
    }
  }

  const createTransfer = async (data) => {
    const transfer = await api.createTransfer(data)
    transfers.value.unshift(transfer)
    return transfer
  }

  const updateStatus = async (id, status) => {
    const updated = await api.updateTransferStatus(id, status)
    const index = transfers.value.findIndex(t => t.id === id)
    if (index !== -1) {
      transfers.value[index] = updated
    }
    return updated
  }

  const deleteTransfer = async (id) => {
    await api.deleteTransfer(id)
    transfers.value = transfers.value.filter(t => t.id !== id)
  }

  return {
    transfers,
    loading,
    fetchTransfers,
    createTransfer,
    updateStatus,
    deleteTransfer,
  }
})
