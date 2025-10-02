import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import dataService from '../../services/dataService';

// Async thunks
export const fetchDataSources = createAsyncThunk(
  'data/fetchDataSources',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dataService.getDataSources();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch data sources');
    }
  }
);

export const createDataSource = createAsyncThunk(
  'data/createDataSource',
  async (dataSourceData, { rejectWithValue }) => {
    try {
      const response = await dataService.createDataSource(dataSourceData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create data source');
    }
  }
);

export const uploadFile = createAsyncThunk(
  'data/uploadFile',
  async ({ file, dataSourceId, onProgress }, { rejectWithValue }) => {
    try {
      const response = await dataService.uploadFile(file, dataSourceId, onProgress);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to upload file');
    }
  }
);

export const fetchUploads = createAsyncThunk(
  'data/fetchUploads',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dataService.getUploads();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch uploads');
    }
  }
);

export const fetchUploadStatus = createAsyncThunk(
  'data/fetchUploadStatus',
  async (uploadId, { rejectWithValue }) => {
    try {
      const response = await dataService.getUploadStatus(uploadId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch upload status');
    }
  }
);

export const validateData = createAsyncThunk(
  'data/validateData',
  async (uploadId, { rejectWithValue }) => {
    try {
      const response = await dataService.validateData(uploadId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to validate data');
    }
  }
);

export const fetchValidationErrors = createAsyncThunk(
  'data/fetchValidationErrors',
  async (uploadId, { rejectWithValue }) => {
    try {
      const response = await dataService.getValidationErrors(uploadId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch validation errors');
    }
  }
);

export const fetchProjectData = createAsyncThunk(
  'data/fetchProjectData',
  async (params, { rejectWithValue }) => {
    try {
      const response = await dataService.getProjectData(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch project data');
    }
  }
);

export const fetchSalesData = createAsyncThunk(
  'data/fetchSalesData',
  async (params, { rejectWithValue }) => {
    try {
      const response = await dataService.getSalesData(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch sales data');
    }
  }
);

export const fetchWeighbridgeData = createAsyncThunk(
  'data/fetchWeighbridgeData',
  async (params, { rejectWithValue }) => {
    try {
      const response = await dataService.getWeighbridgeData(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch weighbridge data');
    }
  }
);

export const fetchCrushStatus = createAsyncThunk(
  'data/fetchCrushStatus',
  async (params, { rejectWithValue }) => {
    try {
      const response = await dataService.getCrushStatus(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch crush status');
    }
  }
);

const initialState = {
  dataSources: [],
  uploads: [],
  currentUpload: null,
  validationErrors: [],
  projectData: [],
  salesData: [],
  weighbridgeData: [],
  crushStatus: [],
  loading: false,
  uploadLoading: false,
  validationLoading: false,
  error: null,
  uploadProgress: 0,
  pagination: {
    projectData: { page: 1, totalPages: 1, totalCount: 0 },
    salesData: { page: 1, totalPages: 1, totalCount: 0 },
    weighbridgeData: { page: 1, totalPages: 1, totalCount: 0 },
    crushStatus: { page: 1, totalPages: 1, totalCount: 0 },
  },
};

const dataSlice = createSlice({
  name: 'data',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setUploadProgress: (state, action) => {
      state.uploadProgress = action.payload;
    },
    clearUploadProgress: (state) => {
      state.uploadProgress = 0;
    },
    clearValidationErrors: (state) => {
      state.validationErrors = [];
    },
    setCurrentUpload: (state, action) => {
      state.currentUpload = action.payload;
    },
    clearCurrentUpload: (state) => {
      state.currentUpload = null;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Data Sources
      .addCase(fetchDataSources.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchDataSources.fulfilled, (state, action) => {
        state.loading = false;
        state.dataSources = action.payload;
        state.error = null;
      })
      .addCase(fetchDataSources.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Create Data Source
      .addCase(createDataSource.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createDataSource.fulfilled, (state, action) => {
        state.loading = false;
        state.dataSources.push(action.payload);
        state.error = null;
      })
      .addCase(createDataSource.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Upload File
      .addCase(uploadFile.pending, (state) => {
        state.uploadLoading = true;
        state.error = null;
        state.uploadProgress = 0;
      })
      .addCase(uploadFile.fulfilled, (state, action) => {
        state.uploadLoading = false;
        state.uploads.unshift(action.payload);
        state.currentUpload = action.payload;
        state.error = null;
        state.uploadProgress = 100;
      })
      .addCase(uploadFile.rejected, (state, action) => {
        state.uploadLoading = false;
        state.error = action.payload;
        state.uploadProgress = 0;
      })
      
      // Fetch Uploads
      .addCase(fetchUploads.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchUploads.fulfilled, (state, action) => {
        state.loading = false;
        state.uploads = action.payload;
        state.error = null;
      })
      .addCase(fetchUploads.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Upload Status
      .addCase(fetchUploadStatus.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchUploadStatus.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.uploads.findIndex(u => u.id === action.payload.id);
        if (index !== -1) {
          state.uploads[index] = action.payload;
        }
        if (state.currentUpload?.id === action.payload.id) {
          state.currentUpload = action.payload;
        }
        state.error = null;
      })
      .addCase(fetchUploadStatus.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Validate Data
      .addCase(validateData.pending, (state) => {
        state.validationLoading = true;
        state.error = null;
      })
      .addCase(validateData.fulfilled, (state, action) => {
        state.validationLoading = false;
        state.error = null;
      })
      .addCase(validateData.rejected, (state, action) => {
        state.validationLoading = false;
        state.error = action.payload;
      })
      
      // Fetch Validation Errors
      .addCase(fetchValidationErrors.pending, (state) => {
        state.validationLoading = true;
        state.error = null;
      })
      .addCase(fetchValidationErrors.fulfilled, (state, action) => {
        state.validationLoading = false;
        state.validationErrors = action.payload;
        state.error = null;
      })
      .addCase(fetchValidationErrors.rejected, (state, action) => {
        state.validationLoading = false;
        state.error = action.payload;
      })
      
      // Fetch Project Data
      .addCase(fetchProjectData.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchProjectData.fulfilled, (state, action) => {
        state.loading = false;
        state.projectData = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.projectData = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchProjectData.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Sales Data
      .addCase(fetchSalesData.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchSalesData.fulfilled, (state, action) => {
        state.loading = false;
        state.salesData = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.salesData = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchSalesData.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Weighbridge Data
      .addCase(fetchWeighbridgeData.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchWeighbridgeData.fulfilled, (state, action) => {
        state.loading = false;
        state.weighbridgeData = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.weighbridgeData = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchWeighbridgeData.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Crush Status
      .addCase(fetchCrushStatus.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchCrushStatus.fulfilled, (state, action) => {
        state.loading = false;
        state.crushStatus = action.payload.results || action.payload;
        if (action.payload.pagination) {
          state.pagination.crushStatus = action.payload.pagination;
        }
        state.error = null;
      })
      .addCase(fetchCrushStatus.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const {
  clearError,
  setUploadProgress,
  clearUploadProgress,
  clearValidationErrors,
  setCurrentUpload,
  clearCurrentUpload,
} = dataSlice.actions;

export default dataSlice.reducer;