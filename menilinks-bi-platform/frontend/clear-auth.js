/**
 * Clear Authentication State and Test Login Flow
 * Run this in the browser console to reset the auth state
 */

function clearAuthState() {
  console.log('🧹 Clearing authentication state...');
  
  // Clear localStorage
  localStorage.removeItem('token');
  localStorage.removeItem('temp_2fa_code');
  localStorage.removeItem('temp_2fa_email');
  
  console.log('✅ Cleared localStorage');
  
  // Reload the page to reset Redux state
  console.log('🔄 Reloading page...');
  window.location.reload();
}

function testLoginFlow() {
  console.log('🧪 Testing Login Flow...');
  
  // Check current state
  const token = localStorage.getItem('token');
  const currentUrl = window.location.href;
  
  console.log('Current state:');
  console.log('- Token:', token ? 'Present' : 'Not found');
  console.log('- URL:', currentUrl);
  
  if (!token) {
    console.log('✅ No token found - should redirect to login');
    
    // Navigate to login page
    if (window.location.pathname !== '/login') {
      console.log('🔄 Navigating to login page...');
      window.location.href = '/login';
    } else {
      console.log('✅ Already on login page');
    }
  } else {
    console.log('⚠️  Token found - user appears to be authenticated');
    console.log('To test login, run: clearAuthState()');
  }
}

// Export functions for manual testing
window.clearAuthState = clearAuthState;
window.testLoginFlow = testLoginFlow;

// Auto-run test
testLoginFlow();
