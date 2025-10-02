import api, { endpoints, buildUrl, downloadFile } from './api';

class ChatService {
  // Chat sessions
  async getChatSessions(params = {}) {
    const url = buildUrl(endpoints.chat.sessions, params);
    return api.get(url);
  }

  async getChatSession(id) {
    return api.get(`${endpoints.chat.sessions}${id}/`);
  }

  async createChatSession(data = {}) {
    return api.post(endpoints.chat.sessions, data);
  }

  async updateChatSession(id, data) {
    return api.put(`${endpoints.chat.sessions}${id}/`, data);
  }

  async deleteChatSession(id) {
    return api.delete(`${endpoints.chat.sessions}${id}/`);
  }

  async archiveChatSession(id) {
    return api.post(`${endpoints.chat.sessions}${id}/archive/`);
  }

  async restoreChatSession(id) {
    return api.post(`${endpoints.chat.sessions}${id}/restore/`);
  }

  // Messages
  async sendMessage(sessionId, message, messageType = 'text') {
    return api.post(endpoints.chat.messages, {
      session_id: sessionId,
      message,
      message_type: messageType,
      timestamp: new Date().toISOString()
    });
  }

  async getMessages(sessionId, params = {}) {
    const url = buildUrl(endpoints.chat.messages, { session_id: sessionId, ...params });
    return api.get(url);
  }

  async getMessage(id) {
    return api.get(`${endpoints.chat.messages}${id}/`);
  }

  async updateMessage(id, data) {
    return api.put(`${endpoints.chat.messages}${id}/`, data);
  }

  async deleteMessage(id) {
    return api.delete(`${endpoints.chat.messages}${id}/`);
  }

  async markMessageAsRead(id) {
    return api.post(`${endpoints.chat.messages}${id}/read/`);
  }

  async markMessagesAsRead(messageIds) {
    return api.post(`${endpoints.chat.messages}mark-read/`, { message_ids: messageIds });
  }

  // Chat interactions
  async askQuestion(sessionId, question, context = {}) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/ask/`, {
      question,
      context,
      timestamp: new Date().toISOString()
    });
  }

  async getQuickResponse(sessionId, query) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/quick-response/`, {
      query,
      timestamp: new Date().toISOString()
    });
  }

  async regenerateResponse(messageId) {
    return api.post(`${endpoints.chat.messages}${messageId}/regenerate/`);
  }

  async rateResponse(messageId, rating, feedback = '') {
    return api.post(`${endpoints.chat.messages}${messageId}/rate/`, {
      rating,
      feedback
    });
  }

  // Suggested questions
  async getSuggestedQuestions(sessionId = null, context = {}) {
    const params = sessionId ? { session_id: sessionId, ...context } : context;
    const url = buildUrl(endpoints.chat.suggestions, params);
    return api.get(url);
  }

  async getPopularQuestions(params = {}) {
    const url = buildUrl(`${endpoints.chat.suggestions}popular/`, params);
    return api.get(url);
  }

  async getContextualSuggestions(sessionId, lastMessage) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/contextual-suggestions/`, {
      last_message: lastMessage
    });
  }

  // Chat analytics and insights
  async getChatAnalytics(params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}analytics/`, params);
    return api.get(url);
  }

  async getChatInsights(sessionId) {
    return api.get(`${endpoints.chat.sessions}${sessionId}/insights/`);
  }

  async getChatTrends(params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}trends/`, params);
    return api.get(url);
  }

  async getUserChatStats(params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}user-stats/`, params);
    return api.get(url);
  }

  // Chat export and sharing
  async exportChatHistory(sessionId, format = 'json') {
    const url = `${endpoints.chat.export}${sessionId}/`;
    return downloadFile(url, `chat_${sessionId}.${format}`, {
      params: { format }
    });
  }

  async exportAllChats(format = 'json', params = {}) {
    const url = buildUrl(endpoints.chat.export, { format, ...params });
    return downloadFile(url, `all_chats.${format}`);
  }

  async shareChatSession(sessionId, shareData) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/share/`, shareData);
  }

  async getChatShareLink(sessionId) {
    return api.get(`${endpoints.chat.sessions}${sessionId}/share-link/`);
  }

  // Chat search and filtering
  async searchMessages(query, params = {}) {
    const url = buildUrl(`${endpoints.chat.messages}search/`, { q: query, ...params });
    return api.get(url);
  }

  async searchSessions(query, params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}search/`, { q: query, ...params });
    return api.get(url);
  }

  async getMessagesByKeyword(keyword, params = {}) {
    const url = buildUrl(`${endpoints.chat.messages}by-keyword/`, { keyword, ...params });
    return api.get(url);
  }

  // Chat templates and shortcuts
  async getChatTemplates() {
    return api.get(`${endpoints.chat.sessions}templates/`);
  }

  async createChatTemplate(template) {
    return api.post(`${endpoints.chat.sessions}templates/`, template);
  }

  async updateChatTemplate(id, template) {
    return api.put(`${endpoints.chat.sessions}templates/${id}/`, template);
  }

  async deleteChatTemplate(id) {
    return api.delete(`${endpoints.chat.sessions}templates/${id}/`);
  }

  async createSessionFromTemplate(templateId, data = {}) {
    return api.post(`${endpoints.chat.sessions}from-template/`, {
      template_id: templateId,
      ...data
    });
  }

  // Chat shortcuts and quick actions
  async getQuickActions() {
    return api.get(`${endpoints.chat.sessions}quick-actions/`);
  }

  async executeQuickAction(actionId, sessionId, params = {}) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/quick-action/`, {
      action_id: actionId,
      ...params
    });
  }

  async getShortcuts() {
    return api.get(`${endpoints.chat.sessions}shortcuts/`);
  }

  async createShortcut(shortcut) {
    return api.post(`${endpoints.chat.sessions}shortcuts/`, shortcut);
  }

  // Chat preferences and settings
  async getChatSettings() {
    return api.get(`${endpoints.chat.sessions}settings/`);
  }

  async updateChatSettings(settings) {
    return api.put(`${endpoints.chat.sessions}settings/`, settings);
  }

  async getChatPreferences() {
    return api.get(`${endpoints.chat.sessions}preferences/`);
  }

  async updateChatPreferences(preferences) {
    return api.put(`${endpoints.chat.sessions}preferences/`, preferences);
  }

  // Real-time chat features
  async startTyping(sessionId) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/typing/start/`);
  }

  async stopTyping(sessionId) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/typing/stop/`);
  }

  async getTypingStatus(sessionId) {
    return api.get(`${endpoints.chat.sessions}${sessionId}/typing/`);
  }

  // Chat feedback and improvement
  async submitChatFeedback(sessionId, feedback) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/feedback/`, feedback);
  }

  async reportIssue(sessionId, issue) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/report-issue/`, issue);
  }

  async suggestImprovement(sessionId, suggestion) {
    return api.post(`${endpoints.chat.sessions}${sessionId}/suggest-improvement/`, suggestion);
  }

  // Chat knowledge base integration
  async searchKnowledgeBase(query, params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}knowledge-base/search/`, { q: query, ...params });
    return api.get(url);
  }

  async getKnowledgeBaseArticle(articleId) {
    return api.get(`${endpoints.chat.sessions}knowledge-base/articles/${articleId}/`);
  }

  async getRelatedArticles(sessionId, messageId) {
    return api.get(`${endpoints.chat.sessions}${sessionId}/messages/${messageId}/related-articles/`);
  }

  // Chat bot training and customization
  async trainChatBot(trainingData) {
    return api.post(`${endpoints.chat.sessions}train/`, trainingData);
  }

  async getChatBotConfig() {
    return api.get(`${endpoints.chat.sessions}bot-config/`);
  }

  async updateChatBotConfig(config) {
    return api.put(`${endpoints.chat.sessions}bot-config/`, config);
  }

  async getChatBotPerformance(params = {}) {
    const url = buildUrl(`${endpoints.chat.sessions}bot-performance/`, params);
    return api.get(url);
  }

  // Bulk operations
  async bulkDeleteSessions(sessionIds) {
    return api.post(`${endpoints.chat.sessions}bulk-delete/`, { session_ids: sessionIds });
  }

  async bulkArchiveSessions(sessionIds) {
    return api.post(`${endpoints.chat.sessions}bulk-archive/`, { session_ids: sessionIds });
  }

  async bulkExportSessions(sessionIds, format = 'json') {
    return api.post(`${endpoints.chat.sessions}bulk-export/`, {
      session_ids: sessionIds,
      format
    });
  }
}

const chatService = new ChatService();
export default chatService;