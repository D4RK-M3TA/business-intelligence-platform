// Import all services
import authService from './authService';
import dashboardService from './dashboardService';
import dataService from './dataService';
import mlService from './mlService';
import reportsService from './reportsService';
import alertsService from './alertsService';
import chatService from './chatService';

// Export all services
export { default as api, endpoints, buildUrl, uploadFile, downloadFile } from './api';
export { default as authService } from './authService';
export { default as dashboardService } from './dashboardService';
export { default as dataService } from './dataService';
export { default as mlService } from './mlService';
export { default as reportsService } from './reportsService';
export { default as alertsService } from './alertsService';
export { default as chatService } from './chatService';

// Service factory for easy access
export const services = {
  auth: authService,
  dashboard: dashboardService,
  data: dataService,
  ml: mlService,
  reports: reportsService,
  alerts: alertsService,
  chat: chatService,
};

// Helper function to get service by name
export const getService = (serviceName) => {
  return services[serviceName];
};

// Common service utilities
export const serviceUtils = {
  // Format API errors for display
  formatError: (error) => {
    if (error.response && error.response.data) {
      const { data } = error.response;
      if (data.message) {
        return data.message;
      }
      if (data.errors) {
        return Object.values(data.errors).flat().join(', ');
      }
      if (data.detail) {
        return data.detail;
      }
    }
    return error.message || 'An unexpected error occurred';
  },

  // Handle pagination
  handlePagination: (response) => {
    return {
      data: response.results || response.data || response,
      pagination: {
        count: response.count || 0,
        next: response.next || null,
        previous: response.previous || null,
        page: response.page || 1,
        pageSize: response.page_size || 10,
        totalPages: response.total_pages || Math.ceil((response.count || 0) / (response.page_size || 10)),
      },
    };
  },

  // Format date for API
  formatDate: (date) => {
    if (!date) return null;
    if (typeof date === 'string') return date;
    return date.toISOString();
  },

  // Parse date from API
  parseDate: (dateString) => {
    if (!dateString) return null;
    return new Date(dateString);
  },

  // Build query string
  buildQueryString: (params) => {
    const searchParams = new URLSearchParams();
    Object.keys(params).forEach(key => {
      if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
        if (Array.isArray(params[key])) {
          params[key].forEach(value => searchParams.append(key, value));
        } else {
          searchParams.append(key, params[key]);
        }
      }
    });
    return searchParams.toString();
  },

  // Debounce function for API calls
  debounce: (func, wait) => {
    let timeout;
    return function executedFunction(...args) {
      const later = () => {
        clearTimeout(timeout);
        func(...args);
      };
      clearTimeout(timeout);
      timeout = setTimeout(later, wait);
    };
  },

  // Retry function for failed API calls
  retry: async (fn, retries = 3, delay = 1000) => {
    try {
      return await fn();
    } catch (error) {
      if (retries > 0) {
        await new Promise(resolve => setTimeout(resolve, delay));
        return serviceUtils.retry(fn, retries - 1, delay * 2);
      }
      throw error;
    }
  },

  // Cache for API responses
  cache: new Map(),

  // Get cached response
  getCached: (key) => {
    const cached = serviceUtils.cache.get(key);
    if (cached && Date.now() - cached.timestamp < cached.ttl) {
      return cached.data;
    }
    serviceUtils.cache.delete(key);
    return null;
  },

  // Set cached response
  setCached: (key, data, ttl = 300000) => { // 5 minutes default TTL
    serviceUtils.cache.set(key, {
      data,
      timestamp: Date.now(),
      ttl,
    });
  },

  // Clear cache
  clearCache: (pattern = null) => {
    if (pattern) {
      const regex = new RegExp(pattern);
      for (const key of serviceUtils.cache.keys()) {
        if (regex.test(key)) {
          serviceUtils.cache.delete(key);
        }
      }
    } else {
      serviceUtils.cache.clear();
    }
  },
};

export default services;