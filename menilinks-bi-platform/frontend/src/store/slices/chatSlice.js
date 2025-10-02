import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import chatService from '../../services/chatService';

// Async thunks
export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, sessionId }, { rejectWithValue }) => {
    try {
      const response = await chatService.sendMessage(message, sessionId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to send message');
    }
  }
);

export const fetchChatHistory = createAsyncThunk(
  'chat/fetchChatHistory',
  async (sessionId, { rejectWithValue }) => {
    try {
      const response = await chatService.getChatHistory(sessionId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch chat history');
    }
  }
);

export const createChatSession = createAsyncThunk(
  'chat/createChatSession',
  async (sessionData, { rejectWithValue }) => {
    try {
      const response = await chatService.createChatSession(sessionData);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to create chat session');
    }
  }
);

export const fetchChatSessions = createAsyncThunk(
  'chat/fetchChatSessions',
  async (_, { rejectWithValue }) => {
    try {
      const response = await chatService.getChatSessions();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch chat sessions');
    }
  }
);

export const deleteChatSession = createAsyncThunk(
  'chat/deleteChatSession',
  async (sessionId, { rejectWithValue }) => {
    try {
      await chatService.deleteChatSession(sessionId);
      return sessionId;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to delete chat session');
    }
  }
);

export const updateChatSession = createAsyncThunk(
  'chat/updateChatSession',
  async ({ sessionId, data }, { rejectWithValue }) => {
    try {
      const response = await chatService.updateChatSession(sessionId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to update chat session');
    }
  }
);

export const getSuggestedQuestions = createAsyncThunk(
  'chat/getSuggestedQuestions',
  async (context, { rejectWithValue }) => {
    try {
      const response = await chatService.getSuggestedQuestions(context);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to get suggested questions');
    }
  }
);

export const exportChatHistory = createAsyncThunk(
  'chat/exportChatHistory',
  async (sessionId, { rejectWithValue }) => {
    try {
      const response = await chatService.exportChatHistory(sessionId);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to export chat history');
    }
  }
);

const initialState = {
  messages: [],
  sessions: [],
  currentSession: null,
  suggestedQuestions: [],
  loading: false,
  sendingMessage: false,
  sessionsLoading: false,
  suggestionsLoading: false,
  exportLoading: false,
  error: null,
  sendError: null,
  sessionsError: null,
  suggestionsError: null,
  exportError: null,
  isTyping: false,
  connectionStatus: 'disconnected', // disconnected, connecting, connected
  unreadCount: 0,
};

const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.sendError = null;
      state.sessionsError = null;
      state.suggestionsError = null;
      state.exportError = null;
    },
    setCurrentSession: (state, action) => {
      state.currentSession = action.payload;
      // Clear messages when switching sessions
      state.messages = [];
    },
    clearCurrentSession: (state) => {
      state.currentSession = null;
      state.messages = [];
    },
    addMessage: (state, action) => {
      state.messages.push(action.payload);
      // Update unread count if message is from bot and user is not in current session
      if (action.payload.sender === 'bot' && !action.payload.isRead) {
        state.unreadCount += 1;
      }
    },
    updateMessage: (state, action) => {
      const { messageId, updates } = action.payload;
      const messageIndex = state.messages.findIndex(m => m.id === messageId);
      if (messageIndex !== -1) {
        state.messages[messageIndex] = { ...state.messages[messageIndex], ...updates };
      }
    },
    markMessageAsRead: (state, action) => {
      const messageId = action.payload;
      const message = state.messages.find(m => m.id === messageId);
      if (message && !message.isRead) {
        message.isRead = true;
        if (message.sender === 'bot') {
          state.unreadCount = Math.max(0, state.unreadCount - 1);
        }
      }
    },
    markAllMessagesAsRead: (state) => {
      state.messages.forEach(message => {
        if (!message.isRead && message.sender === 'bot') {
          message.isRead = true;
        }
      });
      state.unreadCount = 0;
    },
    setIsTyping: (state, action) => {
      state.isTyping = action.payload;
    },
    setConnectionStatus: (state, action) => {
      state.connectionStatus = action.payload;
    },
    clearMessages: (state) => {
      state.messages = [];
    },
    clearSuggestedQuestions: (state) => {
      state.suggestedQuestions = [];
    },
    updateUnreadCount: (state, action) => {
      state.unreadCount = action.payload;
    },
    // WebSocket message handlers
    receiveMessage: (state, action) => {
      const message = action.payload;
      state.messages.push(message);
      if (message.sender === 'bot') {
        state.unreadCount += 1;
      }
      state.isTyping = false;
    },
    receiveTypingIndicator: (state, action) => {
      state.isTyping = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      // Send Message
      .addCase(sendMessage.pending, (state) => {
        state.sendingMessage = true;
        state.sendError = null;
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.sendingMessage = false;
        // Add user message and bot response
        if (action.payload.userMessage) {
          state.messages.push(action.payload.userMessage);
        }
        if (action.payload.botResponse) {
          state.messages.push(action.payload.botResponse);
        }
        state.sendError = null;
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.sendingMessage = false;
        state.sendError = action.payload;
      })
      
      // Fetch Chat History
      .addCase(fetchChatHistory.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchChatHistory.fulfilled, (state, action) => {
        state.loading = false;
        state.messages = action.payload;
        // Count unread messages
        const unreadCount = action.payload.filter(m => m.sender === 'bot' && !m.isRead).length;
        state.unreadCount = unreadCount;
        state.error = null;
      })
      .addCase(fetchChatHistory.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Create Chat Session
      .addCase(createChatSession.pending, (state) => {
        state.sessionsLoading = true;
        state.sessionsError = null;
      })
      .addCase(createChatSession.fulfilled, (state, action) => {
        state.sessionsLoading = false;
        state.sessions.unshift(action.payload);
        state.currentSession = action.payload;
        state.messages = [];
        state.sessionsError = null;
      })
      .addCase(createChatSession.rejected, (state, action) => {
        state.sessionsLoading = false;
        state.sessionsError = action.payload;
      })
      
      // Fetch Chat Sessions
      .addCase(fetchChatSessions.pending, (state) => {
        state.sessionsLoading = true;
        state.sessionsError = null;
      })
      .addCase(fetchChatSessions.fulfilled, (state, action) => {
        state.sessionsLoading = false;
        state.sessions = action.payload;
        state.sessionsError = null;
      })
      .addCase(fetchChatSessions.rejected, (state, action) => {
        state.sessionsLoading = false;
        state.sessionsError = action.payload;
      })
      
      // Delete Chat Session
      .addCase(deleteChatSession.pending, (state) => {
        state.sessionsLoading = true;
        state.sessionsError = null;
      })
      .addCase(deleteChatSession.fulfilled, (state, action) => {
        state.sessionsLoading = false;
        state.sessions = state.sessions.filter(s => s.id !== action.payload);
        if (state.currentSession?.id === action.payload) {
          state.currentSession = null;
          state.messages = [];
        }
        state.sessionsError = null;
      })
      .addCase(deleteChatSession.rejected, (state, action) => {
        state.sessionsLoading = false;
        state.sessionsError = action.payload;
      })
      
      // Update Chat Session
      .addCase(updateChatSession.pending, (state) => {
        state.sessionsLoading = true;
        state.sessionsError = null;
      })
      .addCase(updateChatSession.fulfilled, (state, action) => {
        state.sessionsLoading = false;
        const index = state.sessions.findIndex(s => s.id === action.payload.id);
        if (index !== -1) {
          state.sessions[index] = action.payload;
        }
        if (state.currentSession?.id === action.payload.id) {
          state.currentSession = action.payload;
        }
        state.sessionsError = null;
      })
      .addCase(updateChatSession.rejected, (state, action) => {
        state.sessionsLoading = false;
        state.sessionsError = action.payload;
      })
      
      // Get Suggested Questions
      .addCase(getSuggestedQuestions.pending, (state) => {
        state.suggestionsLoading = true;
        state.suggestionsError = null;
      })
      .addCase(getSuggestedQuestions.fulfilled, (state, action) => {
        state.suggestionsLoading = false;
        state.suggestedQuestions = action.payload;
        state.suggestionsError = null;
      })
      .addCase(getSuggestedQuestions.rejected, (state, action) => {
        state.suggestionsLoading = false;
        state.suggestionsError = action.payload;
      })
      
      // Export Chat History
      .addCase(exportChatHistory.pending, (state) => {
        state.exportLoading = true;
        state.exportError = null;
      })
      .addCase(exportChatHistory.fulfilled, (state) => {
        state.exportLoading = false;
        state.exportError = null;
      })
      .addCase(exportChatHistory.rejected, (state, action) => {
        state.exportLoading = false;
        state.exportError = action.payload;
      });
  },
});

export const {
  clearError,
  setCurrentSession,
  clearCurrentSession,
  addMessage,
  updateMessage,
  markMessageAsRead,
  markAllMessagesAsRead,
  setIsTyping,
  setConnectionStatus,
  clearMessages,
  clearSuggestedQuestions,
  updateUnreadCount,
  receiveMessage,
  receiveTypingIndicator,
} = chatSlice.actions;

export default chatSlice.reducer;