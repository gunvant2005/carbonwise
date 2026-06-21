import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: true,
});

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const response = await axios.post(`${API_URL}/auth/refresh`, {}, {
          withCredentials: true,
        });

        // Tokens are set via cookies, just retry the original request
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed, logout user
        await api.post('/auth/logout', {}, { withCredentials: true });
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data: { name: string; email: string; password: string }) =>
    api.post('/auth/register', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

// User API
export const userAPI = {
  getProfile: () => api.get('/user/profile'),
  updateProfile: (data: { name?: string }) => api.put('/user/profile', data),
};

// Activities API
export const activitiesAPI = {
  create: (data: { type: string; subtype: string; value: number; unit: string }) =>
    api.post('/activities', data),
  getAll: (params?: { page?: number; size?: number; activity_type?: string }) =>
    api.get('/activities', { params }),
  getOne: (id: string) => api.get(`/activities/${id}`),
  delete: (id: string) => api.delete(`/activities/${id}`),
};

// Emissions API
export const emissionsAPI = {
  getSummary: () => api.get('/emissions/summary'),
  getTrends: (days?: number) => api.get('/emissions/trends', { params: { days } }),
  getBreakdown: () => api.get('/emissions/breakdown'),
};

// Recommendations API
export const recommendationsAPI = {
  getAll: () => api.get('/recommendations'),
  getBadges: () => api.get('/recommendations/badges'),
};

// Gamification API
export const gamificationAPI = {
  getStats: () => api.get('/gamification/stats'),
  checkIn: () => api.post('/gamification/check-in'),
};

export default api;
