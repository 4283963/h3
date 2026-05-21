import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import StoneList from '../views/stones/StoneList.vue'
import StoneCreate from '../views/stones/StoneCreate.vue'
import StoneDetail from '../views/stones/StoneDetail.vue'
import FamilyTree from '../views/stones/FamilyTree.vue'
import WarehouseList from '../views/warehouses/WarehouseList.vue'
import TransferList from '../views/transfers/TransferList.vue'
import TransferCreate from '../views/transfers/TransferCreate.vue'
import ProcessingList from '../views/processing/ProcessingList.vue'
import ProcessingCreate from '../views/processing/ProcessingCreate.vue'
import CostDashboard from '../views/dashboard/CostDashboard.vue'

const routes = [
  { path: '/', name: 'Dashboard', component: Dashboard },
  { path: '/stones', name: 'StoneList', component: StoneList },
  { path: '/stones/create', name: 'StoneCreate', component: StoneCreate },
  { path: '/stones/:id', name: 'StoneDetail', component: StoneDetail },
  { path: '/family-tree', name: 'FamilyTree', component: FamilyTree },
  { path: '/warehouses', name: 'WarehouseList', component: WarehouseList },
  { path: '/transfers', name: 'TransferList', component: TransferList },
  { path: '/transfers/create', name: 'TransferCreate', component: TransferCreate },
  { path: '/processing', name: 'ProcessingList', component: ProcessingList },
  { path: '/processing/create', name: 'ProcessingCreate', component: ProcessingCreate },
  { path: '/cost-dashboard', name: 'CostDashboard', component: CostDashboard },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
