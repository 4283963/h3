import client from './client'

export const getStones = (params = {}) => client.get('/stones', { params })
export const getStone = (id) => client.get(`/stones/${id}`)
export const createStone = (data) => client.post('/stones', data)
export const updateStone = (id, data) => client.put(`/stones/${id}`, data)
export const deleteStone = (id) => client.delete(`/stones/${id}`)
export const sliceStone = (id, data) => client.post(`/stones/${id}/slice`, data)
export const getFamilyTree = (id) => client.get(`/stones/${id}/family-tree`)
export const getAllFamilyTrees = () => client.get('/stones/family-trees')
