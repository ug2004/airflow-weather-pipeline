import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const weatherAPI = {
  getLatestWeather: () => api.get('/weather/latest'),
  getCityWeather: (city, days = 7) => api.get(`/weather/city/${city}?days=${days}`),
  getCities: () => api.get('/weather/cities'),
  getCityComparison: (days = 7) => api.get(`/weather/comparison?days=${days}`),
};

export const statsAPI = {
  getDashboardStats: () => api.get('/stats/dashboard'),
  getTemperatureTrends: (city = null, days = 7) => {
    const params = city ? `?city=${city}&days=${days}` : `?days=${days}`;
    return api.get(`/stats/trends${params}`);
  },
};

export default api;
