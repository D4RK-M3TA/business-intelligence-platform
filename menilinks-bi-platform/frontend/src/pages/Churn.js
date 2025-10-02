import React, { useState, useEffect } from 'react';
import { 
  ExclamationTriangleIcon, 
  LightBulbIcon, 
  ChartBarIcon, 
  UserGroupIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline';
import { 
  ChurnDashboard, 
  ChurnPredictionsList, 
  ChurnAlerts, 
  RetentionActions, 
  ModelManagement,
  ChurnRecommendations 
} from '../components/ChurnPrediction';

const Churn = () => {
  const [activeTab, setActiveTab] = useState('recommendations');
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [retentionActions, setRetentionActions] = useState([]);
  const [dashboardData, setDashboardData] = useState(null);
  const [backendError, setBackendError] = useState(null);

  // Real churn prediction functionality
  const handlePredictChurn = async (customerIds) => {
    console.log('Predicting churn for customers:', customerIds);
    
    try {
      setLoading(true);
      
      // Call the backend predict endpoint
      const response = await fetch('/api/v1/churn/predict/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          customer_ids: customerIds,
          as_of_date: new Date().toISOString().split('T')[0], // Today's date
          include_recommendations: true
        })
      });
      
              if (response.ok) {
          const result = await response.json();
          console.log('Churn prediction successful:', result);
          
          // Show success message
          alert(`Successfully predicted churn for ${customerIds.length} customer(s)!`);
          
          // Refresh the predictions data
          const predictionsResponse = await fetch('/api/v1/churn/predictions/');
          if (predictionsResponse.ok) {
            const predictionsData = await predictionsResponse.json();
            let predictionsArray = [];
            if (Array.isArray(predictionsData)) {
              predictionsArray = predictionsData;
            } else if (predictionsData.results && predictionsData.results.results && Array.isArray(predictionsData.results.results)) {
              // Handle nested results structure from Django REST framework
              predictionsArray = predictionsData.results.results;
            } else if (predictionsData.results && Array.isArray(predictionsData.results)) {
              predictionsArray = predictionsData.results;
            } else if (predictionsData.data && Array.isArray(predictionsData.data)) {
              predictionsArray = predictionsData.data;
            }
            setPredictions(predictionsArray);
          }
          
          // Refresh the dashboard data
          const dashboardRefreshResponse = await fetch('/api/v1/churn/dashboard/');
          if (dashboardRefreshResponse.ok) {
            const dashboardRefreshData = await dashboardRefreshResponse.json();
            setDashboardData(dashboardRefreshData);
          }
        } else {
        const errorData = await response.json();
        console.error('Churn prediction failed:', errorData);
        alert(`Error: ${errorData.error || 'Failed to predict churn'}`);
      }
    } catch (error) {
      console.error('Error predicting churn:', error);
      alert(`Error: ${error.message || 'Failed to predict churn'}`);
    } finally {
      setLoading(false);
    }
  };

  const handleBatchPrediction = async (file) => {
    console.log('Batch prediction with file:', file);
    
    try {
      setLoading(true);
      
      // Create FormData for file upload
      const formData = new FormData();
      formData.append('file', file);
      formData.append('as_of_date', new Date().toISOString().split('T')[0]);
      
      // Call the backend batch predict endpoint
      const response = await fetch('/api/v1/churn/predict-batch/', {
        method: 'POST',
        body: formData
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log('Batch prediction successful:', result);
        
        // Show success message
        alert(`Successfully predicted churn for ${result.total_predicted} customers!`);
        
        // Refresh the predictions data
        const predictionsResponse = await fetch('/api/v1/churn/predictions/');
        if (predictionsResponse.ok) {
          const predictionsData = await predictionsResponse.json();
          let predictionsArray = [];
          if (Array.isArray(predictionsData)) {
            predictionsArray = predictionsData;
          } else if (predictionsData.results && predictionsData.results.results && Array.isArray(predictionsData.results.results)) {
            // Handle nested results structure from Django REST framework
            predictionsArray = predictionsData.results.results;
          } else if (predictionsData.results && Array.isArray(predictionsData.results)) {
            predictionsArray = predictionsData.results;
          } else if (predictionsData.data && Array.isArray(predictionsData.data)) {
            predictionsArray = predictionsData.data;
          }
          setPredictions(predictionsArray);
        }
        
        // Refresh the dashboard data
        const dashboardRefreshResponse = await fetch('/api/v1/churn/dashboard/');
        if (dashboardRefreshResponse.ok) {
          const dashboardRefreshData = await dashboardRefreshResponse.json();
          setDashboardData(dashboardRefreshData);
        }
      } else {
        const errorData = await response.json();
        console.error('Batch prediction failed:', errorData);
        alert(`Error: ${errorData.error || 'Failed to predict churn'}`);
      }
    } catch (error) {
      console.error('Error in batch prediction:', error);
      alert(`Error: ${error.message || 'Failed to predict churn'}`);
    } finally {
      setLoading(false);
    }
  };

  // Load real data from backend when component mounts
  useEffect(() => {
    const loadData = async () => {
      setLoading(true);
      
      // First check if backend is accessible
      try {
        const healthCheck = await fetch('/api/v1/churn/health/');
        if (!healthCheck.ok) {
          console.error('Backend health check failed:', healthCheck.status);
          setPredictions([]);
          setAlerts([]);
          setRetentionActions([]);
          setLoading(false);
          return;
        }
              } catch (error) {
          console.error('Backend not accessible:', error);
          setBackendError('Backend server is not running or not accessible');
          setPredictions([]);
          setAlerts([]);
          setRetentionActions([]);
          setLoading(false);
          return;
        }
      
      try {
        // Load predictions from backend
        const predictionsResponse = await fetch('/api/v1/churn/predictions/');
        if (predictionsResponse.ok) {
          const predictionsData = await predictionsResponse.json();
          console.log('Predictions API response:', predictionsData);
          // Handle different API response structures
          let predictionsArray = [];
          if (Array.isArray(predictionsData)) {
            predictionsArray = predictionsData;
          } else if (predictionsData.results && predictionsData.results.results && Array.isArray(predictionsData.results.results)) {
            // Handle nested results structure from Django REST framework
            predictionsArray = predictionsData.results.results;
          } else if (predictionsData.results && Array.isArray(predictionsData.results)) {
            predictionsArray = predictionsData.results;
          } else if (predictionsData.data && Array.isArray(predictionsData.data)) {
            predictionsArray = predictionsData.data;
          }
          console.log('Processed predictions array:', predictionsArray);
          setPredictions(predictionsArray);
        } else {
          console.error('Predictions API failed:', predictionsResponse.status, predictionsResponse.statusText);
        }
        
        // Load alerts from backend
        const alertsResponse = await fetch('/api/v1/churn/alerts/');
        if (alertsResponse.ok) {
          const alertsData = await alertsResponse.json();
          console.log('Alerts API response:', alertsData);
          // Handle different API response structures
          let alertsArray = [];
          if (Array.isArray(alertsData)) {
            alertsArray = alertsData;
          } else if (alertsData.results && Array.isArray(alertsData.results)) {
            alertsArray = alertsData.results;
          } else if (alertsData.data && Array.isArray(alertsData.data)) {
            alertsArray = alertsData.data;
          }
          console.log('Processed alerts array:', alertsArray);
          setAlerts(alertsArray);
        } else {
          console.error('Alerts API failed:', alertsResponse.status, alertsResponse.statusText);
        }
        
        // Load retention actions from backend
        const actionsResponse = await fetch('/api/v1/churn/retention-actions/');
        if (actionsResponse.ok) {
          const actionsData = await actionsResponse.json();
          console.log('Retention actions API response:', actionsData);
          // Handle different API response structures
          let actionsArray = [];
          if (Array.isArray(actionsData)) {
            actionsArray = actionsData;
          } else if (actionsData.results && Array.isArray(actionsData.results)) {
            actionsArray = actionsData.results;
          } else if (actionsData.data && Array.isArray(actionsData.data)) {
            actionsArray = actionsData.data;
          }
          console.log('Processed actions array:', actionsArray);
          setRetentionActions(actionsArray);
        } else {
          console.error('Retention actions API failed:', actionsResponse.status, actionsResponse.statusText);
        }
        
        // Load dashboard data from backend
        const dashboardResponse = await fetch('/api/v1/churn/dashboard/');
        if (dashboardResponse.ok) {
          const dashboardData = await dashboardResponse.json();
          console.log('Dashboard API response:', dashboardData);
          setDashboardData(dashboardData);
        } else {
          console.error('Dashboard API failed:', dashboardResponse.status, dashboardResponse.statusText);
        }
        
        // Clear any backend errors if we got this far
        setBackendError(null);
      } catch (error) {
        console.error('Error loading data:', error);
        // Set empty arrays if API calls fail
        setPredictions([]);
        setAlerts([]);
        setRetentionActions([]);
      } finally {
        setLoading(false);
      }
      
      // Ensure we always have arrays, even if API calls didn't complete
      if (!Array.isArray(predictions)) setPredictions([]);
      if (!Array.isArray(alerts)) setAlerts([]);
      if (!Array.isArray(retentionActions)) setRetentionActions([]);
    };
    
    loadData();
  }, []);

  const tabs = [
    { 
      id: 'recommendations', 
      label: 'Recommendations', 
      icon: LightBulbIcon,
      description: 'AI-powered recommendations for customer retention'
    },
    { 
      id: 'dashboard', 
      label: 'Dashboard', 
      icon: ChartBarIcon,
      description: 'Churn prediction overview and metrics'
    },
    { 
      id: 'predictions', 
      label: 'Predictions', 
      icon: ExclamationTriangleIcon,
      description: 'Customer churn risk predictions'
    },
    { 
      id: 'alerts', 
      label: 'Alerts', 
      icon: ExclamationTriangleIcon,
      description: 'High-risk customer alerts'
    },
    { 
      id: 'retention', 
      label: 'Retention Actions', 
      icon: UserGroupIcon,
      description: 'Customer retention strategies and actions'
    },
    { 
      id: 'models', 
      label: 'Model Management', 
      icon: Cog6ToothIcon,
      description: 'ML model training and management'
    }
  ];

  const renderTabContent = () => {
    switch (activeTab) {
      case 'recommendations':
        return <ChurnRecommendations />;
      case 'dashboard':
        return <ChurnDashboard data={dashboardData} loading={loading} />;
      case 'predictions':
        return <ChurnPredictionsList 
          predictions={predictions}
          onPredictChurn={handlePredictChurn}
          onBatchPrediction={handleBatchPrediction}
          loading={loading}
        />;
      case 'alerts':
        return <ChurnAlerts 
          alerts={alerts} 
          onRefresh={() => console.log('Refreshing alerts...')} 
        />;
      case 'retention':
        return <RetentionActions 
          actions={retentionActions} 
          onRefresh={() => console.log('Refreshing retention actions...')} 
        />;
      case 'models':
        return <ModelManagement 
          onRefresh={() => console.log('Refreshing model metrics...')} 
        />;
      default:
        return <ChurnRecommendations />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-2">
            <div className="p-2 bg-red-100 rounded-lg">
              <ExclamationTriangleIcon className="h-8 w-8 text-red-600" />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Customer Churn Management</h1>
              <p className="text-gray-600">AI-powered insights and recommendations to prevent customer churn</p>
            </div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="mb-8">
          <nav className="flex space-x-1 bg-white p-1 rounded-lg shadow-sm border">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                    isActive
                      ? 'bg-primary-100 text-primary-700 border border-primary-200'
                      : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                  }`}
                  title={tab.description}
                >
                  <Icon className="h-5 w-5" />
                  <span className="hidden sm:inline">{tab.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Backend Error Banner */}
        {backendError && (
          <div className="mb-6 bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="flex items-center">
              <ExclamationTriangleIcon className="h-5 w-5 text-red-400 mr-2" />
              <div>
                <h3 className="text-sm font-medium text-red-800">Backend Connection Error</h3>
                <p className="text-sm text-red-700 mt-1">{backendError}</p>
                <div className="mt-2 text-sm text-red-600">
                  <p>To fix this:</p>
                  <ol className="list-decimal list-inside mt-1 space-y-1">
                    <li>Start your Django backend: <code className="bg-red-100 px-1 rounded">python manage.py runserver</code></li>
                    <li>Ensure the server is running on the correct port</li>
                    <li>Check that the churn prediction app is properly configured</li>
                  </ol>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Tab Content */}
        <div className="bg-white rounded-lg shadow-sm border">
          {renderTabContent()}
        </div>

        {/* Quick Stats Banner */}
        {activeTab === 'recommendations' && (
          <div className="mt-8 bg-gradient-to-r from-primary-500 to-primary-600 rounded-lg p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold mb-2">🚀 Ready to Take Action?</h3>
                <p className="text-primary-100">
                  Use the AI-powered recommendations above to create targeted retention strategies for your at-risk customers.
                </p>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold">5+</div>
                <div className="text-primary-100 text-sm">Recommendations per customer</div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Churn;
