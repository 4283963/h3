import client from './client'

export const getProcessingRecords = (params = {}) => client.get('/processing/records', { params })
export const getProcessingRecord = (id) => client.get(`/processing/records/${id}`)
export const createProcessingRecord = (data) => client.post('/processing/records', data)
export const updateStoneProcessing = (id, data) => client.patch(`/processing/stones/${id}/process`, data)
export const markStoneFinished = (id) => client.patch(`/processing/stones/${id}/finish`)
