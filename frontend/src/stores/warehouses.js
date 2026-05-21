import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/warehouses'

export const useWarehouseStore = defineStore('warehouses', () => {
  const warehouses = ref([])
  const inventories = ref([])
  const loading = ref(false)

  const fetchWarehouses = async () => {
    loading.value = true
    try {
      warehouses.value = await api.getWarehouses()
    } finally {
      loading.value = false
    }
  }

  const fetchInventories = async () => {
    loading.value = true
    try {
      inventories.value = await api.getAllInventories()
    } finally {
      loading.value = false
    }
  }

  const createWarehouse = async (data) => {
    const wh = await api.createWarehouse(data)
    warehouses.value.push(wh)
    return wh
  }

  const updateWarehouse = async (id, data) => {
    const updated = await api.updateWarehouse(id, data)
    const index = warehouses.value.findIndex(w => w.id === id)
    if (index !== -1) {
      warehouses.value[index] = updated
    }
    return updated
  }

  const deleteWarehouse = async (id) => {
    await api.deleteWarehouse(id)
    warehouses.value = warehouses.value.filter(w => w.id !== id)
  }

  return {
    warehouses,
    inventories,
    loading,
    fetchWarehouses,
    fetchInventories,
    createWarehouse,
    updateWarehouse,
    deleteWarehouse,
  }
})
