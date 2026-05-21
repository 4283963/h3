import client from './client'

export const getTransfers = (params = {}) => client.get('/transfers', { params })
export const getTransfer = (id) => client.get(`/transfers/${id}`)
export const createTransfer = (data) => client.post('/transfers', data)
export const updateTransfer = (id, data) => client.put(`/transfers/${id}`, data)
export const updateTransferStatus = (id, status) => client.patch(`/transfers/${id}/status`, { status })
export const deleteTransfer = (id) => client.delete(`/transfers/${id}`)
