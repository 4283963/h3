<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-4">
        <h2 class="text-xl font-semibold text-gray-800">成本控制看板</h2>
        <button @click="loadData" class="btn-secondary flex items-center gap-2 text-sm">
          <RefreshCw class="w-4 h-4" :class="{ 'animate-spin': loading }" />
          刷新
        </button>
      </div>
      <div class="flex items-center gap-3">
        <div v-if="unreadAlerts > 0" class="relative">
          <button @click="showAlertPanel = !showAlertPanel" class="relative p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors">
            <Bell class="w-5 h-5" />
            <span class="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs rounded-full flex items-center justify-center">
              {{ unreadAlerts }}
            </span>
          </button>

          <div
            v-if="showAlertPanel"
            class="absolute right-0 top-12 w-96 bg-white rounded-xl shadow-xl border border-gray-200 z-50 max-h-96 overflow-y-auto"
          >
            <div class="p-4 border-b border-gray-100 flex items-center justify-between">
              <h4 class="font-semibold text-gray-800">预警消息</h4>
              <button @click="handleMarkAllRead" class="text-sm text-jade-600 hover:text-jade-700">
                全部已读
              </button>
            </div>
            <div v-if="alerts.length === 0" class="p-8 text-center text-gray-400">
              暂无预警消息
            </div>
            <div v-else class="divide-y divide-gray-50">
              <div
                v-for="alert in alerts.slice(0, 20)"
                :key="alert.id"
                class="p-4 hover:bg-gray-50 cursor-pointer"
                :class="{ 'bg-red-50': !alert.is_read }"
                @click="handleMarkRead(alert.id)"
              >
                <div class="flex items-start gap-3">
                  <div
                    class="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
                    :class="alert.type === '高损耗预警' ? 'bg-red-100' : 'bg-yellow-100'"
                  >
                    <AlertTriangle
                      class="w-4 h-4"
                      :class="alert.type === '高损耗预警' ? 'text-red-600' : 'text-yellow-600'"
                    />
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-gray-800">{{ alert.title }}</p>
                    <p class="text-xs text-gray-500 mt-1">{{ alert.message }}</p>
                    <p class="text-xs text-gray-400 mt-1">{{ formatDate(alert.created_at) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center py-12 text-gray-400">
      加载中...
    </div>

    <div v-else-if="costData" class="space-y-6">
      <div class="grid grid-cols-4 gap-6">
        <div class="card">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">原始估值</p>
              <p class="text-2xl font-bold text-gray-800 mt-1">¥{{ formatMoney(costData.total_original_value) }}</p>
            </div>
            <div class="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
              <TrendingUp class="w-6 h-6 text-blue-600" />
            </div>
          </div>
        </div>

        <div class="card">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">当前估值</p>
              <p class="text-2xl font-bold text-gray-800 mt-1">¥{{ formatMoney(costData.total_current_value) }}</p>
            </div>
            <div class="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
              <Wallet class="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>

        <div class="card">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">损耗金额</p>
              <p class="text-2xl font-bold text-red-600 mt-1">-¥{{ formatMoney(costData.total_loss_amount) }}</p>
            </div>
            <div class="w-12 h-12 bg-red-100 rounded-full flex items-center justify-center">
              <TrendingDown class="w-6 h-6 text-red-600" />
            </div>
          </div>
        </div>

        <div class="card">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm text-gray-500">整体损耗率</p>
              <p
                class="text-2xl font-bold mt-1"
                :class="costData.overall_loss_rate >= 0.4 ? 'text-red-600' : costData.overall_loss_rate >= 0.2 ? 'text-yellow-600' : 'text-green-600'"
              >
                {{ (costData.overall_loss_rate * 100).toFixed(1) }}%
              </p>
            </div>
            <div
              class="w-12 h-12 rounded-full flex items-center justify-center"
              :class="costData.overall_loss_rate >= 0.4 ? 'bg-red-100' : costData.overall_loss_rate >= 0.2 ? 'bg-yellow-100' : 'bg-green-100'"
            >
              <Percent
                class="w-6 h-6"
                :class="costData.overall_loss_rate >= 0.4 ? 'text-red-600' : costData.overall_loss_rate >= 0.2 ? 'text-yellow-600' : 'text-green-600'"
              />
            </div>
          </div>
        </div>
      </div>

      <div class="grid grid-cols-3 gap-6">
        <div
          v-for="wh in costData.warehouse_valuations"
          :key="wh.warehouse_id"
          class="card"
        >
          <div class="flex items-center justify-between mb-4">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 bg-jade-100 rounded-lg flex items-center justify-center">
                <Warehouse class="w-5 h-5 text-jade-600" />
              </div>
              <div>
                <h3 class="font-semibold text-gray-800">{{ wh.warehouse_name }}</h3>
                <p class="text-xs text-gray-500">{{ wh.total_stones }} 件 · {{ wh.total_weight.toFixed(2) }} kg</p>
              </div>
            </div>
            <div class="text-right">
              <p class="text-xs text-gray-500">加工中</p>
              <p class="font-semibold text-jade-600">{{ wh.processing_count }} 件</p>
            </div>
          </div>

          <div class="space-y-3">
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">原始估值</span>
              <span class="font-medium text-gray-800">¥{{ formatMoney(wh.original_value) }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">当前估值</span>
              <span class="font-medium text-gray-800">¥{{ formatMoney(wh.current_value) }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">损耗金额</span>
              <span class="font-medium text-red-600">-¥{{ formatMoney(wh.loss_amount) }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">损耗率</span>
              <span
                class="font-medium"
                :class="wh.loss_rate >= 0.4 ? 'text-red-600' : wh.loss_rate >= 0.2 ? 'text-yellow-600' : 'text-green-600'"
              >
                {{ (wh.loss_rate * 100).toFixed(1) }}%
              </span>
            </div>

            <div class="pt-2">
              <div class="h-2 bg-gray-100 rounded-full overflow-hidden">
                <div
                  class="h-full rounded-full transition-all"
                  :class="wh.loss_rate >= 0.4 ? 'bg-red-500' : wh.loss_rate >= 0.2 ? 'bg-yellow-500' : 'bg-green-500'"
                  :style="{ width: `${Math.min(wh.loss_rate * 100, 100)}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <h3 class="font-semibold text-gray-800 mb-4">高损耗预警原石 ({{ costData.high_loss_count }})</h3>
        <p v-if="costData.high_loss_count === 0" class="text-sm text-gray-400 text-center py-4">
          暂无高损耗原石
        </p>
        <p v-else class="text-sm text-red-600">
          共有 {{ costData.high_loss_count }} 件原石损耗率超过 60%，请查看预警消息详情。
        </p>
      </div>

      <div class="text-sm text-gray-400 text-center">
        数据更新时间: {{ formatDate(costData.last_updated) }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useDashboardStore } from '../../stores/dashboard'
import {
  RefreshCw,
  Bell,
  AlertTriangle,
  TrendingUp,
  TrendingDown,
  Wallet,
  Percent,
  Warehouse,
} from 'lucide-vue-next'

const dashboardStore = useDashboardStore()

const loading = ref(false)
const showAlertPanel = ref(false)

const costData = computed(() => dashboardStore.costData)
const alerts = computed(() => dashboardStore.alerts)
const unreadAlerts = computed(() => alerts.value.filter(a => !a.is_read).length)

const formatMoney = (value) => {
  if (!value) return '0'
  return value.toLocaleString('zh-CN', { maximumFractionDigits: 2 })
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

const loadData = async () => {
  loading.value = true
  try {
    await Promise.all([
      dashboardStore.fetchCostDashboard(),
      dashboardStore.fetchAlerts({ unread_only: false }),
    ])
  } finally {
    loading.value = false
  }
}

const handleMarkRead = async (id) => {
  await dashboardStore.markAlertRead(id)
}

const handleMarkAllRead = async () => {
  await dashboardStore.markAllRead()
}

onMounted(loadData)
</script>
