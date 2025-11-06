import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// API functions
export const documentAPI = {
  upload: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  list: async (skip = 0, limit = 50) => {
    const response = await api.get('/documents/', { params: { skip, limit } })
    return response.data
  },

  get: async (id: number) => {
    const response = await api.get(`/documents/${id}`)
    return response.data
  },

  getCommunication: async (id: number) => {
    const response = await api.get(`/documents/${id}/communication`)
    return response.data
  },
}

export const communicationAPI = {
  list: async (params?: {
    skip?: number
    limit?: number
    sentiment?: string
    requires_attention?: boolean
    contains_grievance?: boolean
  }) => {
    const response = await api.get('/communications/', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await api.get(`/communications/${id}`)
    return response.data
  },

  search: async (query: string) => {
    const response = await api.get('/communications/search/', { params: { q: query } })
    return response.data
  },

  listIssues: async (params?: { category?: string; status?: string; skip?: number; limit?: number }) => {
    const response = await api.get('/communications/issues/', { params })
    return response.data
  },

  listCommitments: async (params?: { status?: string; overdue?: boolean; skip?: number; limit?: number }) => {
    const response = await api.get('/communications/commitments/', { params })
    return response.data
  },

  updateCommitmentStatus: async (id: number, status: string, notes?: string) => {
    const response = await api.patch(`/communications/commitments/${id}/status`, { status, notes })
    return response.data
  },

  listActionItems: async (params?: { assignee?: string; status?: string; skip?: number; limit?: number }) => {
    const response = await api.get('/communications/action-items/', { params })
    return response.data
  },

  updateActionItemStatus: async (id: number, status: string, notes?: string) => {
    const response = await api.patch(`/communications/action-items/${id}/status`, { status, notes })
    return response.data
  },
}

export const stakeholderAPI = {
  list: async (params?: { stakeholder_type?: string; location?: string; skip?: number; limit?: number }) => {
    const response = await api.get('/stakeholders/', { params })
    return response.data
  },

  get: async (id: number) => {
    const response = await api.get(`/stakeholders/${id}`)
    return response.data
  },

  getStats: async () => {
    const response = await api.get('/stakeholders/stats')
    return response.data
  },

  getCommunications: async (id: number, skip = 0, limit = 50) => {
    const response = await api.get(`/stakeholders/${id}/communications`, { params: { skip, limit } })
    return response.data
  },
}

export default api
