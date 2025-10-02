import React, { useState, useEffect } from 'react';
import { Card, Button } from '../common';
import { 
  CogIcon, 
  PlayIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';

const ModelManagement = ({ onRefresh }) => {
  const [metrics, setMetrics] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showRetrainModal, setShowRetrainModal] = useState(false);
  const [retrainForm, setRetrainForm] = useState({
    data_path: '',
    model_version: '',
    config_overrides: {}
  });

  useEffect(() => {
    fetchMetrics();
  }, []);

  const fetchMetrics = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/metrics/', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      if (response.ok) {
        const data = await response.json();
        setMetrics(data);
      }
    } catch (error) {
      console.error('Error fetching metrics:', error);
    }
  };

  const handleRetrainModel = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/retrain/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify(retrainForm)
      });
      
      if (response.ok) {
        const result = await response.json();
        alert(`Model retrained successfully! AUC: ${result.performance.auc_score.toFixed(3)}`);
        setShowRetrainModal(false);
        setRetrainForm({
          data_path: '',
          model_version: '',
          config_overrides: {}
        });
        fetchMetrics();
        onRefresh();
      } else {
        const error = await response.json();
        alert(`Error: ${error.error || 'Failed to retrain model'}`);
      }
    } catch (error) {
      console.error('Error retraining model:', error);
      alert('Error retraining model');
    } finally {
      setLoading(false);
    }
  };

  const getPerformanceColor = (score) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.7) return 'text-yellow-600';
    return 'text-red-600';
  };

  const latestMetric = metrics.length > 0 ? metrics[0] : null;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Model Management</h2>
          <p className="text-sm text-gray-600">Monitor and retrain the churn prediction model</p>
        </div>
        <Button
          onClick={() => setShowRetrainModal(true)}
          className="flex items-center space-x-2"
        >
          <PlayIcon className="h-4 w-4" />
          <span>Retrain Model</span>
        </Button>
      </div>

      {/* Current Model Status */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="Current Model Status">
          {latestMetric ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">Model Version</p>
                  <p className="text-lg font-semibold text-gray-900">{latestMetric.model_version}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Training Date</p>
                  <p className="text-sm font-medium text-gray-900">
                    {new Date(latestMetric.training_date).toLocaleDateString()}
                  </p>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">AUC Score</p>
                  <p className={`text-lg font-semibold ${getPerformanceColor(latestMetric.auc_score)}`}>
                    {latestMetric.auc_score.toFixed(3)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">F1 Score</p>
                  <p className={`text-lg font-semibold ${getPerformanceColor(latestMetric.f1_score)}`}>
                    {latestMetric.f1_score.toFixed(3)}
                  </p>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">Precision</p>
                  <p className={`text-lg font-semibold ${getPerformanceColor(latestMetric.precision)}`}>
                    {latestMetric.precision.toFixed(3)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Recall</p>
                  <p className={`text-lg font-semibold ${getPerformanceColor(latestMetric.recall)}`}>
                    {latestMetric.recall.toFixed(3)}
                  </p>
                </div>
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <CogIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">No model metrics available</p>
            </div>
          )}
        </Card>

        <Card title="Model Performance History">
          {metrics.length > 0 ? (
            <div className="space-y-3">
              {metrics.slice(0, 5).map((metric) => (
                <div key={metric.id} className="border rounded-lg p-3">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-900">{metric.model_version}</p>
                      <p className="text-xs text-gray-500">
                        {new Date(metric.training_date).toLocaleDateString()}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className={`text-sm font-semibold ${getPerformanceColor(metric.auc_score)}`}>
                        AUC: {metric.auc_score.toFixed(3)}
                      </p>
                      <p className="text-xs text-gray-500">
                        F1: {metric.f1_score.toFixed(3)}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8">
              <ChartBarIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">No performance history available</p>
            </div>
          )}
        </Card>
      </div>

      {/* Model Configuration */}
      <Card title="Model Configuration">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <p className="text-sm text-gray-500">Feature Window</p>
            <p className="text-lg font-semibold text-gray-900">90 days</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Prediction Window</p>
            <p className="text-lg font-semibold text-gray-900">30 days</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Churn Threshold</p>
            <p className="text-lg font-semibold text-gray-900">50%</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">High Risk Threshold</p>
            <p className="text-lg font-semibold text-gray-900">70%</p>
          </div>
        </div>
      </Card>

      {/* Retrain Modal */}
      {showRetrainModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Retrain Churn Model</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Data Path
                  </label>
                  <input
                    type="text"
                    value={retrainForm.data_path}
                    onChange={(e) => setRetrainForm({...retrainForm, data_path: e.target.value})}
                    placeholder="Path to training data file"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Model Version
                  </label>
                  <input
                    type="text"
                    value={retrainForm.model_version}
                    onChange={(e) => setRetrainForm({...retrainForm, model_version: e.target.value})}
                    placeholder="e.g., churn_rf_v1.2"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
                <div className="flex space-x-2">
                  <Button
                    onClick={handleRetrainModel}
                    className="flex-1"
                    disabled={loading || !retrainForm.data_path}
                  >
                    {loading ? 'Retraining...' : 'Retrain Model'}
                  </Button>
                  <Button
                    onClick={() => setShowRetrainModal(false)}
                    variant="secondary"
                  >
                    Cancel
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ModelManagement;


