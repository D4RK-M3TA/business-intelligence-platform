import api, { endpoints, buildUrl } from './api';

class DashboardService {
  // Dashboard operations
  async getDashboards(params = {}) {
    const url = buildUrl(endpoints.dashboards, params);
    return api.get(url);
  }

  async getDashboard(id) {
    return api.get(`${endpoints.dashboards}${id}/`);
  }

  async createDashboard(data) {
    return api.post(endpoints.dashboards, data);
  }

  async updateDashboard(id, data) {
    return api.put(`${endpoints.dashboards}${id}/`, data);
  }

  async deleteDashboard(id) {
    return api.delete(`${endpoints.dashboards}${id}/`);
  }

  async duplicateDashboard(id) {
    return api.post(`${endpoints.dashboards}${id}/duplicate/`);
  }

  async shareDashboard(id, shareData) {
    return api.post(`${endpoints.dashboards}${id}/share/`, shareData);
  }

  async exportDashboard(id, format = 'pdf') {
    return api.get(`${endpoints.dashboards}${id}/export/`, {
      params: { format },
      responseType: 'blob'
    });
  }

  // Widget operations
  async getWidgets(params = {}) {
    const url = buildUrl(endpoints.widgets, params);
    return api.get(url);
  }

  async getWidget(id) {
    return api.get(`${endpoints.widgets}${id}/`);
  }

  async createWidget(data) {
    return api.post(endpoints.widgets, data);
  }

  async updateWidget(id, data) {
    return api.put(`${endpoints.widgets}${id}/`, data);
  }

  async deleteWidget(id) {
    return api.delete(`${endpoints.widgets}${id}/`);
  }

  async duplicateWidget(id) {
    return api.post(`${endpoints.widgets}${id}/duplicate/`);
  }

  async getWidgetData(id, params = {}) {
    const url = buildUrl(`${endpoints.widgets}${id}/data/`, params);
    return api.get(url);
  }

  async refreshWidgetData(id) {
    return api.post(`${endpoints.widgets}${id}/refresh/`);
  }

  // KPI operations
  async getKPIs(params = {}) {
    const url = buildUrl(endpoints.kpis, params);
    return api.get(url);
  }

  async getKPI(id) {
    return api.get(`${endpoints.kpis}${id}/`);
  }

  async createKPI(data) {
    return api.post(endpoints.kpis, data);
  }

  async updateKPI(id, data) {
    return api.put(`${endpoints.kpis}${id}/`, data);
  }

  async deleteKPI(id) {
    return api.delete(`${endpoints.kpis}${id}/`);
  }

  async getKPIHistory(id, params = {}) {
    const url = buildUrl(`${endpoints.kpis}${id}/history/`, params);
    return api.get(url);
  }

  async calculateKPI(id) {
    return api.post(`${endpoints.kpis}${id}/calculate/`);
  }

  // Dashboard templates
  async getDashboardTemplates() {
    return api.get(`${endpoints.dashboards}templates/`);
  }

  async createDashboardFromTemplate(templateId, data) {
    return api.post(`${endpoints.dashboards}from-template/`, {
      template_id: templateId,
      ...data
    });
  }

  // Dashboard layout operations
  async updateDashboardLayout(id, layout) {
    return api.put(`${endpoints.dashboards}${id}/layout/`, { layout });
  }

  async saveDashboardLayout(id, layout) {
    return api.post(`${endpoints.dashboards}${id}/save-layout/`, { layout });
  }

  // Widget library
  async getWidgetLibrary() {
    return api.get(`${endpoints.widgets}library/`);
  }

  async addToWidgetLibrary(widgetId) {
    return api.post(`${endpoints.widgets}${widgetId}/add-to-library/`);
  }

  async removeFromWidgetLibrary(widgetId) {
    return api.delete(`${endpoints.widgets}${widgetId}/remove-from-library/`);
  }

  // Dashboard filters
  async getDashboardFilters(dashboardId) {
    return api.get(`${endpoints.dashboards}${dashboardId}/filters/`);
  }

  async updateDashboardFilters(dashboardId, filters) {
    return api.put(`${endpoints.dashboards}${dashboardId}/filters/`, { filters });
  }

  // Real-time data
  async subscribeToRealTimeUpdates(dashboardId) {
    // This would typically use WebSocket connection
    // For now, we'll use polling
    return api.post(`${endpoints.dashboards}${dashboardId}/subscribe/`);
  }

  async unsubscribeFromRealTimeUpdates(dashboardId) {
    return api.post(`${endpoints.dashboards}${dashboardId}/unsubscribe/`);
  }

  // Dashboard permissions
  async getDashboardPermissions(dashboardId) {
    return api.get(`${endpoints.dashboards}${dashboardId}/permissions/`);
  }

  async updateDashboardPermissions(dashboardId, permissions) {
    return api.put(`${endpoints.dashboards}${dashboardId}/permissions/`, permissions);
  }

  // Dashboard comments/annotations
  async getDashboardComments(dashboardId) {
    return api.get(`${endpoints.dashboards}${dashboardId}/comments/`);
  }

  async addDashboardComment(dashboardId, comment) {
    return api.post(`${endpoints.dashboards}${dashboardId}/comments/`, comment);
  }

  async updateDashboardComment(dashboardId, commentId, comment) {
    return api.put(`${endpoints.dashboards}${dashboardId}/comments/${commentId}/`, comment);
  }

  async deleteDashboardComment(dashboardId, commentId) {
    return api.delete(`${endpoints.dashboards}${dashboardId}/comments/${commentId}/`);
  }
}

const dashboardService = new DashboardService();
export default dashboardService;