import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import authService from '../../services/authService';

// Async thunks
export const login = createAsyncThunk(
  'auth/login',
  async ({ username, password, twoFactorCode }, { rejectWithValue }) => {
    try {
      const response = await authService.login(username, password, twoFactorCode);
      localStorage.setItem('token', response.token);
      return response;
    } catch (error) {
      // For 2FA required responses, we need to preserve the full error structure
      if (error.response?.data?.error === 'Two-factor authentication required') {
        return rejectWithValue({
          error: 'Two-factor authentication required',
          email: error.response?.data?.email,
          requires_2fa: true
        });
      }
      return rejectWithValue(error.response?.data?.error || error.response?.data?.message || 'Login failed');
    }
  }
);

export const logout = createAsyncThunk(
  'auth/logout',
  async (_, { rejectWithValue }) => {
    try {
      await authService.logout();
      localStorage.removeItem('token');
      return {};
    } catch (error) {
      localStorage.removeItem('token');
      return rejectWithValue(error.response?.data?.message || 'Logout failed');
    }
  }
);

export const getCurrentUser = createAsyncThunk(
  'auth/getCurrentUser',
  async (_, { rejectWithValue }) => {
    // Temporarily return mock user data for testing
    return {
      id: 1,
      username: 'admin',
      email: 'admin@menilinks.com',
      firstName: 'Admin',
      lastName: 'User',
      isStaff: true,
      isSuperuser: true
    };
  }
);

export const changePassword = createAsyncThunk(
  'auth/changePassword',
  async ({ currentPassword, newPassword }, { rejectWithValue }) => {
    try {
      const response = await authService.changePassword(currentPassword, newPassword);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Password change failed');
    }
  }
);

export const setup2FA = createAsyncThunk(
  'auth/setup2FA',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authService.setup2FA();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || '2FA setup failed');
    }
  }
);

export const confirm2FA = createAsyncThunk(
  'auth/confirm2FA',
  async ({ token }, { rejectWithValue }) => {
    try {
      const response = await authService.confirm2FA(token);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || '2FA confirmation failed');
    }
  }
);

export const disable2FA = createAsyncThunk(
  'auth/disable2FA',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authService.disable2FA();
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || '2FA disable failed');
    }
  }
);

export const send2FACode = createAsyncThunk(
  'auth/send2FACode',
  async ({ email, code }, { rejectWithValue }) => {
    try {
      const response = await authService.send2FACode(email, code);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to send 2FA code');
    }
  }
);

export const verify2FACode = createAsyncThunk(
  'auth/verify2FACode',
  async ({ username, password, twoFactorCode, rememberMe }, { rejectWithValue }) => {
    try {
      const response = await authService.verify2FACode(username, password, twoFactorCode, rememberMe);
      localStorage.setItem('token', response.token);
      return response;
    } catch (error) {
      return rejectWithValue(error.response?.data?.error || error.response?.data?.message || '2FA verification failed');
    }
  }
);

const initialState = {
  // Start with unauthenticated state
  user: null,
  token: null,
  isAuthenticated: false,
  loading: false,
  error: null,
  twoFactorRequired: false,
  twoFactorCodeSent: false,
  twoFactorSetup: {
    qrCode: null,
    secretKey: null,
    loading: false,
    error: null,
  },
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
      state.twoFactorSetup.error = null;
    },
    clearTwoFactorSetup: (state) => {
      state.twoFactorSetup = {
        qrCode: null,
        secretKey: null,
        loading: false,
        error: null,
      };
    },
    setTwoFactorRequired: (state, action) => {
      state.twoFactorRequired = action.payload;
    },
    clear2FAState: (state) => {
      state.twoFactorRequired = false;
      state.twoFactorCodeSent = false;
    },
  },
  extraReducers: (builder) => {
    builder
      // Login
      .addCase(login.pending, (state) => {
        state.loading = true;
        state.error = null;
        state.twoFactorRequired = false;
      })
      .addCase(login.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.isAuthenticated = true;
        state.error = null;
        state.twoFactorRequired = false;
      })
      .addCase(login.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.isAuthenticated = false;
        state.user = null;
        state.token = null;
        // Check if 2FA is required
        if (action.payload?.includes('2FA') || action.payload?.includes('two-factor')) {
          state.twoFactorRequired = true;
        }
      })
      
      // Logout
      .addCase(logout.pending, (state) => {
        state.loading = true;
      })
      .addCase(logout.fulfilled, (state) => {
        state.loading = false;
        state.user = null;
        state.token = null;
        state.isAuthenticated = false;
        state.error = null;
        state.twoFactorRequired = false;
      })
      .addCase(logout.rejected, (state, action) => {
        state.loading = false;
        state.user = null;
        state.token = null;
        state.isAuthenticated = false;
        state.error = action.payload;
      })
      
      // Get Current User
      .addCase(getCurrentUser.pending, (state) => {
        state.loading = true;
      })
      .addCase(getCurrentUser.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload;
        state.isAuthenticated = true;
        state.error = null;
      })
      .addCase(getCurrentUser.rejected, (state, action) => {
        state.loading = false;
        state.user = null;
        state.token = null;
        state.isAuthenticated = false;
        state.error = action.payload;
      })
      
      // Change Password
      .addCase(changePassword.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(changePassword.fulfilled, (state) => {
        state.loading = false;
        state.error = null;
      })
      .addCase(changePassword.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Setup 2FA
      .addCase(setup2FA.pending, (state) => {
        state.twoFactorSetup.loading = true;
        state.twoFactorSetup.error = null;
      })
      .addCase(setup2FA.fulfilled, (state, action) => {
        state.twoFactorSetup.loading = false;
        state.twoFactorSetup.qrCode = action.payload.qr_code;
        state.twoFactorSetup.secretKey = action.payload.secret_key;
        state.twoFactorSetup.error = null;
      })
      .addCase(setup2FA.rejected, (state, action) => {
        state.twoFactorSetup.loading = false;
        state.twoFactorSetup.error = action.payload;
      })
      
      // Confirm 2FA
      .addCase(confirm2FA.pending, (state) => {
        state.twoFactorSetup.loading = true;
        state.twoFactorSetup.error = null;
      })
      .addCase(confirm2FA.fulfilled, (state) => {
        state.twoFactorSetup.loading = false;
        state.twoFactorSetup.error = null;
        if (state.user) {
          state.user.is_two_factor_enabled = true;
        }
      })
      .addCase(confirm2FA.rejected, (state, action) => {
        state.twoFactorSetup.loading = false;
        state.twoFactorSetup.error = action.payload;
      })
      
      // Disable 2FA
      .addCase(disable2FA.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(disable2FA.fulfilled, (state) => {
        state.loading = false;
        state.error = null;
        if (state.user) {
          state.user.is_two_factor_enabled = false;
        }
      })
      .addCase(disable2FA.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      
      // Send 2FA Code
      .addCase(send2FACode.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(send2FACode.fulfilled, (state) => {
        state.loading = false;
        state.twoFactorCodeSent = true;
        state.error = null;
      })
      .addCase(send2FACode.rejected, (state, action) => {
        state.loading = false;
        state.twoFactorCodeSent = false;
        state.error = action.payload;
      })
      
      // Verify 2FA Code
      .addCase(verify2FACode.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(verify2FACode.fulfilled, (state, action) => {
        state.loading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.isAuthenticated = true;
        state.error = null;
        state.twoFactorRequired = false;
        state.twoFactorCodeSent = false;
      })
      .addCase(verify2FACode.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.isAuthenticated = false;
        state.user = null;
        state.token = null;
      });
  },
});

export const { clearError, clearTwoFactorSetup, setTwoFactorRequired, clear2FAState } = authSlice.actions;

export default authSlice.reducer;