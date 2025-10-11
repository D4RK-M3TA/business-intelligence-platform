import axios from 'axios';
import { toast } from 'react-hot-toast';

// Create axios instance
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000/api/v1',
  timeout: 10000, // Reduced timeout for faster debugging
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    // Get token from localStorage
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    
    // Add CSRF token for Django
    const csrfToken = getCookie('csrftoken');
    if (csrfToken) {
      config.headers['X-CSRFToken'] = csrfToken;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    const { response } = error;
    
    if (response) {
      const { status, data } = response;
      
      switch (status) {
        case 400:
          // Handle authentication errors gracefully
          if (data.error === 'Invalid credentials') {
            // Don't show toast for login failures - let the component handle it
            return Promise.reject(error);
          }
          // Handle 2FA required response
          if (data.error === 'Two-factor authentication required') {
            return Promise.reject(error);
          }
          // Handle other 400 errors
          toast.error(data.message || data.error || 'Bad request');
          break;
          
        case 401:
          // Handle 2FA required response
          if (data.error === 'Two-factor authentication required') {
            // Don't show toast for 2FA required - let the component handle it
            return Promise.reject(error);
          }
          // Unauthorized - clear token and redirect to login
          localStorage.removeItem('token');
          if (window.location.pathname !== '/login') {
            window.location.href = '/login';
          }
          toast.error('Session expired. Please login again.');
          break;
          
        case 403:
          toast.error('Access denied. You do not have permission to perform this action.');
          break;
          
        case 404:
          toast.error('Resource not found.');
          break;
          
        case 422:
          // Validation errors
          if (data.errors) {
            Object.values(data.errors).forEach(errorArray => {
              if (Array.isArray(errorArray)) {
                errorArray.forEach(errorMsg => toast.error(errorMsg));
              } else {
                toast.error(errorArray);
              }
            });
          } else {
            toast.error(data.message || 'Validation error occurred.');
          }
          break;
          
        case 429:
          toast.error('Too many requests. Please try again later.');
          break;
          
        case 500:
          toast.error('Internal server error. Please try again later.');
          break;
          
        default:
          toast.error(data.message || 'An unexpected error occurred.');
      }
    } else if (error.request) {
      // Network error
      toast.error('Network error. Please check your connection.');
    } else {
      // Other error
      toast.error('An unexpected error occurred.');
    }
    
    return Promise.reject(error);
  }
);

// API endpoints
export const endpoints = {
  // Authentication
  auth: {
    login: '/auth/auth/login/',
    logout: '/auth/auth/logout/',
    profile: '/auth/profile/',
    changePassword: '/auth/auth/password/change/',
    setup2FA: '/auth/2fa/setup/',
    confirm2FA: '/auth/2fa/confirm/',
    disable2FA: '/auth/2fa/disable/',
    send2FACode: '/auth/2fa/send-code/',
    verify2FACode: '/auth/2fa/verify-code/',
  },
  
  // Users and Roles
  users: '/auth/users/',
  roles: '/auth/roles/',
  userActivity: '/auth/audit/activity/',
  userSessions: '/auth/sessions/',
  
  // Dashboard
  dashboards: '/dashboard/dashboards/',
  widgets: '/dashboard/widgets/',
  kpis: '/dashboard/kpis/',
  
  // Data Ingestion
  dataSources: '/data/sources/',
  uploads: '/data/uploads/',
  validation: '/data/validation/',
  projectData: '/data/projects/',
  salesData: '/data/sales/',
  weighbridgeData: '/data/weighbridge/',
  crushStatus: '/data/crush-status/',
  
  // ML Models
  models: '/ml/models/',
  predictions: '/ml/predictions/',
  projectPrediction: '/ml/predict/project/',
  salesForecast: '/ml/forecast/sales/',
  anomalies: '/ml/anomalies/',
  whatIfAnalysis: '/ml/what-if/',
  costOptimization: '/ml/cost-optimization/',
  modelPerformance: '/ml/performance/',
  modelRetrain: '/ml/retrain/',
  
  // Alerts
  alerts: '/alerts/alerts/',
  alertInstances: '/alerts/instances/',
  activeAlerts: '/alerts/active/',
  
  // Reports
  reports: '/reports/reports/',
  reportInstances: '/reports/instances/',
  scheduledReports: '/reports/scheduled/',
  
  // Chat
  chat: {
    chat: '/chatbot/chat/',
    stream: '/chatbot/chat/stream/',
    sessions: '/chatbot/sessions/',
    messages: '/chatbot/messages/',
    suggestions: '/chatbot/suggestions/',
    export: '/chatbot/export/',
  },
};

// Helper functions
export const buildUrl = (endpoint, params = {}) => {
  let url = endpoint;
  
  // Replace path parameters
  Object.keys(params).forEach(key => {
    if (url.includes(`:${key}`)) {
      url = url.replace(`:${key}`, params[key]);
      delete params[key];
    }
  });
  
  // Add query parameters
  const queryParams = new URLSearchParams();
  Object.keys(params).forEach(key => {
    if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
      queryParams.append(key, params[key]);
    }
  });
  
  const queryString = queryParams.toString();
  if (queryString) {
    url += `?${queryString}`;
  }
  
  return url;
};

export const uploadFile = async (endpoint, file, onProgress = null) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const config = {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  };
  
  if (onProgress) {
    config.onUploadProgress = (progressEvent) => {
      const percentCompleted = Math.round(
        (progressEvent.loaded * 100) / progressEvent.total
      );
      onProgress(percentCompleted);
    };
  }
  
  return api.post(endpoint, formData, config);
};

export const downloadFile = async (endpoint, filename = null) => {
  const response = await api.get(endpoint, {
    responseType: 'blob',
  });
  
  // Create blob link to download
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  
  // Try to get filename from response headers
  const contentDisposition = response.headers['content-disposition'];
  if (contentDisposition && !filename) {
    const filenameMatch = contentDisposition.match(/filename="(.+)"/);
    if (filenameMatch) {
      filename = filenameMatch[1];
    }
  }
  
  link.setAttribute('download', filename || 'download');
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);
  
  return response;
};

export default api;

// Helper function to get CSRF cookie
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}