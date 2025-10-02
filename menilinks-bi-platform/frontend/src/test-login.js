// Simple test to debug login issues
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const testLogin = async () => {
  console.log('=== Testing Login Flow ===');
  
  try {
    // Test 1: Login with username
    console.log('1. Testing login with username...');
    const loginResponse = await api.post('/auth/auth/login/', {
      username: 'tebellomoloto16',
      password: 'test123'
    });
    console.log('Login response:', loginResponse.data);
  } catch (error) {
    console.log('Login error:', error.response?.data);
  }
  
  try {
    // Test 2: Send 2FA code
    console.log('2. Testing send 2FA code...');
    const sendCodeResponse = await api.post('/auth/2fa/send-code/', {
      email: 'tebellokmoloto152@gmail.com',
      code: '123456'
    });
    console.log('Send code response:', sendCodeResponse.data);
  } catch (error) {
    console.log('Send code error:', error.response?.data);
  }
  
  try {
    // Test 3: Verify 2FA code
    console.log('3. Testing verify 2FA code...');
    const verifyResponse = await api.post('/auth/2fa/verify-code/', {
      username: 'tebellomoloto16',
      password: 'test123',
      two_factor_code: '123456'
    });
    console.log('Verify response:', verifyResponse.data);
  } catch (error) {
    console.log('Verify error:', error.response?.data);
  }
};

// Export for use in browser console
window.testLogin = testLogin;




