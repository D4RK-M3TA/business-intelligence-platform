import React, { useState, useEffect } from 'react';
import { Button } from '../common';
import { 
  UserGroupIcon, 
  ChartBarIcon, 
  CogIcon,
  PlayIcon,
  EyeIcon,
  BellIcon
} from '@heroicons/react/24/outline';
import ChurnDashboard from './ChurnDashboard';
import ChurnPredictionsList from './ChurnPredictionsList';
import ChurnAlerts from './ChurnAlerts';
import RetentionActions from './RetentionActions';
import ModelManagement from './ModelManagement';

const ChurnPrediction = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [loading, setLoading] = useState(false);
  const [dashboardData, setDashboardData] = useState(null);
  const [predictions, setPredictions] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [retentionActions, setRetentionActions] = useState([]);

  useEffect(() => {
    fetchDashboardData();
    fetchPredictions();
    fetchAlerts();
    fetchRetentionActions();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/dashboard/');
      if (response.ok) {
        const data = await response.json();
        setDashboardData(data);
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchPredictions = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/predictions/');
      if (response.ok) {
        const data = await response.json();
        console.log('Fetched predictions data:', data);
        setPredictions(data.results?.results || data.results || data);
      }
    } catch (error) {
      console.error('Error fetching predictions:', error);
    }
  };

  const fetchAlerts = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/alerts/');
      if (response.ok) {
        const data = await response.json();
        setAlerts(data.results || data);
      }
    } catch (error) {
      console.error('Error fetching alerts:', error);
    }
  };

  const fetchRetentionActions = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/retention-actions/');
      if (response.ok) {
        const data = await response.json();
        setRetentionActions(data.results || data);
      }
    } catch (error) {
      console.error('Error fetching retention actions:', error);
    }
  };

  const handlePredictChurn = async (customerIds) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/predict/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          customer_ids: customerIds,
          as_of_date: '2024-09-16',
          include_recommendations: true
        })
      });
      
      if (response.ok) {
        const result = await response.json();
        alert(`Successfully predicted churn for ${result.summary.total_predicted} customers`);
        fetchPredictions();
        fetchDashboardData();
      } else {
        const error = await response.json();
        alert(`Error: ${error.error || 'Failed to predict churn'}`);
      }
    } catch (error) {
      console.error('Error predicting churn:', error);
      alert('Error predicting churn');
    } finally {
      setLoading(false);
    }
  };

  const handleBatchPrediction = async (file) => {
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await fetch('http://localhost:8000/api/v1/churn/predict-batch/', {
        method: 'POST',
        body: formData
      });
      
      if (response.ok) {
        const result = await response.json();
        alert(`Successfully predicted churn for ${result.total_predicted} customers`);
        fetchPredictions();
        fetchDashboardData();
      } else {
        const error = await response.json();
        alert(`Error: ${error.error || 'Failed to predict churn'}`);
      }
    } catch (error) {
      console.error('Error in batch prediction:', error);
      alert('Error in batch prediction');
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    {
      id: 'dashboard',
      name: 'Dashboard',
      icon: ChartBarIcon,
      component: <ChurnDashboard data={dashboardData} loading={loading} />
    },
    {
      id: 'predictions',
      name: 'Predictions',
      icon: EyeIcon,
      component: <ChurnPredictionsList 
        predictions={predictions} 
        onPredictChurn={handlePredictChurn}
        onBatchPrediction={handleBatchPrediction}
        loading={loading}
      />
    },
    {
      id: 'alerts',
      name: 'Alerts',
      icon: BellIcon,
      count: alerts.filter(alert => !alert.is_resolved).length,
      component: <ChurnAlerts alerts={alerts} onRefresh={fetchAlerts} />
    },
    {
      id: 'retention',
      name: 'Retention Actions',
      icon: UserGroupIcon,
      component: <RetentionActions actions={retentionActions} onRefresh={fetchRetentionActions} />
    },
    {
      id: 'model',
      name: 'Model Management',
      icon: CogIcon,
      component: <ModelManagement onRefresh={fetchDashboardData} />
    }
  ];

  const activeTabData = tabs.find(tab => tab.id === activeTab);

  return (
    <div className="p-6">
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Customer Churn Prediction</h1>
            <p className="text-gray-600">Predict and manage customer churn risk for Menilinks Mining</p>
          </div>
          <div className="flex space-x-3">
            <Button
              onClick={() => setActiveTab('predictions')}
              className="flex items-center space-x-2"
            >
              <PlayIcon className="h-4 w-4" />
              <span>New Prediction</span>
            </Button>
            <Button
              onClick={() => setActiveTab('model')}
              variant="secondary"
              className="flex items-center space-x-2"
            >
              <CogIcon className="h-4 w-4" />
              <span>Manage Model</span>
            </Button>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-1 border-b-2 font-medium text-sm flex items-center space-x-2 ${
                activeTab === tab.id
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="h-4 w-4" />
              <span>{tab.name}</span>
              {tab.count > 0 && (
                <span className="bg-red-100 text-red-800 text-xs font-medium px-2 py-0.5 rounded-full">
                  {tab.count}
                </span>
              )}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="min-h-[600px]">
        {activeTabData?.component}
      </div>
    </div>
  );
};

export default ChurnPrediction;
