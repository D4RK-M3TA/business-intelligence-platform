import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import mlService from '../../services/mlService';

// Async thunks
export const fetchModels = createAsyncThunk(
  'ml/fetchModels',
  async (_, { rejectWithValue }) => {
    try {
      const response = await mlService.getModels();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch models');
    }
  }
);

export const predictProjectDuration = createAsyncThunk(
  'ml/predictProjectDuration',
  async (projectData, { rejectWithValue }) => {
    try {
      const response = await mlService.predictProjectDuration(projectData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to predict project duration');
    }
  }
);

export const predictProjectCost = createAsyncThunk(
  'ml/predictProjectCost',
  async (projectData, { rejectWithValue }) => {
    try {
      const response = await mlService.predictProjectCost(projectData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to predict project cost');
    }
  }
);

export const forecastSales = createAsyncThunk(
  'ml/forecastSales',
  async (forecastData, { rejectWithValue }) => {
    try {
      const response = await mlService.forecastSales(forecastData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to forecast sales');
    }
  }
);

export const detectAnomalies = createAsyncThunk(
  'ml/detectAnomalies',
  async (data, { rejectWithValue }) => {
    try {
      const response = await mlService.detectAnomalies(data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to detect anomalies');
    }
  }
);

export const runWhatIfAnalysis = createAsyncThunk(
  'ml/runWhatIfAnalysis',
  async (scenarioData, { rejectWithValue }) => {
    try {
      const response = await mlService.runWhatIfAnalysis(scenarioData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to run what-if analysis');
    }
  }
);

export const getCostOptimizationRecommendations = createAsyncThunk(
  'ml/getCostOptimizationRecommendations',
  async (data, { rejectWithValue }) => {
    try {
      const response = await mlService.getCostOptimizationRecommendations(data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to get cost optimization recommendations');
    }
  }
);

export const fetchPredictions = createAsyncThunk(
  'ml/fetchPredictions',
  async (params, { rejectWithValue }) => {
    try {
      const response = await mlService.getPredictions(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch predictions');
    }
  }
);

export const fetchAnomalies = createAsyncThunk(
  'ml/fetchAnomalies',
  async (params, { rejectWithValue }) => {
    try {
      const response = await mlService.getAnomalies(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch anomalies');
    }
  }
);

export const fetchWhatIfScenarios = createAsyncThunk(
  'ml/fetchWhatIfScenarios',
  async (params, { rejectWithValue }) => {
    try {
      const response = await mlService.getWhatIfScenarios(params);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch what-if scenarios');
    }
  }
);

export const fetchModelPerformance = createAsyncThunk(
  'ml/fetchModelPerformance',
  async (modelId, { rejectWithValue }) => {
    try {
      const response = await mlService.getModelPerformance(modelId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch model performance');
    }
  }
);

export const retrainModel = createAsyncThunk(
  'ml/retrainModel',
  async ({ modelId, config }, { rejectWithValue }) => {
    try {
      const response = await mlService.retrainModel(modelId, config);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to retrain model');
    }
  }
);

const initialState = {
  models: [],
  predictions: [],
  anomalies: [],
  whatIfScenarios: [],
  costOptimizationRecommendations: [],
  modelPerformance: {},
  currentPrediction: null,
  currentForecast: null,
  currentWhatIfResult: null,
  loading: false,
  predictionLoading: false,
  forecastLoading: false,
  anomalyLoading: false,
  whatIfLoading: false,
  optimizationLoading: false,
  retrainingLoading: false,
  error: null,
  predictionError: null,
  forecastError: null,
  anomalyError: null,
  whatIfError: null,
  optimizationError: null,
  retrainingError: null,
};

const mlSlice = createSlice({
  name: 'ml',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.predictionError = null;
      state.forecastError = null;
      state.anomalyError = null;
      state.whatIfError = null;
      state.optimizationError = null;
      state.retrainingError = null;
    },
    clearCurrentPrediction: (state) => {
      state.currentPrediction = null;
    },
    clearCurrentForecast: (state) => {
      state.currentForecast = null;
    },
    clearCurrentWhatIfResult: (state) => {
      state.currentWhatIfResult = null;
    },
    setCurrentPrediction: (state, action) => {
      state.currentPrediction = action.payload;
    },
    setCurrentForecast: (state, action) => {
      state.currentForecast = action.payload;
    },
    setCurrentWhatIfResult: (state, action) => {
      state.currentWhatIfResult = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch Models
      .addCase(fetchModels.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchModels.fulfilled, (state, action) => {
        state.loading = false;
        state.models = action.payload;
        state.error = null;
      })
      .addCase(fetchModels.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Predict Project Duration
      .addCase(predictProjectDuration.pending, (state) => {
        state.predictionLoading = true;
        state.predictionError = null;
      })
      .addCase(predictProjectDuration.fulfilled, (state, action) => {
        state.predictionLoading = false;
        state.currentPrediction = action.payload;
        state.predictions.unshift(action.payload);
        state.predictionError = null;
      })
      .addCase(predictProjectDuration.rejected, (state, action) => {
        state.predictionLoading = false;
        state.predictionError = action.payload;
      })
      
      // Predict Project Cost
      .addCase(predictProjectCost.pending, (state) => {
        state.predictionLoading = true;
        state.predictionError = null;
      })
      .addCase(predictProjectCost.fulfilled, (state, action) => {
        state.predictionLoading = false;
        state.currentPrediction = action.payload;
        state.predictions.unshift(action.payload);
        state.predictionError = null;
      })
      .addCase(predictProjectCost.rejected, (state, action) => {
        state.predictionLoading = false;
        state.predictionError = action.payload;
      })
      
      // Forecast Sales
      .addCase(forecastSales.pending, (state) => {
        state.forecastLoading = true;
        state.forecastError = null;
      })
      .addCase(forecastSales.fulfilled, (state, action) => {
        state.forecastLoading = false;
        state.currentForecast = action.payload;
        state.forecastError = null;
      })
      .addCase(forecastSales.rejected, (state, action) => {
        state.forecastLoading = false;
        state.forecastError = action.payload;
      })
      
      // Detect Anomalies
      .addCase(detectAnomalies.pending, (state) => {
        state.anomalyLoading = true;
        state.anomalyError = null;
      })
      .addCase(detectAnomalies.fulfilled, (state, action) => {
        state.anomalyLoading = false;
        state.anomalies = action.payload;
        state.anomalyError = null;
      })
      .addCase(detectAnomalies.rejected, (state, action) => {
        state.anomalyLoading = false;
        state.anomalyError = action.payload;
      })
      
      // Run What-If Analysis
      .addCase(runWhatIfAnalysis.pending, (state) => {
        state.whatIfLoading = true;
        state.whatIfError = null;
      })
      .addCase(runWhatIfAnalysis.fulfilled, (state, action) => {
        state.whatIfLoading = false;
        state.currentWhatIfResult = action.payload;
        state.whatIfScenarios.unshift(action.payload);
        state.whatIfError = null;
      })
      .addCase(runWhatIfAnalysis.rejected, (state, action) => {
        state.whatIfLoading = false;
        state.whatIfError = action.payload;
      })
      
      // Get Cost Optimization Recommendations
      .addCase(getCostOptimizationRecommendations.pending, (state) => {
        state.optimizationLoading = true;
        state.optimizationError = null;
      })
      .addCase(getCostOptimizationRecommendations.fulfilled, (state, action) => {
        state.optimizationLoading = false;
        state.costOptimizationRecommendations = action.payload;
        state.optimizationError = null;
      })
      .addCase(getCostOptimizationRecommendations.rejected, (state, action) => {
        state.optimizationLoading = false;
        state.optimizationError = action.payload;
      })
      
      // Fetch Predictions
      .addCase(fetchPredictions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchPredictions.fulfilled, (state, action) => {
        state.loading = false;
        state.predictions = action.payload;
        state.error = null;
      })
      .addCase(fetchPredictions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Anomalies
      .addCase(fetchAnomalies.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAnomalies.fulfilled, (state, action) => {
        state.loading = false;
        state.anomalies = action.payload;
        state.error = null;
      })
      .addCase(fetchAnomalies.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch What-If Scenarios
      .addCase(fetchWhatIfScenarios.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchWhatIfScenarios.fulfilled, (state, action) => {
        state.loading = false;
        state.whatIfScenarios = action.payload;
        state.error = null;
      })
      .addCase(fetchWhatIfScenarios.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Fetch Model Performance
      .addCase(fetchModelPerformance.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchModelPerformance.fulfilled, (state, action) => {
        state.loading = false;
        state.modelPerformance[action.meta.arg] = action.payload;
        state.error = null;
      })
      .addCase(fetchModelPerformance.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Retrain Model
      .addCase(retrainModel.pending, (state) => {
        state.retrainingLoading = true;
        state.retrainingError = null;
      })
      .addCase(retrainModel.fulfilled, (state, action) => {
        state.retrainingLoading = false;
        const index = state.models.findIndex(m => m.id === action.payload.id);
        if (index !== -1) {
          state.models[index] = action.payload;
        }
        state.retrainingError = null;
      })
      .addCase(retrainModel.rejected, (state, action) => {
        state.retrainingLoading = false;
        state.retrainingError = action.payload;
      });
  },
});

export const {
  clearError,
  clearCurrentPrediction,
  clearCurrentForecast,
  clearCurrentWhatIfResult,
  setCurrentPrediction,
  setCurrentForecast,
  setCurrentWhatIfResult,
} = mlSlice.actions;

export default mlSlice.reducer;