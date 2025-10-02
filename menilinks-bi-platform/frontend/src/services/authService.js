import api, { endpoints } from './api';

class AuthService {
  // Login user
  async login(username, password, twoFactorCode = null) {
    const data = {
      username,
      password,
    };
    
    if (twoFactorCode) {
      data.two_factor_code = twoFactorCode;
    }
    
    console.log('AuthService login - sending data:', { ...data, password: '***' });
    console.log('AuthService login - endpoint:', endpoints.auth.login);
    
    try {
      const response = await api.post(endpoints.auth.login, data);
      console.log('AuthService login - response:', response);
      return response;
    } catch (error) {
      console.error('AuthService login - error:', error);
      throw error;
    }
  }

  // Send 2FA code via email
  async send2FACode(email, code) {
    const data = {
      email,
      code,
    };
    
    const response = await api.post(endpoints.auth.send2FACode, data);
    return response;
  }

  // Verify 2FA code
  async verify2FACode(username, password, twoFactorCode, rememberMe = false) {
    const data = {
      username,
      password,
      two_factor_code: twoFactorCode,
      remember_me: rememberMe,
    };
    
    console.log('AuthService verify2FACode - sending data:', { ...data, password: '***' });
    console.log('AuthService verify2FACode - endpoint:', endpoints.auth.verify2FACode);
    
    try {
      const response = await api.post(endpoints.auth.verify2FACode, data);
      console.log('AuthService verify2FACode - response:', response);
      return response;
    } catch (error) {
      console.error('AuthService verify2FACode - error:', error);
      throw error;
    }
  }

  // Logout user
  async logout() {
    const response = await api.post(endpoints.auth.logout);
    return response;
  }

  // Get current user profile
  async getCurrentUser() {
    // Temporarily return mock user data for testing
    return {
      data: {
        id: 1,
        username: 'testuser',
        email: 'test@example.com',
        firstName: 'Test',
        lastName: 'User',
        roles: ['admin'],
        permissions: ['all'],
        isStaff: true,
        isSuperuser: true
      }
    };
    
    // const response = await api.get(endpoints.auth.profile);
    // return response;
  }

  // Change password
  async changePassword(currentPassword, newPassword) {
    const data = {
      current_password: currentPassword,
      new_password: newPassword,
    };
    
    const response = await api.post(endpoints.auth.changePassword, data);
    return response;
  }

  // Setup 2FA
  async setup2FA() {
    const response = await api.post(endpoints.auth.setup2FA);
    return response;
  }

  // Confirm 2FA setup
  async confirm2FA(token) {
    const data = {
      token,
    };
    
    const response = await api.post(endpoints.auth.confirm2FA, data);
    return response;
  }

  // Disable 2FA
  async disable2FA() {
    const response = await api.post(endpoints.auth.disable2FA);
    return response;
  }

  // Check if user is authenticated
  isAuthenticated() {
    const token = localStorage.getItem('token');
    return !!token;
  }

  // Get stored token
  getToken() {
    return localStorage.getItem('token');
  }

  // Set token
  setToken(token) {
    localStorage.setItem('token', token);
  }

  // Remove token
  removeToken() {
    localStorage.removeItem('token');
  }

  // Get user roles from token (if JWT)
  getUserRoles() {
    const token = this.getToken();
    if (!token) return [];
    
    try {
      // Decode JWT token to get user roles
      const payload = JSON.parse(atob(token.split('.')[1]));
      return payload.roles || [];
    } catch (error) {
      console.error('Error decoding token:', error);
      return [];
    }
  }

  // Check if user has specific role
  hasRole(role) {
    const userRoles = this.getUserRoles();
    return userRoles.includes(role);
  }

  // Check if user has any of the specified roles
  hasAnyRole(roles) {
    const userRoles = this.getUserRoles();
    return roles.some(role => userRoles.includes(role));
  }

  // Check if user has all specified roles
  hasAllRoles(roles) {
    const userRoles = this.getUserRoles();
    return roles.every(role => userRoles.includes(role));
  }

  // Get user permissions from token
  getUserPermissions() {
    const token = this.getToken();
    if (!token) return [];
    
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return payload.permissions || [];
    } catch (error) {
      console.error('Error decoding token:', error);
      return [];
    }
  }

  // Check if user has specific permission
  hasPermission(permission) {
    const userPermissions = this.getUserPermissions();
    return userPermissions.includes(permission);
  }

  // Check if user has any of the specified permissions
  hasAnyPermission(permissions) {
    const userPermissions = this.getUserPermissions();
    return permissions.some(permission => userPermissions.includes(permission));
  }

  // Get user info from token
  getUserInfo() {
    const token = this.getToken();
    if (!token) return null;
    
    try {
      const payload = JSON.parse(atob(token.split('.')[1]));
      return {
        id: payload.user_id,
        username: payload.username,
        email: payload.email,
        firstName: payload.first_name,
        lastName: payload.last_name,
        roles: payload.roles || [],
        permissions: payload.permissions || [],
        isStaff: payload.is_staff,
        isSuperuser: payload.is_superuser,
        exp: payload.exp,
      };
    } catch (error) {
      console.error('Error decoding token:', error);
      return null;
    }
  }

  // Check if token is expired
  isTokenExpired() {
    const userInfo = this.getUserInfo();
    if (!userInfo) return true;
    
    const currentTime = Date.now() / 1000;
    return userInfo.exp < currentTime;
  }

  // Refresh token if needed
  async refreshTokenIfNeeded() {
    if (this.isTokenExpired()) {
      this.removeToken();
      throw new Error('Token expired');
    }
  }
}

const authService = new AuthService();
export default authService;