import api, { endpoints, buildUrl } from './api';

class AlertsService {
  // Alert management
  async getAlerts(params = {}) {
    const url = buildUrl(endpoints.alerts, params);
    return api.get(url);
  }

  async getAlert(id) {
    return api.get(`${endpoints.alerts}${id}/`);
  }

  async createAlert(data) {
    return api.post(endpoints.alerts, data);
  }

  async updateAlert(id, data) {
    return api.put(`${endpoints.alerts}${id}/`, data);
  }

  async deleteAlert(id) {
    return api.delete(`${endpoints.alerts}${id}/`);
  }

  async duplicateAlert(id) {
    return api.post(`${endpoints.alerts}${id}/duplicate/`);
  }

  // Alert status management
  async acknowledgeAlert(id, acknowledgmentData = {}) {
    return api.post(`${endpoints.alerts}${id}/acknowledge/`, acknowledgmentData);
  }

  async resolveAlert(id, resolutionData = {}) {
    return api.post(`${endpoints.alerts}${id}/resolve/`, resolutionData);
  }

  async snoozeAlert(id, snoozeData) {
    return api.post(`${endpoints.alerts}${id}/snooze/`, snoozeData);
  }

  async escalateAlert(id, escalationData) {
    return api.post(`${endpoints.alerts}${id}/escalate/`, escalationData);
  }

  // Alert testing
  async testAlert(id) {
    return api.post(`${endpoints.alerts}${id}/test/`);
  }

  async testAlertCondition(alertData) {
    return api.post(`${endpoints.alerts}test-condition/`, alertData);
  }

  // Alert instances
  async getAlertInstances(params = {}) {
    const url = buildUrl(endpoints.alertInstances, params);
    return api.get(url);
  }

  async getAlertInstance(id) {
    return api.get(`${endpoints.alertInstances}${id}/`);
  }

  async getAlertInstancesByAlert(alertId, params = {}) {
    const url = buildUrl(`${endpoints.alerts}${alertId}/instances/`, params);
    return api.get(url);
  }

  async acknowledgeAlertInstance(id, acknowledgmentData = {}) {
    return api.post(`${endpoints.alertInstances}${id}/acknowledge/`, acknowledgmentData);
  }

  async resolveAlertInstance(id, resolutionData = {}) {
    return api.post(`${endpoints.alertInstances}${id}/resolve/`, resolutionData);
  }

  // Active alerts
  async getActiveAlerts(params = {}) {
    const url = buildUrl(endpoints.activeAlerts, params);
    return api.get(url);
  }

  async getActiveAlertsCount() {
    return api.get(`${endpoints.activeAlerts}count/`);
  }

  async getActiveAlertsByPriority() {
    return api.get(`${endpoints.activeAlerts}by-priority/`);
  }

  async getActiveAlertsByCategory() {
    return api.get(`${endpoints.activeAlerts}by-category/`);
  }

  // Alert rules and conditions
  async getAlertRules() {
    return api.get(`${endpoints.alerts}rules/`);
  }

  async createAlertRule(rule) {
    return api.post(`${endpoints.alerts}rules/`, rule);
  }

  async updateAlertRule(id, rule) {
    return api.put(`${endpoints.alerts}rules/${id}/`, rule);
  }

  async deleteAlertRule(id) {
    return api.delete(`${endpoints.alerts}rules/${id}/`);
  }

  async validateAlertRule(rule) {
    return api.post(`${endpoints.alerts}rules/validate/`, rule);
  }

  // Alert channels and notifications
  async getAlertChannels() {
    return api.get(`${endpoints.alerts}channels/`);
  }

  async createAlertChannel(channel) {
    return api.post(`${endpoints.alerts}channels/`, channel);
  }

  async updateAlertChannel(id, channel) {
    return api.put(`${endpoints.alerts}channels/${id}/`, channel);
  }

  async deleteAlertChannel(id) {
    return api.delete(`${endpoints.alerts}channels/${id}/`);
  }

  async testAlertChannel(id) {
    return api.post(`${endpoints.alerts}channels/${id}/test/`);
  }

  // Alert templates
  async getAlertTemplates() {
    return api.get(`${endpoints.alerts}templates/`);
  }

  async getAlertTemplate(id) {
    return api.get(`${endpoints.alerts}templates/${id}/`);
  }

  async createAlertTemplate(template) {
    return api.post(`${endpoints.alerts}templates/`, template);
  }

  async updateAlertTemplate(id, template) {
    return api.put(`${endpoints.alerts}templates/${id}/`, template);
  }

  async deleteAlertTemplate(id) {
    return api.delete(`${endpoints.alerts}templates/${id}/`);
  }

  async createAlertFromTemplate(templateId, data) {
    return api.post(`${endpoints.alerts}from-template/`, {
      template_id: templateId,
      ...data
    });
  }

  // Alert analytics and reporting
  async getAlertAnalytics(params = {}) {
    const url = buildUrl(`${endpoints.alerts}analytics/`, params);
    return api.get(url);
  }

  async getAlertTrends(params = {}) {
    const url = buildUrl(`${endpoints.alerts}trends/`, params);
    return api.get(url);
  }

  async getAlertPerformanceMetrics(params = {}) {
    const url = buildUrl(`${endpoints.alerts}performance/`, params);
    return api.get(url);
  }

  async getAlertResponseTimes(params = {}) {
    const url = buildUrl(`${endpoints.alerts}response-times/`, params);
    return api.get(url);
  }

  // Alert subscriptions
  async subscribeToAlert(alertId, subscriptionData) {
    return api.post(`${endpoints.alerts}${alertId}/subscribe/`, subscriptionData);
  }

  async unsubscribeFromAlert(alertId) {
    return api.delete(`${endpoints.alerts}${alertId}/subscribe/`);
  }

  async getAlertSubscriptions(alertId) {
    return api.get(`${endpoints.alerts}${alertId}/subscriptions/`);
  }

  async updateAlertSubscription(alertId, subscriptionData) {
    return api.put(`${endpoints.alerts}${alertId}/subscribe/`, subscriptionData);
  }

  // Alert groups and categories
  async getAlertGroups() {
    return api.get(`${endpoints.alerts}groups/`);
  }

  async createAlertGroup(group) {
    return api.post(`${endpoints.alerts}groups/`, group);
  }

  async updateAlertGroup(id, group) {
    return api.put(`${endpoints.alerts}groups/${id}/`, group);
  }

  async deleteAlertGroup(id) {
    return api.delete(`${endpoints.alerts}groups/${id}/`);
  }

  async getAlertCategories() {
    return api.get(`${endpoints.alerts}categories/`);
  }

  // Alert maintenance and scheduling
  async scheduleAlertMaintenance(alertId, maintenanceData) {
    return api.post(`${endpoints.alerts}${alertId}/maintenance/`, maintenanceData);
  }

  async getAlertMaintenance(alertId) {
    return api.get(`${endpoints.alerts}${alertId}/maintenance/`);
  }

  async cancelAlertMaintenance(alertId) {
    return api.delete(`${endpoints.alerts}${alertId}/maintenance/`);
  }

  // Alert history and audit
  async getAlertHistory(alertId, params = {}) {
    const url = buildUrl(`${endpoints.alerts}${alertId}/history/`, params);
    return api.get(url);
  }

  async getAlertAuditLog(params = {}) {
    const url = buildUrl(`${endpoints.alerts}audit/`, params);
    return api.get(url);
  }

  // Bulk operations
  async bulkAcknowledgeAlerts(alertIds, acknowledgmentData = {}) {
    return api.post(`${endpoints.alerts}bulk-acknowledge/`, {
      alert_ids: alertIds,
      ...acknowledgmentData
    });
  }

  async bulkResolveAlerts(alertIds, resolutionData = {}) {
    return api.post(`${endpoints.alerts}bulk-resolve/`, {
      alert_ids: alertIds,
      ...resolutionData
    });
  }

  async bulkDeleteAlerts(alertIds) {
    return api.post(`${endpoints.alerts}bulk-delete/`, { alert_ids: alertIds });
  }

  async bulkUpdateAlerts(alertIds, updateData) {
    return api.post(`${endpoints.alerts}bulk-update/`, {
      alert_ids: alertIds,
      ...updateData
    });
  }

  // Alert dashboard and widgets
  async getAlertDashboardData() {
    return api.get(`${endpoints.alerts}dashboard/`);
  }

  async getAlertWidgetData(widgetType, params = {}) {
    const url = buildUrl(`${endpoints.alerts}widgets/${widgetType}/`, params);
    return api.get(url);
  }

  // Real-time alert monitoring
  async getAlertUpdates(lastUpdateTime = null) {
    const params = lastUpdateTime ? { since: lastUpdateTime } : {};
    const url = buildUrl(`${endpoints.alerts}updates/`, params);
    return api.get(url);
  }

  async markAlertsAsRead(alertIds) {
    return api.post(`${endpoints.alerts}mark-read/`, { alert_ids: alertIds });
  }

  async getUnreadAlertsCount() {
    return api.get(`${endpoints.alerts}unread-count/`);
  }
}

const alertsService = new AlertsService();
export default alertsService;