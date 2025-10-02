import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button, Loading, Table, Modal } from '../components/common';
import Input from '../components/common/Input';
import {
  CpuChipIcon,
  ChartBarIcon,
  PlayIcon,
  PauseIcon,
  StopIcon,
  EyeIcon,
  TrashIcon,
  ArrowPathIcon,
  DocumentArrowDownIcon,
  Cog6ToothIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon,
  SparklesIcon,
  BeakerIcon
} from '@heroicons/react/24/outline';

const MachineLearning = () => {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('models');
  const [loading, setLoading] = useState(false);
  const [showPredictionModal, setShowPredictionModal] = useState(false);
  const [showTrainingModal, setShowTrainingModal] = useState(false);
  const [selectedModel, setSelectedModel] = useState(null);
  const [predictionInput, setPredictionInput] = useState('');
  const [predictionResult, setPredictionResult] = useState(null);

  const tabs = [
    { id: 'models', label: 'Models', icon: CpuChipIcon },
    { id: 'predictions', label: 'Predictions', icon: SparklesIcon },
    { id: 'training', label: 'Training', icon: BeakerIcon },
    { id: 'experiments', label: 'Experiments', icon: ChartBarIcon }
  ];

  // Sample ML models
  const models = [
    {
      id: 1,
      name: 'Revenue Prediction Model',
      type: 'Regression',
      algorithm: 'Random Forest',
      status: 'active',
      accuracy: 94.2,
      lastTrained: '2024-01-15 10:30:00',
      version: 'v2.1',
      description: 'Predicts monthly revenue based on historical data and market indicators'
    },
    {
      id: 2,
      name: 'Customer Churn Predictor',
      type: 'Classification',
      algorithm: 'XGBoost',
      status: 'active',
      accuracy: 87.5,
      lastTrained: '2024-01-14 16:45:00',
      version: 'v1.8',
      description: 'Identifies customers likely to churn based on usage patterns'
    },
    {
      id: 3,
      name: 'Demand Forecasting',
      type: 'Time Series',
      algorithm: 'LSTM',
      status: 'training',
      accuracy: 0,
      lastTrained: '2024-01-15 14:20:00',
      version: 'v1.0',
      description: 'Forecasts product demand for inventory optimization'
    },
    {
      id: 4,
      name: 'Anomaly Detection',
      type: 'Unsupervised',
      algorithm: 'Isolation Forest',
      status: 'inactive',
      accuracy: 91.8,
      lastTrained: '2024-01-10 09:15:00',
      version: 'v1.5',
      description: 'Detects anomalies in system performance metrics'
    }
  ];

  // Sample predictions
  const predictions = [
    {
      id: 1,
      modelName: 'Revenue Prediction Model',
      input: 'Q1 2024 Market Data',
      prediction: '$2.4M revenue expected',
      confidence: 94.2,
      createdAt: '2024-01-15 15:30:00',
      createdBy: 'John Doe'
    },
    {
      id: 2,
      modelName: 'Customer Churn Predictor',
      input: 'Customer ID: 12345',
      prediction: 'High churn risk (78%)',
      confidence: 87.5,
      createdAt: '2024-01-15 14:20:00',
      createdBy: 'Jane Smith'
    },
    {
      id: 3,
      modelName: 'Anomaly Detection',
      input: 'System Metrics Batch',
      prediction: '3 anomalies detected',
      confidence: 91.8,
      createdAt: '2024-01-15 13:10:00',
      createdBy: 'Mike Johnson'
    }
  ];

  // Sample training jobs
  const trainingJobs = [
    {
      id: 1,
      modelName: 'Revenue Prediction Model',
      dataset: 'revenue_data_2024.csv',
      status: 'completed',
      progress: 100,
      startedAt: '2024-01-15 10:00:00',
      completedAt: '2024-01-15 10:30:00',
      accuracy: 94.2,
      loss: 0.058
    },
    {
      id: 2,
      modelName: 'Demand Forecasting',
      dataset: 'demand_historical.csv',
      status: 'running',
      progress: 65,
      startedAt: '2024-01-15 14:20:00',
      completedAt: null,
      accuracy: 0,
      loss: 0
    },
    {
      id: 3,
      modelName: 'Customer Churn Predictor',
      dataset: 'customer_behavior.csv',
      status: 'failed',
      progress: 0,
      startedAt: '2024-01-15 12:00:00',
      completedAt: '2024-01-15 12:15:00',
      accuracy: 0,
      loss: 0,
      error: 'Insufficient training data'
    }
  ];

  const modelColumns = [
    { key: 'name', label: 'Model Name', sortable: true },
    { key: 'type', label: 'Type', sortable: true },
    { key: 'algorithm', label: 'Algorithm', sortable: true },
    { 
      key: 'status', 
      label: 'Status', 
      sortable: true,
      render: (value) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value === 'active' ? 'bg-green-100 text-green-800' :
          value === 'training' ? 'bg-yellow-100 text-yellow-800' :
          value === 'inactive' ? 'bg-gray-100 text-gray-800' :
          'bg-red-100 text-red-800'
        }`}>
          {value === 'active' && <CheckCircleIcon className="w-3 h-3 mr-1" />}
          {value === 'training' && <ClockIcon className="w-3 h-3 mr-1" />}
          {value === 'inactive' && <PauseIcon className="w-3 h-3 mr-1" />}
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      )
    },
    { 
      key: 'accuracy', 
      label: 'Accuracy', 
      sortable: true,
      render: (value) => value > 0 ? `${value}%` : '-'
    },
    { key: 'version', label: 'Version', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={SparklesIcon}
            onClick={() => handlePredict(row)}
            disabled={row.status !== 'active'}
          >
            Predict
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={BeakerIcon}
            onClick={() => handleRetrain(row)}
          >
            Retrain
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewModel(row)}
          >
            View
          </Button>
        </div>
      )
    }
  ];

  const predictionColumns = [
    { key: 'modelName', label: 'Model', sortable: true },
    { key: 'input', label: 'Input', sortable: false },
    { key: 'prediction', label: 'Prediction', sortable: false },
    { 
      key: 'confidence', 
      label: 'Confidence', 
      sortable: true,
      render: (value) => `${value}%`
    },
    { key: 'createdAt', label: 'Created At', sortable: true },
    { key: 'createdBy', label: 'Created By', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={DocumentArrowDownIcon}
            onClick={() => handleExportPrediction(row)}
          >
            Export
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={TrashIcon}
            onClick={() => handleDeletePrediction(row)}
            className="text-red-600 hover:text-red-700"
          >
            Delete
          </Button>
        </div>
      )
    }
  ];

  const trainingColumns = [
    { key: 'modelName', label: 'Model', sortable: true },
    { key: 'dataset', label: 'Dataset', sortable: true },
    { 
      key: 'status', 
      label: 'Status', 
      sortable: true,
      render: (value, row) => (
        <div className="flex items-center">
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium mr-2 ${
            value === 'completed' ? 'bg-green-100 text-green-800' :
            value === 'running' ? 'bg-blue-100 text-blue-800' :
            value === 'failed' ? 'bg-red-100 text-red-800' :
            'bg-gray-100 text-gray-800'
          }`}>
            {value.charAt(0).toUpperCase() + value.slice(1)}
          </span>
          {value === 'running' && (
            <div className="w-16 bg-gray-200 rounded-full h-1.5">
              <div 
                className="bg-blue-600 h-1.5 rounded-full"
                style={{ width: `${row.progress}%` }}
              ></div>
            </div>
          )}
        </div>
      )
    },
    { 
      key: 'accuracy', 
      label: 'Accuracy', 
      sortable: true,
      render: (value) => value > 0 ? `${value}%` : '-'
    },
    { key: 'startedAt', label: 'Started At', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          {row.status === 'running' && (
            <Button
              variant="ghost"
              size="sm"
              icon={StopIcon}
              onClick={() => handleStopTraining(row)}
              className="text-red-600 hover:text-red-700"
            >
              Stop
            </Button>
          )}
          {row.status === 'failed' && (
            <Button
              variant="ghost"
              size="sm"
              icon={ArrowPathIcon}
              onClick={() => handleRetryTraining(row)}
            >
              Retry
            </Button>
          )}
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewTraining(row)}
          >
            View
          </Button>
        </div>
      )
    }
  ];

  const handlePredict = (model) => {
    setSelectedModel(model);
    setPredictionInput('');
    setPredictionResult(null);
    setShowPredictionModal(true);
  };

  const handleRunPrediction = async () => {
    if (!predictionInput.trim()) {
      toast.error('Please enter input data');
      return;
    }

    setLoading(true);
    
    // Simulate prediction
    setTimeout(() => {
      const mockResults = {
        'Revenue Prediction Model': `Predicted revenue: $${(Math.random() * 1000000 + 500000).toFixed(0)}`,
        'Customer Churn Predictor': `Churn probability: ${(Math.random() * 100).toFixed(1)}%`,
        'Demand Forecasting': `Forecasted demand: ${Math.floor(Math.random() * 1000 + 100)} units`,
        'Anomaly Detection': `${Math.floor(Math.random() * 5)} anomalies detected`
      };
      
      setPredictionResult({
        prediction: mockResults[selectedModel.name] || 'Prediction completed',
        confidence: (Math.random() * 20 + 80).toFixed(1)
      });
      setLoading(false);
      toast.success('Prediction completed successfully');
    }, 2000);
  };

  const handleRetrain = (model) => {
    setSelectedModel(model);
    setShowTrainingModal(true);
  };

  const handleStartTraining = () => {
    toast.success(`Training started for ${selectedModel.name}`);
    setShowTrainingModal(false);
  };

  const handleViewModel = (model) => {
    toast(`Viewing details for ${model.name}`);
  };

  const handleExportPrediction = (prediction) => {
    toast.success(`Exporting prediction: ${prediction.id}`);
  };

  const handleDeletePrediction = (prediction) => {
    toast.success(`Deleted prediction: ${prediction.id}`);
  };

  const handleStopTraining = (job) => {
    toast.success(`Stopped training job: ${job.id}`);
  };

  const handleRetryTraining = (job) => {
    toast.success(`Retrying training job: ${job.id}`);
  };

  const handleViewTraining = (job) => {
    toast(`Viewing training job: ${job.id}`);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Machine Learning</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage ML models, predictions, and training jobs
          </p>
        </div>
        <div className="mt-4 sm:mt-0 flex space-x-3">
          <Button variant="outline" icon={DocumentArrowDownIcon}>
            Export Models
          </Button>
          <Button variant="primary" icon={CpuChipIcon}>
            Deploy Model
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CpuChipIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Active Models</p>
              <p className="text-2xl font-semibold text-gray-900">
                {models.filter(m => m.status === 'active').length}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <SparklesIcon className="h-8 w-8 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Predictions Today</p>
              <p className="text-2xl font-semibold text-gray-900">127</p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <BeakerIcon className="h-8 w-8 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Training Jobs</p>
              <p className="text-2xl font-semibold text-gray-900">
                {trainingJobs.filter(j => j.status === 'running').length}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ChartBarIcon className="h-8 w-8 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Avg Accuracy</p>
              <p className="text-2xl font-semibold text-gray-900">
                {(models.filter(m => m.accuracy > 0).reduce((sum, m) => sum + m.accuracy, 0) / 
                  models.filter(m => m.accuracy > 0).length).toFixed(1)}%
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="h-5 w-5 mr-2" />
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'models' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">ML Models</h3>
            <p className="text-sm text-gray-500">Manage your machine learning models</p>
          </div>
          
          <Table
            columns={modelColumns}
            data={models}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'predictions' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Predictions</h3>
            <p className="text-sm text-gray-500">View and manage prediction results</p>
          </div>
          
          <Table
            columns={predictionColumns}
            data={predictions}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'training' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Training Jobs</h3>
            <p className="text-sm text-gray-500">Monitor model training progress</p>
          </div>
          
          <Table
            columns={trainingColumns}
            data={trainingJobs}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'experiments' && (
        <Card className="p-6">
          <div className="text-center py-12">
            <ChartBarIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">Experiments</h3>
            <p className="mt-1 text-sm text-gray-500">
              Experiment tracking features coming soon
            </p>
            <div className="mt-6">
              <Button variant="primary">
                Create Experiment
              </Button>
            </div>
          </div>
        </Card>
      )}

      {/* Prediction Modal */}
      <Modal
        isOpen={showPredictionModal}
        onClose={() => setShowPredictionModal(false)}
        title={`Make Prediction - ${selectedModel?.name}`}
        size="lg"
      >
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Input Data
            </label>
            <textarea
              value={predictionInput}
              onChange={(e) => setPredictionInput(e.target.value)}
              placeholder="Enter your input data (JSON, CSV, or text format)"
              className="w-full h-32 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          {predictionResult && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <h4 className="text-sm font-medium text-green-800 mb-2">Prediction Result</h4>
              <p className="text-sm text-green-700 mb-1">{predictionResult.prediction}</p>
              <p className="text-xs text-green-600">Confidence: {predictionResult.confidence}%</p>
            </div>
          )}

          <div className="flex justify-end space-x-3">
            <Button
              variant="outline"
              onClick={() => setShowPredictionModal(false)}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleRunPrediction}
              loading={loading}
              disabled={!predictionInput.trim()}
            >
              Run Prediction
            </Button>
          </div>
        </div>
      </Modal>

      {/* Training Modal */}
      <Modal
        isOpen={showTrainingModal}
        onClose={() => setShowTrainingModal(false)}
        title={`Retrain Model - ${selectedModel?.name}`}
        size="lg"
      >
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Training Dataset
            </label>
            <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option>Select dataset...</option>
              <option>revenue_data_2024.csv</option>
              <option>customer_behavior.csv</option>
              <option>demand_historical.csv</option>
            </select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Learning Rate
              </label>
              <Input type="number" defaultValue="0.001" step="0.001" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Epochs
              </label>
              <Input type="number" defaultValue="100" />
            </div>
          </div>

          <div className="flex justify-end space-x-3">
            <Button
              variant="outline"
              onClick={() => setShowTrainingModal(false)}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleStartTraining}
            >
              Start Training
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default MachineLearning;