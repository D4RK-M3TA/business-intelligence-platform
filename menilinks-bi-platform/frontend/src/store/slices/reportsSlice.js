import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import reportsService from '../../services/reportsService';

// Async thunks
export const fetchReports = createAsyncThunk(
  'reports/fetchReports',
  async (params, { rejectWithValue }) => {
    try {
      const response = await reportsService.getReports(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch reports');
    }
  }
);

export const createReport = createAsyncThunk(
  'reports/createReport',
  async (reportData, { rejectWithValue }) => {
    try {
      const response = await reportsService.createReport(reportData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create report');
    }
  }
);

export const updateReport = createAsyncThunk(
  'reports/updateReport',
  async ({ reportId, data }, { rejectWithValue }) => {
    try {
      const response = await reportsService.updateReport(reportId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to update report');
    }
  }
);

export const deleteReport = createAsyncThunk(
  'reports/deleteReport',
  async (reportId, { rejectWithValue }) => {
    try {
      await reportsService.deleteReport(reportId);
      return reportId;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete report');
    }
  }
);

export const generateReport = createAsyncThunk(
  'reports/generateReport',
  async ({ reportId, parameters }, { rejectWithValue }) => {
    try {
      const response = await reportsService.generateReport(reportId, parameters);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to generate report');
    }
  }
);

export const fetchReportInstances = createAsyncThunk(
  'reports/fetchReportInstances',
  async (params, { rejectWithValue }) => {
    try {
      const response = await reportsService.getReportInstances(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch report instances');
    }
  }
);

export const downloadReport = createAsyncThunk(
  'reports/downloadReport',
  async (reportInstanceId, { rejectWithValue }) => {
    try {
      const response = await reportsService.downloadReport(reportInstanceId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to download report');
    }
  }
);

export const scheduleReport = createAsyncThunk(
  'reports/scheduleReport',
  async ({ reportId, scheduleData }, { rejectWithValue }) => {
    try {
      const response = await reportsService.scheduleReport(reportId, scheduleData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to schedule report');
    }
  }
);

export const fetchScheduledReports = createAsyncThunk(
  'reports/fetchScheduledReports',
  async (_, { rejectWithValue }) => {
    try {
      const response = await reportsService.getScheduledReports();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch scheduled reports');
    }
  }
);

export const previewReport = createAsyncThunk(
  'reports/previewReport',
  async ({ reportId, parameters }, { rejectWithValue }) => {
    try {
      const response = await reportsService.previewReport(reportId, parameters);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to preview report');
    }
  }
);

const initialState = {
  reports: [],
  reportInstances: [],
  scheduledReports: [],
  currentReport: null,
  currentReportInstance: null,
  reportPreview: null,
  loading: false,
  instancesLoading: false,
  generationLoading: false,
  downloadLoading: false,
  previewLoading: false,
  error: null,
  instancesError: null,
  generationError: null,
  downloadError: null,
  previewError: null,
  pagination: {
    reports: { page: 1, totalPages: 1, totalCount: 0 },
    reportInstances: { page: 1, totalPages: 1, totalCount: 0 },
  },
  filters: {
    type: '',
    status: '',
    dateRange: null,
  },
};

const reportsSlice = createSlice({
  name: 'reports',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.instancesError = null;
      state.generationError = null;
      state.downloadError = null;
      state.previewError = null;
    },
    setCurrentReport: (state, action) => {
      state.currentReport = action.payload;
    },
    clearCurrentReport: (state) => {
      state.currentReport = null;
    },
    setCurrentReportInstance: (state, action) => {
      state.currentReportInstance = action.payload;
    },
    clearCurrentReportInstance: (state) => {
      state.currentReportInstance = null;
    },
    clearReportPreview: (state) => {
      state.reportPreview = null;
    },
    setFilters: (state, action) => {
      state.filters = { ...state.filters, ...action.payload };
    },
    clearFilters: (state) => {
      state.filters = {
        type: '',
        status: '',
        dateRange: null,
      };
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Reports
      .addCase(fetchReports.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchReports.fulfilled, (state, action) => {
        state.loading = false;
        state.reports = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.reports = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchReports.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Create Report
      .addCase(createReport.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createReport.fulfilled, (state, action) => {
        state.loading = false;
        state.reports.unshift(action.payload);
        state.error = null;
      })
      .addCase(createReport.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Update Report
      .addCase(updateReport.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateReport.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.reports.findIndex(r => r.id === action.payload.id);
        if (index !== -1) {
          state.reports[index] = action.payload;
        }
        if (state.currentReport?.id === action.payload.id) {
          state.currentReport = action.payload;
        }
        state.error = null;
      })
      .addCase(updateReport.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Delete Report
      .addCase(deleteReport.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteReport.fulfilled, (state, action) => {
        state.loading = false;
        state.reports = state.reports.filter(r => r.id !== action.payload);
        if (state.currentReport?.id === action.payload) {
          state.currentReport = null;
        }
        state.error = null;
      })
      .addCase(deleteReport.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Generate Report
      .addCase(generateReport.pending, (state) => {
        state.generationLoading = true;
        state.generationError = null;
      })
      .addCase(generateReport.fulfilled, (state, action) => {
        state.generationLoading = false;
        state.reportInstances.unshift(action.payload);
        state.currentReportInstance = action.payload;
        state.generationError = null;
      })
      .addCase(generateReport.rejected, (state, action) => {
        state.generationLoading = false;
        state.generationError = action.payload;
      })
      
      // Fetch Report Instances
      .addCase(fetchReportInstances.pending, (state) => {
        state.instancesLoading = true;
        state.instancesError = null;
      })
      .addCase(fetchReportInstances.fulfilled, (state, action) => {
        state.instancesLoading = false;
        state.reportInstances = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.reportInstances = action.payload.pagination;
        }
        state.instancesError = null;
      })
      .addCase(fetchReportInstances.rejected, (state, action) => {
        state.instancesLoading = false;
        state.instancesError = action.payload;
      })
      
      // Download Report
      .addCase(downloadReport.pending, (state) => {
        state.downloadLoading = true;
        state.downloadError = null;
      })
      .addCase(downloadReport.fulfilled, (state) => {
        state.downloadLoading = false;
        state.downloadError = null;
      })
      .addCase(downloadReport.rejected, (state, action) => {
        state.downloadLoading = false;
        state.downloadError = action.payload;
      })
      
      // Schedule Report
      .addCase(scheduleReport.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(scheduleReport.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.reports.findIndex(r => r.id === action.payload.id);
        if (index !== -1) {
          state.reports[index] = action.payload;
        }
        if (state.currentReport?.id === action.payload.id) {
          state.currentReport = action.payload;
        }
        state.error = null;
      })
      .addCase(scheduleReport.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Scheduled Reports
      .addCase(fetchScheduledReports.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchScheduledReports.fulfilled, (state, action) => {
        state.loading = false;
        state.scheduledReports = action.payload;
        state.error = null;
      })
      .addCase(fetchScheduledReports.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Preview Report
      .addCase(previewReport.pending, (state) => {
        state.previewLoading = true;
        state.previewError = null;
      })
      .addCase(previewReport.fulfilled, (state, action) => {
        state.previewLoading = false;
        state.reportPreview = action.payload;
        state.previewError = null;
      })
      .addCase(previewReport.rejected, (state, action) => {
        state.previewLoading = false;
        state.previewError = action.payload;
      });
  },
});

export const {
  clearError,
  setCurrentReport,
  clearCurrentReport,
  setCurrentReportInstance,
  clearCurrentReportInstance,
  clearReportPreview,
  setFilters,
  clearFilters,
} = reportsSlice.actions;

export default reportsSlice.reducer;