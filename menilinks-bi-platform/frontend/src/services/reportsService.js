import api, { endpoints, buildUrl, downloadFile } from './api';

class ReportsService {
  // Report management
  async getReports(params = {}) {
    const url = buildUrl(endpoints.reports, params);
    return api.get(url);
  }

  async getReport(id) {
    return api.get(`${endpoints.reports}${id}/`);
  }

  async createReport(data) {
    return api.post(endpoints.reports, data);
  }

  async updateReport(id, data) {
    return api.put(`${endpoints.reports}${id}/`, data);
  }

  async deleteReport(id) {
    return api.delete(`${endpoints.reports}${id}/`);
  }

  async duplicateReport(id) {
    return api.post(`${endpoints.reports}${id}/duplicate/`);
  }

  // Report generation
  async generateReport(id, params = {}) {
    return api.post(`${endpoints.reports}${id}/generate/`, params);
  }

  async generateReportPreview(id, params = {}) {
    return api.post(`${endpoints.reports}${id}/preview/`, params);
  }

  async downloadReport(id, format = 'pdf', params = {}) {
    const url = buildUrl(`${endpoints.reports}${id}/download/`, { format, ...params });
    return downloadFile(url, `report_${id}.${format}`);
  }

  async emailReport(id, emailData) {
    return api.post(`${endpoints.reports}${id}/email/`, emailData);
  }

  // Report instances
  async getReportInstances(params = {}) {
    const url = buildUrl(endpoints.reportInstances, params);
    return api.get(url);
  }

  async getReportInstance(id) {
    return api.get(`${endpoints.reportInstances}${id}/`);
  }

  async deleteReportInstance(id) {
    return api.delete(`${endpoints.reportInstances}${id}/`);
  }

  async downloadReportInstance(id) {
    return downloadFile(`${endpoints.reportInstances}${id}/download/`);
  }

  async getReportInstancesByReport(reportId, params = {}) {
    const url = buildUrl(`${endpoints.reports}${reportId}/instances/`, params);
    return api.get(url);
  }

  // Scheduled reports
  async getScheduledReports(params = {}) {
    const url = buildUrl(endpoints.scheduledReports, params);
    return api.get(url);
  }

  async scheduleReport(reportId, scheduleData) {
    return api.post(`${endpoints.reports}${reportId}/schedule/`, scheduleData);
  }

  async updateReportSchedule(reportId, scheduleData) {
    return api.put(`${endpoints.reports}${reportId}/schedule/`, scheduleData);
  }

  async deleteReportSchedule(reportId) {
    return api.delete(`${endpoints.reports}${reportId}/schedule/`);
  }

  async pauseReportSchedule(reportId) {
    return api.post(`${endpoints.reports}${reportId}/schedule/pause/`);
  }

  async resumeReportSchedule(reportId) {
    return api.post(`${endpoints.reports}${reportId}/schedule/resume/`);
  }

  async getReportScheduleHistory(reportId, params = {}) {
    const url = buildUrl(`${endpoints.reports}${reportId}/schedule/history/`, params);
    return api.get(url);
  }

  // Report templates
  async getReportTemplates() {
    return api.get(`${endpoints.reports}templates/`);
  }

  async getReportTemplate(id) {
    return api.get(`${endpoints.reports}templates/${id}/`);
  }

  async createReportTemplate(data) {
    return api.post(`${endpoints.reports}templates/`, data);
  }

  async updateReportTemplate(id, data) {
    return api.put(`${endpoints.reports}templates/${id}/`, data);
  }

  async deleteReportTemplate(id) {
    return api.delete(`${endpoints.reports}templates/${id}/`);
  }

  async createReportFromTemplate(templateId, data) {
    return api.post(`${endpoints.reports}from-template/`, {
      template_id: templateId,
      ...data
    });
  }

  // Report sharing and permissions
  async shareReport(id, shareData) {
    return api.post(`${endpoints.reports}${id}/share/`, shareData);
  }

  async getReportPermissions(id) {
    return api.get(`${endpoints.reports}${id}/permissions/`);
  }

  async updateReportPermissions(id, permissions) {
    return api.put(`${endpoints.reports}${id}/permissions/`, permissions);
  }

  async getSharedReports(params = {}) {
    const url = buildUrl(`${endpoints.reports}shared/`, params);
    return api.get(url);
  }

  // Report analytics
  async getReportAnalytics(id, params = {}) {
    const url = buildUrl(`${endpoints.reports}${id}/analytics/`, params);
    return api.get(url);
  }

  async getReportUsageStats(params = {}) {
    const url = buildUrl(`${endpoints.reports}usage-stats/`, params);
    return api.get(url);
  }

  async getPopularReports(params = {}) {
    const url = buildUrl(`${endpoints.reports}popular/`, params);
    return api.get(url);
  }

  // Report data sources
  async getReportDataSources(id) {
    return api.get(`${endpoints.reports}${id}/data-sources/`);
  }

  async updateReportDataSources(id, dataSources) {
    return api.put(`${endpoints.reports}${id}/data-sources/`, { data_sources: dataSources });
  }

  async validateReportDataSources(id) {
    return api.post(`${endpoints.reports}${id}/validate-data-sources/`);
  }

  // Report parameters
  async getReportParameters(id) {
    return api.get(`${endpoints.reports}${id}/parameters/`);
  }

  async updateReportParameters(id, parameters) {
    return api.put(`${endpoints.reports}${id}/parameters/`, { parameters });
  }

  async getReportParameterOptions(id, parameterName) {
    return api.get(`${endpoints.reports}${id}/parameters/${parameterName}/options/`);
  }

  // Report formats and layouts
  async getReportFormats() {
    return api.get(`${endpoints.reports}formats/`);
  }

  async getReportLayouts() {
    return api.get(`${endpoints.reports}layouts/`);
  }

  async updateReportLayout(id, layout) {
    return api.put(`${endpoints.reports}${id}/layout/`, layout);
  }

  // Report comments and annotations
  async getReportComments(id) {
    return api.get(`${endpoints.reports}${id}/comments/`);
  }

  async addReportComment(id, comment) {
    return api.post(`${endpoints.reports}${id}/comments/`, comment);
  }

  async updateReportComment(id, commentId, comment) {
    return api.put(`${endpoints.reports}${id}/comments/${commentId}/`, comment);
  }

  async deleteReportComment(id, commentId) {
    return api.delete(`${endpoints.reports}${id}/comments/${commentId}/`);
  }

  // Report versioning
  async getReportVersions(id) {
    return api.get(`${endpoints.reports}${id}/versions/`);
  }

  async createReportVersion(id, versionData) {
    return api.post(`${endpoints.reports}${id}/versions/`, versionData);
  }

  async restoreReportVersion(id, versionId) {
    return api.post(`${endpoints.reports}${id}/versions/${versionId}/restore/`);
  }

  async compareReportVersions(id, versionId1, versionId2) {
    return api.get(`${endpoints.reports}${id}/versions/compare/`, {
      params: { version1: versionId1, version2: versionId2 }
    });
  }

  // Report export and import
  async exportReport(id, format = 'json') {
    return downloadFile(`${endpoints.reports}${id}/export/`, `report_${id}.${format}`, {
      params: { format }
    });
  }

  async importReport(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    return api.post(`${endpoints.reports}import/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  }

  // Report subscriptions
  async subscribeToReport(id, subscriptionData) {
    return api.post(`${endpoints.reports}${id}/subscribe/`, subscriptionData);
  }

  async unsubscribeFromReport(id) {
    return api.delete(`${endpoints.reports}${id}/subscribe/`);
  }

  async getReportSubscriptions(id) {
    return api.get(`${endpoints.reports}${id}/subscriptions/`);
  }

  async updateReportSubscription(id, subscriptionData) {
    return api.put(`${endpoints.reports}${id}/subscribe/`, subscriptionData);
  }

  // Bulk operations
  async bulkGenerateReports(reportIds, params = {}) {
    return api.post(`${endpoints.reports}bulk-generate/`, {
      report_ids: reportIds,
      ...params
    });
  }

  async bulkDeleteReports(reportIds) {
    return api.post(`${endpoints.reports}bulk-delete/`, { report_ids: reportIds });
  }

  async bulkScheduleReports(reportIds, scheduleData) {
    return api.post(`${endpoints.reports}bulk-schedule/`, {
      report_ids: reportIds,
      schedule: scheduleData
    });
  }
}

const reportsService = new ReportsService();
export default reportsService;