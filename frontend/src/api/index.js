import http from './http'

export const authApi = {
  login: (username, password) => {
    const form = new URLSearchParams()
    form.append('username', username)
    form.append('password', password)
    return http.post('/auth/login', form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
  },
  register: (data) => http.post('/auth/register', data),
  me: () => http.get('/auth/me'),
}

export const userApi = {
  list: (params) => http.get('/users/', { params }),
  create: (data) => http.post('/users/', data),
  update: (id, data) => http.put(`/users/${id}`, data),
  freeze: (id) => http.delete(`/users/${id}`),
  activate: (id) => http.post(`/users/${id}/activate`),
}

export const kbApi = {
  list: (params) => http.get('/kb/', { params }),
  create: (data) => http.post('/kb/', data),
  update: (id, data) => http.put(`/kb/${id}`, data),
  remove: (id) => http.delete(`/kb/${id}`),
}

export const ticketApi = {
  create: (data) => http.post('/tickets/', data),
  list: (params) => http.get('/tickets/', { params }),
  get: (id) => http.get(`/tickets/${id}`),
  reply: (id, data) => http.post(`/tickets/${id}/reply`, data),
  addToKb: (id) => http.post(`/tickets/${id}/add-to-kb`),
}

export const chatApi = {
  ask: (query) => http.post('/chat/', { query }),
}
