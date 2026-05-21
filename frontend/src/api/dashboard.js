import client from './client'

export const getCostDashboard = () => client.get('/dashboard/cost')
export const getAlerts = (params = {}) => client.get('/dashboard/alerts', { params })
export const markAlertRead = (id) => client.patch(`/dashboard/alerts/${id}/read`)
export const markAllAlertsRead = () => client.post('/dashboard/alerts/read-all')
