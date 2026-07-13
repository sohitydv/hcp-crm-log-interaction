import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

export const fetchInteractions = () => api.get('/api/interactions/')
export const fetchInteraction = (id) => api.get(`/api/interactions/${id}`)
export const createInteraction = (data) => api.post('/api/interactions/', data)
export const updateInteraction = (id, data) => api.put(`/api/interactions/${id}`, data)
export const deleteInteraction = (id) => api.delete(`/api/interactions/${id}`)
export const sendChatMessage = (message, interactionId = null) =>
  api.post('/api/chat/', { message, interaction_id: interactionId })
