import api, { endpoints, buildUrl, uploadFile, downloadFile } from './api';

class DataService {
  // Data source operations
  async getDataSources(params = {}) {
    const url = buildUrl(endpoints.dataSources, params);
    return api.get(url);
  }

  async getDataSource(id) {
    return api.get(`${endpoints.dataSources}${id}/`);
  }

  async createDataSource(data) {
    return api.post(endpoints.dataSources, data);
  }

  async updateDataSource(id, data) {
    return api.put(`${endpoints.dataSources}${id}/`, data);
  }

  async deleteDataSource(id) {
    return api.delete(`${endpoints.dataSources}${id}/`);
  }

  async testDataSourceConnection(id) {
    return api.post(`${endpoints.dataSources}${id}/test-connection/`);
  }

  async syncDataSource(id) {
    return api.post(`${endpoints.dataSources}${id}/sync/`);
  }

  // File upload operations
  async uploadFile(file, dataSourceId = null, onProgress = null) {
    let endpoint = endpoints.uploads;
    if (dataSourceId) {
      endpoint = `${endpoints.dataSources}${dataSourceId}/upload/`;
    }
    
    return uploadFile(endpoint, file, onProgress);
  }

  async getUploads(params = {}) {
    const url = buildUrl(endpoints.uploads, params);
    return api.get(url);
  }

  async getUpload(id) {
    return api.get(`${endpoints.uploads}${id}/`);
  }

  async deleteUpload(id) {
    return api.delete(`${endpoints.uploads}${id}/`);
  }

  async retryUpload(id) {
    return api.post(`${endpoints.uploads}${id}/retry/`);
  }

  async cancelUpload(id) {
    return api.post(`${endpoints.uploads}${id}/cancel/`);
  }

  async getUploadProgress(id) {
    return api.get(`${endpoints.uploads}${id}/progress/`);
  }

  // Data validation operations
  async validateData(uploadId) {
    return api.post(`${endpoints.validation}validate/`, { upload_id: uploadId });
  }

  async getValidationErrors(uploadId, params = {}) {
    const url = buildUrl(`${endpoints.validation}errors/`, { upload_id: uploadId, ...params });
    return api.get(url);
  }

  async fixValidationError(errorId, fixData) {
    return api.post(`${endpoints.validation}errors/${errorId}/fix/`, fixData);
  }

  async ignoreValidationError(errorId) {
    return api.post(`${endpoints.validation}errors/${errorId}/ignore/`);
  }

  async getValidationRules() {
    return api.get(`${endpoints.validation}rules/`);
  }

  async createValidationRule(rule) {
    return api.post(`${endpoints.validation}rules/`, rule);
  }

  async updateValidationRule(id, rule) {
    return api.put(`${endpoints.validation}rules/${id}/`, rule);
  }

  async deleteValidationRule(id) {
    return api.delete(`${endpoints.validation}rules/${id}/`);
  }

  // Project data operations
  async getProjectData(params = {}) {
    const url = buildUrl(endpoints.projectData, params);
    return api.get(url);
  }

  async getProjectDataById(id) {
    return api.get(`${endpoints.projectData}${id}/`);
  }

  async createProjectData(data) {
    return api.post(endpoints.projectData, data);
  }

  async updateProjectData(id, data) {
    return api.put(`${endpoints.projectData}${id}/`, data);
  }

  async deleteProjectData(id) {
    return api.delete(`${endpoints.projectData}${id}/`);
  }

  async bulkCreateProjectData(dataArray) {
    return api.post(`${endpoints.projectData}bulk/`, { data: dataArray });
  }

  async exportProjectData(params = {}) {
    const url = buildUrl(`${endpoints.projectData}export/`, params);
    return downloadFile(url, 'project_data.csv');
  }

  // Sales data operations
  async getSalesData(params = {}) {
    const url = buildUrl(endpoints.salesData, params);
    return api.get(url);
  }

  async getSalesDataById(id) {
    return api.get(`${endpoints.salesData}${id}/`);
  }

  async createSalesData(data) {
    return api.post(endpoints.salesData, data);
  }

  async updateSalesData(id, data) {
    return api.put(`${endpoints.salesData}${id}/`, data);
  }

  async deleteSalesData(id) {
    return api.delete(`${endpoints.salesData}${id}/`);
  }

  async bulkCreateSalesData(dataArray) {
    return api.post(`${endpoints.salesData}bulk/`, { data: dataArray });
  }

  async exportSalesData(params = {}) {
    const url = buildUrl(`${endpoints.salesData}export/`, params);
    return downloadFile(url, 'sales_data.csv');
  }

  // Weighbridge data operations
  async getWeighbridgeData(params = {}) {
    const url = buildUrl(endpoints.weighbridgeData, params);
    return api.get(url);
  }

  async getWeighbridgeDataById(id) {
    return api.get(`${endpoints.weighbridgeData}${id}/`);
  }

  async createWeighbridgeData(data) {
    return api.post(endpoints.weighbridgeData, data);
  }

  async updateWeighbridgeData(id, data) {
    return api.put(`${endpoints.weighbridgeData}${id}/`, data);
  }

  async deleteWeighbridgeData(id) {
    return api.delete(`${endpoints.weighbridgeData}${id}/`);
  }

  async bulkCreateWeighbridgeData(dataArray) {
    return api.post(`${endpoints.weighbridgeData}bulk/`, { data: dataArray });
  }

  async exportWeighbridgeData(params = {}) {
    const url = buildUrl(`${endpoints.weighbridgeData}export/`, params);
    return downloadFile(url, 'weighbridge_data.csv');
  }

  // Crush status operations
  async getCrushStatus(params = {}) {
    const url = buildUrl(endpoints.crushStatus, params);
    return api.get(url);
  }

  async getCrushStatusById(id) {
    return api.get(`${endpoints.crushStatus}${id}/`);
  }

  async createCrushStatus(data) {
    return api.post(endpoints.crushStatus, data);
  }

  async updateCrushStatus(id, data) {
    return api.put(`${endpoints.crushStatus}${id}/`, data);
  }

  async deleteCrushStatus(id) {
    return api.delete(`${endpoints.crushStatus}${id}/`);
  }

  async bulkCreateCrushStatus(dataArray) {
    return api.post(`${endpoints.crushStatus}bulk/`, { data: dataArray });
  }

  async exportCrushStatus(params = {}) {
    const url = buildUrl(`${endpoints.crushStatus}export/`, params);
    return downloadFile(url, 'crush_status.csv');
  }

  // Data transformation operations
  async getTransformations(params = {}) {
    const url = buildUrl(`${endpoints.dataSources}transformations/`, params);
    return api.get(url);
  }

  async createTransformation(data) {
    return api.post(`${endpoints.dataSources}transformations/`, data);
  }

  async updateTransformation(id, data) {
    return api.put(`${endpoints.dataSources}transformations/${id}/`, data);
  }

  async deleteTransformation(id) {
    return api.delete(`${endpoints.dataSources}transformations/${id}/`);
  }

  async applyTransformation(id, dataId) {
    return api.post(`${endpoints.dataSources}transformations/${id}/apply/`, { data_id: dataId });
  }

  // Data quality operations
  async getDataQualityReport(dataSourceId) {
    return api.get(`${endpoints.dataSources}${dataSourceId}/quality-report/`);
  }

  async getDataProfile(dataSourceId) {
    return api.get(`${endpoints.dataSources}${dataSourceId}/profile/`);
  }

  async getDataLineage(dataId) {
    return api.get(`${endpoints.dataSources}lineage/${dataId}/`);
  }

  // Data preview operations
  async previewData(uploadId, params = {}) {
    const url = buildUrl(`${endpoints.uploads}${uploadId}/preview/`, params);
    return api.get(url);
  }

  async previewDataSource(dataSourceId, params = {}) {
    const url = buildUrl(`${endpoints.dataSources}${dataSourceId}/preview/`, params);
    return api.get(url);
  }

  // Data schema operations
  async getDataSchema(dataSourceId) {
    return api.get(`${endpoints.dataSources}${dataSourceId}/schema/`);
  }

  async updateDataSchema(dataSourceId, schema) {
    return api.put(`${endpoints.dataSources}${dataSourceId}/schema/`, schema);
  }

  async inferDataSchema(uploadId) {
    return api.post(`${endpoints.uploads}${uploadId}/infer-schema/`);
  }

  // Bulk operations
  async bulkDelete(type, ids) {
    const endpoint = this.getEndpointByType(type);
    return api.post(`${endpoint}bulk-delete/`, { ids });
  }

  async bulkUpdate(type, updates) {
    const endpoint = this.getEndpointByType(type);
    return api.post(`${endpoint}bulk-update/`, { updates });
  }

  // Helper method to get endpoint by data type
  getEndpointByType(type) {
    const typeMap = {
      'project': endpoints.projectData,
      'sales': endpoints.salesData,
      'weighbridge': endpoints.weighbridgeData,
      'crush': endpoints.crushStatus,
    };
    return typeMap[type] || endpoints.dataSources;
  }
}

const dataService = new DataService();
export default dataService;