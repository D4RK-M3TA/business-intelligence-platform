import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import alertsService from '../../services/alertsService';

// Async thunks
export const fetchAlerts = createAsyncThunk(
  'alerts/fetchAlerts',
  async (params, { rejectWithValue }) => {
    try {
      const response = await alertsService.getAlerts(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch alerts');
    }
  }
);

export const createAlert = createAsyncThunk(
  'alerts/createAlert',
  async (alertData, { rejectWithValue }) => {
    try {
      const response = await alertsService.createAlert(alertData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create alert');
    }
  }
);

export const updateAlert = createAsyncThunk(
  'alerts/updateAlert',
  async ({ alertId, data }, { rejectWithValue }) => {
    try {
      const response = await alertsService.updateAlert(alertId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to update alert');
    }
  }
);

export const deleteAlert = createAsyncThunk(
  'alerts/deleteAlert',
  async (alertId, { rejectWithValue }) => {
    try {
      await alertsService.deleteAlert(alertId);
      return alertId;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete alert');
    }
  }
);

export const fetchAlertInstances = createAsyncThunk(
  'alerts/fetchAlertInstances',
  async (params, { rejectWithValue }) => {
    try {
      const response = await alertsService.getAlertInstances(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch alert instances');
    }
  }
);

export const acknowledgeAlert = createAsyncThunk(
  'alerts/acknowledgeAlert',
  async (alertInstanceId, { rejectWithValue }) => {
    try {
      const response = await alertsService.acknowledgeAlert(alertInstanceId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to acknowledge alert');
    }
  }
);

export const resolveAlert = createAsyncThunk(
  'alerts/resolveAlert',
  async ({ alertInstanceId, resolution }, { rejectWithValue }) => {
    try {
      const response = await alertsService.resolveAlert(alertInstanceId, resolution);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to resolve alert');
    }
  }
);

export const fetchActiveAlerts = createAsyncThunk(
  'alerts/fetchActiveAlerts',
  async (_, { rejectWithValue }) => {
    try {
      const response = await alertsService.getActiveAlerts();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch active alerts');
    }
  }
);

export const testAlert = createAsyncThunk(
  'alerts/testAlert',
  async (alertId, { rejectWithValue }) => {
    try {
      const response = await alertsService.testAlert(alertId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to test alert');
    }
  }
);

const initialState = {
  alerts: [],
  alertInstances: [],
  activeAlerts: [],
  currentAlert: null,
  loading: false,
  instancesLoading: false,
  activeAlertsLoading: false,
  error: null,
  instancesError: null,
  activeAlertsError: null,
  unreadCount: 0,
  pagination: {
    alerts: { page: 1, totalPages: 1, totalCount: 0 },
    alertInstances: { page: 1, totalPages: 1, totalCount: 0 },
  },
  filters: {
    severity: '',
    status: '',
    dateRange: null,
  },
};

const alertsSlice = createSlice({
  name: 'alerts',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.instancesError = null;
      state.activeAlertsError = null;
    },
    setCurrentAlert: (state, action) => {
      state.currentAlert = action.payload;
    },
    clearCurrentAlert: (state) => {
      state.currentAlert = null;
    },
    setFilters: (state, action) => {
      state.filters = { ...state.filters, ...action.payload };
    },
    clearFilters: (state) => {
      state.filters = {
        severity: '',
        status: '',
        dateRange: null,
      };
    },
    markAsRead: (state, action) => {
      const alertInstanceId = action.payload;
      const instance = state.alertInstances.find(ai => ai.id === alertInstanceId);
      if (instance && !instance.is_acknowledged) {
        instance.is_acknowledged = true;
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
      const activeAlert = state.activeAlerts.find(aa => aa.id === alertInstanceId);
      if (activeAlert && !activeAlert.is_acknowledged) {
        activeAlert.is_acknowledged = true;
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
    },
    markAllAsRead: (state) => {
      state.alertInstances.forEach(instance => {
        if (!instance.is_acknowledged) {
          instance.is_acknowledged = true;
        }
      });
      state.activeAlerts.forEach(alert => {
        if (!alert.is_acknowledged) {
          alert.is_acknowledged = true;
        }
      });
      state.unreadCount = 0;
    },
    updateUnreadCount: (state, action) => {
      state.unreadCount = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Alerts
      .addCase(fetchAlerts.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAlerts.fulfilled, (state, action) => {
        state.loading = false;
        state.alerts = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.alerts = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchAlerts.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Create Alert
      .addCase(createAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createAlert.fulfilled, (state, action) => {
        state.loading = false;
        state.alerts.unshift(action.payload);
        state.error = null;
      })
      .addCase(createAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Update Alert
      .addCase(updateAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateAlert.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.alerts.findIndex(a => a.id === action.payload.id);
        if (index !== -1) {
          state.alerts[index] = action.payload;
        }
        if (state.currentAlert?.id === action.payload.id) {
          state.currentAlert = action.payload;
        }
        state.error = null;
      })
      .addCase(updateAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Delete Alert
      .addCase(deleteAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteAlert.fulfilled, (state, action) => {
        state.loading = false;
        state.alerts = state.alerts.filter(a => a.id !== action.payload);
        if (state.currentAlert?.id === action.payload) {
          state.currentAlert = null;
        }
        state.error = null;
      })
      .addCase(deleteAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Alert Instances
      .addCase(fetchAlertInstances.pending, (state) => {
        state.instancesLoading = true;
        state.instancesError = null;
      })
      .addCase(fetchAlertInstances.fulfilled, (state, action) => {
        state.instancesLoading = false;
        state.alertInstances = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.alertInstances = action.payload.pagination;
        }
        // Update unread count
        const unreadCount = state.alertInstances.filter(ai => !ai.is_acknowledged).length;
        state.unreadCount = unreadCount;
        state.instancesError = null;
      })
      .addCase(fetchAlertInstances.rejected, (state, action) => {
        state.instancesLoading = false;
        state.instancesError = action.payload;
      })
      
      // Acknowledge Alert
      .addCase(acknowledgeAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(acknowledgeAlert.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.alertInstances.findIndex(ai => ai.id === action.payload.id);
        if (index !== -1) {
          state.alertInstances[index] = action.payload;
        }
        const activeIndex = state.activeAlerts.findIndex(aa => aa.id === action.payload.id);
        if (activeIndex !== -1) {
          state.activeAlerts[activeIndex] = action.payload;
        }
        if (action.payload.is_acknowledged) {
          state.unreadCount = Math.max(0, state.unreadCount - 1);
        }
        state.error = null;
      })
      .addCase(acknowledgeAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Resolve Alert
      .addCase(resolveAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(resolveAlert.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.alertInstances.findIndex(ai => ai.id === action.payload.id);
        if (index !== -1) {
          state.alertInstances[index] = action.payload;
        }
        const activeIndex = state.activeAlerts.findIndex(aa => aa.id === action.payload.id);
        if (activeIndex !== -1) {
          state.activeAlerts.splice(activeIndex, 1);
        }
        state.error = null;
      })
      .addCase(resolveAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Active Alerts
      .addCase(fetchActiveAlerts.pending, (state) => {
        state.activeAlertsLoading = true;
        state.activeAlertsError = null;
      })
      .addCase(fetchActiveAlerts.fulfilled, (state, action) => {
        state.activeAlertsLoading = false;
        state.activeAlerts = action.payload;
        // Update unread count from active alerts
        const unreadCount = state.activeAlerts.filter(aa => !aa.is_acknowledged).length;
        state.unreadCount = unreadCount;
        state.activeAlertsError = null;
      })
      .addCase(fetchActiveAlerts.rejected, (state, action) => {
        state.activeAlertsLoading = false;
        state.activeAlertsError = action.payload;
      })
      
      // Test Alert
      .addCase(testAlert.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(testAlert.fulfilled, (state) => {
        state.loading = false;
        state.error = null;
      })
      .addCase(testAlert.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const {
  clearError,
  setCurrentAlert,
  clearCurrentAlert,
  setFilters,
  clearFilters,
  markAsRead,
  markAllAsRead,
  updateUnreadCount,
} = alertsSlice.actions;

export default alertsSlice.reducer;