import api, { endpoints, buildUrl } from './api';

class MLService {
  // Model management
  async getModels(params = {}) {
    const url = buildUrl(endpoints.models, params);
    return api.get(url);
  }

  async getModel(id) {
    return api.get(`${endpoints.models}${id}/`);
  }

  async createModel(data) {
    return api.post(endpoints.models, data);
  }

  async updateModel(id, data) {
    return api.put(`${endpoints.models}${id}/`, data);
  }

  async deleteModel(id) {
    return api.delete(`${endpoints.models}${id}/`);
  }

  async deployModel(id) {
    return api.post(`${endpoints.models}${id}/deploy/`);
  }

  async undeployModel(id) {
    return api.post(`${endpoints.models}${id}/undeploy/`);
  }

  async getModelVersions(id) {
    return api.get(`${endpoints.models}${id}/versions/`);
  }

  async rollbackModel(id, versionId) {
    return api.post(`${endpoints.models}${id}/rollback/`, { version_id: versionId });
  }

  // Project prediction
  async predictProjectDuration(data) {
    return api.post(`${endpoints.projectPrediction}duration/`, data);
  }

  async predictProjectCost(data) {
    return api.post(`${endpoints.projectPrediction}cost/`, data);
  }

  async predictProject(data) {
    return api.post(`${endpoints.projectPrediction}`, data);
  }

  async batchPredictProjects(projects) {
    return api.post(`${endpoints.projectPrediction}batch/`, { projects });
  }

  // Sales forecasting
  async forecastSales(data) {
    return api.post(`${endpoints.salesForecast}`, data);
  }

  async forecastRevenue(data) {
    return api.post(`${endpoints.salesForecast}revenue/`, data);
  }

  async forecastProfit(data) {
    return api.post(`${endpoints.salesForecast}profit/`, data);
  }

  async forecastExpenses(data) {
    return api.post(`${endpoints.salesForecast}expenses/`, data);
  }

  async getSalesInsights(params = {}) {
    const url = buildUrl(`${endpoints.salesForecast}insights/`, params);
    return api.get(url);
  }

  // Anomaly detection
  async detectAnomalies(data) {
    return api.post(`${endpoints.anomalies}detect/`, data);
  }

  async getAnomalies(params = {}) {
    const url = buildUrl(endpoints.anomalies, params);
    return api.get(url);
  }

  async getAnomaly(id) {
    return api.get(`${endpoints.anomalies}${id}/`);
  }

  async acknowledgeAnomaly(id) {
    return api.post(`${endpoints.anomalies}${id}/acknowledge/`);
  }

  async resolveAnomaly(id, resolution) {
    return api.post(`${endpoints.anomalies}${id}/resolve/`, { resolution });
  }

  async getAnomalyTrends(params = {}) {
    const url = buildUrl(`${endpoints.anomalies}trends/`, params);
    return api.get(url);
  }

  // What-if analysis
  async runWhatIfAnalysis(data) {
    return api.post(`${endpoints.whatIfAnalysis}`, data);
  }

  async getWhatIfScenarios(params = {}) {
    const url = buildUrl(`${endpoints.whatIfAnalysis}scenarios/`, params);
    return api.get(url);
  }

  async getWhatIfScenario(id) {
    return api.get(`${endpoints.whatIfAnalysis}scenarios/${id}/`);
  }

  async createWhatIfScenario(data) {
    return api.post(`${endpoints.whatIfAnalysis}scenarios/`, data);
  }

  async updateWhatIfScenario(id, data) {
    return api.put(`${endpoints.whatIfAnalysis}scenarios/${id}/`, data);
  }

  async deleteWhatIfScenario(id) {
    return api.delete(`${endpoints.whatIfAnalysis}scenarios/${id}/`);
  }

  async compareScenarios(scenarioIds) {
    return api.post(`${endpoints.whatIfAnalysis}compare/`, { scenario_ids: scenarioIds });
  }

  // Cost optimization
  async getCostOptimizationRecommendations(params = {}) {
    const url = buildUrl(endpoints.costOptimization, params);
    return api.get(url);
  }

  async generateCostOptimization(data) {
    return api.post(`${endpoints.costOptimization}generate/`, data);
  }

  async applyCostOptimization(id) {
    return api.post(`${endpoints.costOptimization}${id}/apply/`);
  }

  async getCostOptimizationImpact(id) {
    return api.get(`${endpoints.costOptimization}${id}/impact/`);
  }

  // Predictions management
  async getPredictions(params = {}) {
    const url = buildUrl(endpoints.predictions, params);
    return api.get(url);
  }

  async getPrediction(id) {
    return api.get(`${endpoints.predictions}${id}/`);
  }

  async deletePrediction(id) {
    return api.delete(`${endpoints.predictions}${id}/`);
  }

  async exportPredictions(params = {}) {
    const url = buildUrl(`${endpoints.predictions}export/`, params);
    return api.get(url, { responseType: 'blob' });
  }

  // Model performance
  async getModelPerformance(modelId, params = {}) {
    const url = buildUrl(`${endpoints.modelPerformance}${modelId}/`, params);
    return api.get(url);
  }

  async getModelMetrics(modelId) {
    return api.get(`${endpoints.models}${modelId}/metrics/`);
  }

  async updateModelMetrics(modelId, metrics) {
    return api.post(`${endpoints.models}${modelId}/metrics/`, metrics);
  }

  async getModelDrift(modelId, params = {}) {
    const url = buildUrl(`${endpoints.models}${modelId}/drift/`, params);
    return api.get(url);
  }

  // Model training and retraining
  async trainModel(data) {
    return api.post(`${endpoints.modelRetrain}train/`, data);
  }

  async retrainModel(modelId, data = {}) {
    return api.post(`${endpoints.modelRetrain}${modelId}/`, data);
  }

  async getTrainingJobs(params = {}) {
    const url = buildUrl(`${endpoints.modelRetrain}jobs/`, params);
    return api.get(url);
  }

  async getTrainingJob(id) {
    return api.get(`${endpoints.modelRetrain}jobs/${id}/`);
  }

  async cancelTrainingJob(id) {
    return api.post(`${endpoints.modelRetrain}jobs/${id}/cancel/`);
  }

  async getTrainingLogs(jobId) {
    return api.get(`${endpoints.modelRetrain}jobs/${jobId}/logs/`);
  }

  // Feature importance and explainability
  async getFeatureImportance(modelId) {
    return api.get(`${endpoints.models}${modelId}/feature-importance/`);
  }

  async explainPrediction(predictionId) {
    return api.get(`${endpoints.predictions}${predictionId}/explain/`);
  }

  async getModelExplanation(modelId, data) {
    return api.post(`${endpoints.models}${modelId}/explain/`, data);
  }

  // Model comparison
  async compareModels(modelIds, metrics = []) {
    return api.post(`${endpoints.models}compare/`, {
      model_ids: modelIds,
      metrics
    });
  }

  async benchmarkModel(modelId, benchmarkData) {
    return api.post(`${endpoints.models}${modelId}/benchmark/`, benchmarkData);
  }

  // Data preprocessing for ML
  async preprocessData(data, preprocessingConfig) {
    return api.post(`${endpoints.models}preprocess/`, {
      data,
      config: preprocessingConfig
    });
  }

  async getPreprocessingOptions() {
    return api.get(`${endpoints.models}preprocessing-options/`);
  }

  // Model validation
  async validateModel(modelId, validationData) {
    return api.post(`${endpoints.models}${modelId}/validate/`, validationData);
  }

  async crossValidateModel(modelId, cvConfig) {
    return api.post(`${endpoints.models}${modelId}/cross-validate/`, cvConfig);
  }

  // Hyperparameter tuning
  async tuneHyperparameters(modelId, tuningConfig) {
    return api.post(`${endpoints.models}${modelId}/tune/`, tuningConfig);
  }

  async getTuningResults(jobId) {
    return api.get(`${endpoints.modelRetrain}jobs/${jobId}/tuning-results/`);
  }

  // Model monitoring
  async getModelHealth(modelId) {
    return api.get(`${endpoints.models}${modelId}/health/`);
  }

  async getModelUsageStats(modelId, params = {}) {
    const url = buildUrl(`${endpoints.models}${modelId}/usage/`, params);
    return api.get(url);
  }

  async setModelAlerts(modelId, alertConfig) {
    return api.post(`${endpoints.models}${modelId}/alerts/`, alertConfig);
  }

  // Batch predictions
  async submitBatchPrediction(modelId, data) {
    return api.post(`${endpoints.models}${modelId}/batch-predict/`, data);
  }

  async getBatchPredictionStatus(jobId) {
    return api.get(`${endpoints.predictions}batch/${jobId}/status/`);
  }

  async getBatchPredictionResults(jobId) {
    return api.get(`${endpoints.predictions}batch/${jobId}/results/`);
  }
}

const mlService = new MLService();
export default mlService;