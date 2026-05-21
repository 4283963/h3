import client from './client'

export const getWarehouses = () => client.get('/warehouses')
export const getWarehouse = (id) => client.get(`/warehouses/${id}`)
export const createWarehouse = (data) => client.post('/warehouses', data)
export const updateWarehouse = (id, data) => client.put(`/warehouses/${id}`, data)
export const deleteWarehouse = (id) => client.delete(`/warehouses/${id}`)
export const getInventory = (id) => client.get(`/warehouses/${id}/inventory`)
export const getAllInventories = () => client.get('/warehouses/inventories')
