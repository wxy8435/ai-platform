import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  login: (username: string, password: string) =>
    api.post('/auth/login', { username, password }),
  register: (username: string, password: string, phone: string, email?: string, avatar?: string) =>
    api.post('/auth/register', { username, password, phone, email, avatar }),
  changePassword: (userId: number, oldPassword: string, newPassword: string) =>
    api.post('/auth/change-password', { old_password: oldPassword, new_password: newPassword }, { params: { user_id: userId } }),
};

export const userAPI = {
  list: (skip?: number, limit?: number) => api.get('/users', { params: { skip, limit } }),
  get: (id: number) => api.get(`/users/${id}`),
  getCurrentUser: () => api.get('/users/me'),
  create: (data: any) => api.post('/users', data),
  update: (id: number, data: any) => api.put(`/users/${id}`, data),
  delete: (id: number) => api.delete(`/users/${id}`),
};

export const providerAPI = {
  list: () => api.get('/providers'),
  get: (id: number) => api.get(`/providers/${id}`),
  create: (data: any) => api.post('/providers', data),
  update: (id: number, data: any) => api.put(`/providers/${id}`, data),
  delete: (id: number) => api.delete(`/providers/${id}`),
};

export const modelAPI = {
  listByProvider: (providerId: number) => api.get(`/models/provider/${providerId}`),
  create: (providerId: number, data: any) => api.post(`/models/provider/${providerId}`, data),
  update: (id: number, data: any) => api.put(`/models/${id}`, data),
  delete: (id: number) => api.delete(`/models/${id}`),
};

export const keyAPI = {
  list: () => api.get('/keys'),
  create: (data: any) => api.post('/keys', data),
  delete: (id: number) => api.delete(`/keys/${id}`),
};

export const usageAPI = {
  logs: (limit?: number, offset?: number, params?: any) => api.get('/usage/logs', { params: { limit, offset, ...params } }),
  summary: (params?: any) => api.get('/usage/summary', { params }),
  tokens: (params?: any) => api.get('/usage/tokens', { params }),
  userUsage: (userId: number, params?: any) => api.get(`/usage/user/${userId}`, { params }),
  apikeyUsage: (apiKeyId: number, params?: any) => api.get(`/usage/apikey/${apiKeyId}`, { params }),
};

export default api;
