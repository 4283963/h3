import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as api from '../api/dashboard'

export const useDashboardStore = defineStore('dashboard', () => {
  const costData = ref(null)
  const alerts = ref([])
  const loading = ref(false)

  const fetchCostDashboard = async () => {
    loading.value = true
    try {
      costData.value = await api.getCostDashboard()
    } finally {
      loading.value = false
    }
  }

  const fetchAlerts = async (params = {}) => {
    try {
      alerts.value = await api.getAlerts(params)
    } catch (e) {
      console.error(e)
    }
  }

  const markAlertRead = async (id) => {
    await api.markAlertRead(id)
    const alert = alerts.value.find(a => a.id === id)
    if (alert) alert.is_read = true
  }

  const markAllRead = async () => {
    await api.markAllAlertsRead()
    alerts.value = alerts.value.map(a => ({ ...a, is_read: true }))
  }

  return {
    costData,
    alerts,
    loading,
    fetchCostDashboard,
    fetchAlerts,
    markAlertRead,
    markAllRead,
  }
})
