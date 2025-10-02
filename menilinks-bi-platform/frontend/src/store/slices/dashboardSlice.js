import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import dashboardService from '../../services/dashboardService';

// Async thunks
export const fetchDashboards = createAsyncThunk(
  'dashboard/fetchDashboards',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dashboardService.getDashboards();
      console.log('Dashboard API response:', response);
      return response;
    } catch (error) {
      // Return empty array instead of rejecting for development
      console.warn('Dashboard API not available, using empty array:', error.message);
      return [];
    }
  }
);

export const fetchDashboard = createAsyncThunk(
  'dashboard/fetchDashboard',
  async (dashboardId, { rejectWithValue }) => {
    try {
      const response = await dashboardService.getDashboard(dashboardId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch dashboard');
    }
  }
);

export const createDashboard = createAsyncThunk(
  'dashboard/createDashboard',
  async (dashboardData, { rejectWithValue }) => {
    try {
      const response = await dashboardService.createDashboard(dashboardData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create dashboard');
    }
  }
);

export const updateDashboard = createAsyncThunk(
  'dashboard/updateDashboard',
  async ({ dashboardId, data }, { rejectWithValue }) => {
    try {
      const response = await dashboardService.updateDashboard(dashboardId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to update dashboard');
    }
  }
);

export const deleteDashboard = createAsyncThunk(
  'dashboard/deleteDashboard',
  async (dashboardId, { rejectWithValue }) => {
    try {
      await dashboardService.deleteDashboard(dashboardId);
      return dashboardId;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete dashboard');
    }
  }
);

export const fetchWidgets = createAsyncThunk(
  'dashboard/fetchWidgets',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dashboardService.getWidgets();
      return response;
    } catch (error) {
      // Return empty array instead of rejecting for development
      console.warn('Widgets API not available, using empty array:', error.message);
      return [];
    }
  }
);

export const createWidget = createAsyncThunk(
  'dashboard/createWidget',
  async (widgetData, { rejectWithValue }) => {
    try {
      const response = await dashboardService.createWidget(widgetData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create widget');
    }
  }
);

export const updateWidget = createAsyncThunk(
  'dashboard/updateWidget',
  async ({ widgetId, data }, { rejectWithValue }) => {
    try {
      const response = await dashboardService.updateWidget(widgetId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to update widget');
    }
  }
);

export const deleteWidget = createAsyncThunk(
  'dashboard/deleteWidget',
  async (widgetId, { rejectWithValue }) => {
    try {
      await dashboardService.deleteWidget(widgetId);
      return widgetId;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete widget');
    }
  }
);

export const fetchKPIs = createAsyncThunk(
  'dashboard/fetchKPIs',
  async (params = {}, { rejectWithValue }) => {
    try {
      console.log('fetchKPIs: Starting API call with params:', params);
      const response = await dashboardService.getKPIs(params);
      console.log('fetchKPIs: API response received:', response);
      return response;
    } catch (error) {
      console.error('fetchKPIs: Error occurred:', error);
      // Return empty object instead of rejecting for development
      console.warn('KPIs API not available, using empty object:', error.message);
      return {};
    }
  }
);

const initialState = {
  dashboards: [],
  currentDashboard: null,
  widgets: [],
  kpis: {},
  loading: false,
  error: null,
  widgetLoading: false,
  widgetError: null,
  kpiLoading: false,
  kpiError: null,
};

const dashboardSlice = createSlice({
  name: 'dashboard',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.widgetError = null;
      state.kpiError = null;
    },
    setCurrentDashboard: (state, action) => {
      state.currentDashboard = action.payload;
    },
    clearCurrentDashboard: (state) => {
      state.currentDashboard = null;
    },
    updateWidgetPosition: (state, action) => {
      const { widgetId, position } = action.payload;
      const widget = state.widgets.find(w => w.id === widgetId);
      if (widget) {
        widget.position = position;
      }
    },
    updateWidgetSize: (state, action) => {
      const { widgetId, size } = action.payload;
      const widget = state.widgets.find(w => w.id === widgetId);
      if (widget) {
        widget.size = size;
      }
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Dashboards
      .addCase(fetchDashboards.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDashboards.fulfilled, (state, action) => {
        console.log('Dashboard fulfilled:', action.payload);
        state.loading = false;
        // The backend returns dashboards data directly
        state.dashboards = action.payload || [];
        state.error = null;
      })
      .addCase(fetchDashboards.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Dashboard
      .addCase(fetchDashboard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDashboard.fulfilled, (state, action) => {
        state.loading = false;
        state.currentDashboard = action.payload;
        state.error = null;
      })
      .addCase(fetchDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Create Dashboard
      .addCase(createDashboard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createDashboard.fulfilled, (state, action) => {
        state.loading = false;
        state.dashboards.push(action.payload);
        state.error = null;
      })
      .addCase(createDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Update Dashboard
      .addCase(updateDashboard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateDashboard.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.dashboards.findIndex(d => d.id === action.payload.id);
        if (index !== -1) {
          state.dashboards[index] = action.payload;
        }
        if (state.currentDashboard?.id === action.payload.id) {
          state.currentDashboard = action.payload;
        }
        state.error = null;
      })
      .addCase(updateDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Delete Dashboard
      .addCase(deleteDashboard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteDashboard.fulfilled, (state, action) => {
        state.loading = false;
        state.dashboards = state.dashboards.filter(d => d.id !== action.payload);
        if (state.currentDashboard?.id === action.payload) {
          state.currentDashboard = null;
        }
        state.error = null;
      })
      .addCase(deleteDashboard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Widgets
      .addCase(fetchWidgets.pending, (state) => {
        state.widgetLoading = true;
        state.widgetError = null;
      })
      .addCase(fetchWidgets.fulfilled, (state, action) => {
        state.widgetLoading = false;
        // The backend returns widgets data directly
        state.widgets = action.payload || [];
        state.widgetError = null;
      })
      .addCase(fetchWidgets.rejected, (state, action) => {
        state.widgetLoading = false;
        state.widgetError = action.payload;
      })
      
      // Create Widget
      .addCase(createWidget.pending, (state) => {
        state.widgetLoading = true;
        state.widgetError = null;
      })
      .addCase(createWidget.fulfilled, (state, action) => {
        state.widgetLoading = false;
        state.widgets.push(action.payload);
        state.widgetError = null;
      })
      .addCase(createWidget.rejected, (state, action) => {
        state.widgetLoading = false;
        state.widgetError = action.payload;
      })
      
      // Update Widget
      .addCase(updateWidget.pending, (state) => {
        state.widgetLoading = true;
        state.widgetError = null;
      })
      .addCase(updateWidget.fulfilled, (state, action) => {
        state.widgetLoading = false;
        const index = state.widgets.findIndex(w => w.id === action.payload.id);
        if (index !== -1) {
          state.widgets[index] = action.payload;
        }
        state.widgetError = null;
      })
      .addCase(updateWidget.rejected, (state, action) => {
        state.widgetLoading = false;
        state.widgetError = action.payload;
      })
      
      // Delete Widget
      .addCase(deleteWidget.pending, (state) => {
        state.widgetLoading = true;
        state.widgetError = null;
      })
      .addCase(deleteWidget.fulfilled, (state, action) => {
        state.widgetLoading = false;
        state.widgets = state.widgets.filter(w => w.id !== action.payload);
        state.widgetError = null;
      })
      .addCase(deleteWidget.rejected, (state, action) => {
        state.widgetLoading = false;
        state.widgetError = action.payload;
      })
      
      // Fetch KPIs
      .addCase(fetchKPIs.pending, (state) => {
        state.kpiLoading = true;
        state.kpiError = null;
      })
      .addCase(fetchKPIs.fulfilled, (state, action) => {
        console.log('KPIs fulfilled:', action.payload);
        console.log('KPIs fulfilled - state before:', { kpiLoading: state.kpiLoading, kpis: state.kpis });
        state.kpiLoading = false;
        // The backend returns KPIs data directly, not in a results property
        state.kpis = action.payload || {};
        state.kpiError = null;
        console.log('KPIs fulfilled - state after:', { kpiLoading: state.kpiLoading, kpis: state.kpis });
      })
      .addCase(fetchKPIs.rejected, (state, action) => {
        state.kpiLoading = false;
        state.kpiError = action.payload;
      });
  },
});

export const {
  clearError,
  setCurrentDashboard,
  clearCurrentDashboard,
  updateWidgetPosition,
  updateWidgetSize,
} = dashboardSlice.actions;

export default dashboardSlice.reducer;