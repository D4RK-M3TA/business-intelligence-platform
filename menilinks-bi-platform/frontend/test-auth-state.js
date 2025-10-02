/**
 * Test Authentication State and Routing
 * Run this in the browser console to check the current auth state
 */

// Check Redux store state
function checkAuthState() {
  console.log('🔍 Checking Authentication State...');
  
  // Get the Redux store from the window object (if available)
  if (window.__REDUX_DEVTOOLS_EXTENSION__) {
    console.log('Redux DevTools available');
  }
  
  // Check localStorage for token
  const token = localStorage.getItem('token');
  console.log('Token in localStorage:', token ? 'Present' : 'Not found');
  
  // Check current URL
  console.log('Current URL:', window.location.href);
  
  // Check if we're on the login page
  const isLoginPage = window.location.pathname === '/login';
  console.log('On login page:', isLoginPage);
  
  // Check if we're on the dashboard
  const isDashboard = window.location.pathname === '/dashboard';
  console.log('On dashboard:', isDashboard);
  
  return {
    token: !!token,
    isLoginPage,
    isDashboard,
    currentUrl: window.location.href
  };
}

// Test function
function testAuthFlow() {
  console.log('🧪 Testing Authentication Flow...');
  
  const state = checkAuthState();
  
  console.log('\n📊 Current State:');
  console.log('- Token present:', state.token);
  console.log('- On login page:', state.isLoginPage);
  console.log('- On dashboard:', state.isDashboard);
  console.log('- Current URL:', state.currentUrl);
  
  if (state.token && !state.isLoginPage) {
    console.log('\n✅ User appears to be authenticated');
    console.log('Try navigating to /login to see the login page');
  } else if (!state.token && state.isLoginPage) {
    console.log('\n✅ User is not authenticated and on login page');
    console.log('This is the expected state for testing 2FA');
  } else if (!state.token && !state.isLoginPage) {
    console.log('\n⚠️  User is not authenticated but not on login page');
    console.log('This might indicate a routing issue');
  } else {
    console.log('\n❓ Unexpected state detected');
  }
}

// Run the test
testAuthFlow();

// Export for manual testing
window.testAuthFlow = testAuthFlow;
window.checkAuthState = checkAuthState;
