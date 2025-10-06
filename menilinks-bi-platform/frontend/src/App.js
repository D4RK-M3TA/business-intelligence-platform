import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { Toaster } from 'react-hot-toast';
import { getCurrentUser } from './store/slices/authSlice';
import { Layout } from './components/Layout';
import { Loading } from './components/common';

// Page Components
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Analytics from './pages/Analytics';

import Reports from './pages/Reports';
import Alerts from './pages/Alerts';
import Settings from './pages/Settings';
import Profile from './pages/Profile';
import EnhancedBIChat from './components/EnhancedBIChat/EnhancedBIChat';
import SimpleDashboard from './components/Dashboard/SimpleDashboard';
import TestDashboard from './components/Dashboard/TestDashboard';
import DebugDashboard from './components/Dashboard/DebugDashboard';
import SimpleTest from './components/Dashboard/SimpleTest';
import ProjectPrediction from './components/ProjectPrediction/ProjectPrediction';
import WhatIfScenario from './components/WhatIfScenario/WhatIfScenario';
import DataIngestion from './components/DataIngestion/DataIngestion';
import MLModels from './components/MLModels/MLModels';
import Churn from './pages/Churn';
import SalesForecast from './components/SalesForecast/SalesForecast';
import HelpCenter from './pages/HelpCenter';
import Documentation from './pages/Documentation';
import ContactSupport from './pages/ContactSupport';
import About from './pages/About';
import Privacy from './pages/Privacy';
import Terms from './pages/Terms';
import Security from './pages/Security';

// Protected Route Component
const ProtectedRoute = ({ children, requiredRoles = [] }) => {
  const { isAuthenticated, user } = useSelector((state) => state.auth);

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (requiredRoles.length > 0) {
    const userRoles = user?.roles || [];
    const hasRequiredRole = requiredRoles.some(role => 
      userRoles.includes(role) || userRoles.includes('admin')
    );

    if (!hasRequiredRole) {
      return <Navigate to="/dashboard" replace />;
    }
  }

  return children;
};

// Public Route Component (redirects to dashboard if authenticated)
const PublicRoute = ({ children }) => {
  const { isAuthenticated } = useSelector((state) => state.auth);

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

// Chat Page Component
const ChatPage = () => {
  const user = { id: 'user123', name: 'Test User', role: 'admin' }; // Mock user for testing
  
  return <EnhancedBIChat user={user} onClose={() => window.history.back()} />;
};

function App() {
  const dispatch = useDispatch();
  const { isAuthenticated, loading } = useSelector((state) => state.auth);

  useEffect(() => {
    // Apply saved theme on startup
    try {
      const saved = localStorage.getItem('ml_theme');
      if (saved === 'dark') {
        document.documentElement.classList.add('dark');
      } else if (saved === 'light') {
        document.documentElement.classList.remove('dark');
      } else if (saved === 'auto' || !saved) {
        const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        document.documentElement.classList.toggle('dark', prefersDark);
      }
    } catch {}
    
    const token = localStorage.getItem('token');
    if (token && !isAuthenticated) {
      dispatch(getCurrentUser());
    }
  }, [dispatch, isAuthenticated]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loading size="lg" text="Loading application..." />
      </div>
    );
  }

  return (
    <Router>
      <div className="App">
        <Routes>
          {/* Public Routes */}
          <Route
            path="/login"
            element={
              <PublicRoute>
                <Login />
              </PublicRoute>
            }
          />

          {/* Protected Routes */}
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            {/* Dashboard */}
            <Route index element={<Navigate to="/dashboard" replace />} />
                                  <Route path="dashboard" element={<Dashboard />} />
                      <Route path="simple-dashboard" element={<SimpleDashboard />} />
                      <Route path="test-dashboard" element={<TestDashboard />} />
                      <Route path="debug-dashboard" element={<DebugDashboard />} />
                      <Route path="simple-test" element={<SimpleTest />} />
                      <Route path="project-prediction" element={<ProjectPrediction />} />
                      <Route path="what-if-scenario" element={<WhatIfScenario />} />
                      <Route path="data-ingestion" element={<DataIngestion />} />
                      <Route path="ml-models" element={<MLModels />} />
                      <Route path="churn-prediction" element={<Churn />} />
                      <Route path="churn" element={<Churn />} />
                      <Route path="sales-forecast" element={<SalesForecast />} />

            {/* Analytics */}
            <Route path="analytics" element={<Analytics />} />

            {/* ML & Predictions */}
            <Route path="what-if-analysis" element={<div>What-If Analysis (Coming Soon)</div>} />
            <Route path="cost-optimizer" element={<div>Cost Optimizer (Coming Soon)</div>} />

            {/* Reports & Alerts */}
            <Route path="reports" element={<Reports />} />
            <Route path="alerts" element={<Alerts />} />

            {/* Chat Assistant */}
            <Route path="chat" element={<ChatPage />} />
            <Route path="enhanced-chat" element={<EnhancedBIChat user={{ id: 'user123', name: 'Test User', role: 'admin' }} onClose={() => window.history.back()} />} />

            {/* User Management (Admin only) */}
            <Route
              path="user-management"
              element={
                <ProtectedRoute requiredRoles={['admin']}>
                  <div>User Management (Coming Soon)</div>
                </ProtectedRoute>
              }
            />

            {/* Settings & Profile */}
            <Route path="settings" element={<Settings />} />
            <Route path="profile" element={<Profile />} />
            <Route path="security" element={<div>Security Settings (Coming Soon)</div>} />

            {/* Search Results */}
            <Route path="search" element={<div>Search Results</div>} />

            {/* Help & Documentation */}
            <Route path="help" element={<HelpCenter />} />
            <Route path="docs" element={<Documentation />} />
            <Route path="support" element={<ContactSupport />} />
            {/* System Status removed for end users */}

            {/* Company Pages */}
            <Route path="about" element={<About />} />
            <Route path="privacy" element={<Privacy />} />
            <Route path="terms" element={<Terms />} />
            <Route path="security" element={<Security />} />

            {/* 404 */}
            <Route path="*" element={<div>Page Not Found</div>} />
          </Route>
        </Routes>

        {/* Global Toast Notifications */}
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#363636',
              color: '#fff',
            },
            success: {
              duration: 3000,
              iconTheme: {
                primary: '#10B981',
                secondary: '#fff',
              },
            },
            error: {
              duration: 5000,
              iconTheme: {
                primary: '#EF4444',
                secondary: '#fff',
              },
            },
          }}
        />
      </div>
    </Router>
  );
}

export default App;