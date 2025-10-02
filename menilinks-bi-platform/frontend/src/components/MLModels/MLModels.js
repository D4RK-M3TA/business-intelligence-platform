import React, { useState, useEffect } from 'react';
import { Card, Button } from '../common';
import { CpuChipIcon, ChartBarIcon, CogIcon, PlayIcon } from '@heroicons/react/24/outline';

const MLModels = () => {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState(null);
  const [trainingStatus, setTrainingStatus] = useState({});

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/ml/models/');
      if (response.ok) {
        const data = await response.json();
        setModels(data.models || []);
      }
    } catch (error) {
      console.error('Error fetching models:', error);
    } finally {
      setLoading(false);
    }
  };

  const retrainModel = async (modelId) => {
    setTrainingStatus(prev => ({ ...prev, [modelId]: 'training' }));
    try {
      const response = await fetch(`http://localhost:8000/api/v1/ml/models/${modelId}/retrain/`, {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        setModels(prev => prev.map(model => 
          model.id === modelId 
            ? { ...model, ...result, lastTrained: new Date().toISOString() }
            : model
        ));
        setTrainingStatus(prev => ({ ...prev, [modelId]: 'completed' }));
      }
    } catch (error) {
      console.error('Retraining error:', error);
      setTrainingStatus(prev => ({ ...prev, [modelId]: 'error' }));
    }
  };

  const getModelIcon = (modelType) => {
    switch (modelType) {
      case 'regression':
        return <ChartBarIcon className="h-6 w-6 text-blue-500" />;
      case 'classification':
        return <CpuChipIcon className="h-6 w-6 text-green-500" />;
      case 'clustering':
        return <CogIcon className="h-6 w-6 text-purple-500" />;
      default:
        return <CpuChipIcon className="h-6 w-6 text-gray-500" />;
    }
  };

  const getAccuracyColor = (accuracy) => {
    if (accuracy >= 90) return 'text-green-600';
    if (accuracy >= 80) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'text-green-600 bg-green-100';
      case 'training': return 'text-yellow-600 bg-yellow-100';
      case 'inactive': return 'text-gray-600 bg-gray-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">ML Models</h1>
        <p className="text-gray-600">Manage and monitor machine learning models for business intelligence</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Models List */}
        <div className="lg:col-span-2">
          <Card title="Available Models">
            <div className="space-y-4">
              {models.length > 0 ? (
                models.map((model) => (
                  <div
                    key={model.id}
                    className={`border border-gray-200 rounded-lg p-4 cursor-pointer transition-colors ${
                      selectedModel?.id === model.id ? 'border-primary-500 bg-primary-50' : 'hover:bg-gray-50'
                    }`}
                    onClick={() => setSelectedModel(model)}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-3">
                        {getModelIcon(model.type)}
                        <div>
                          <h4 className="font-medium text-gray-900">{model.name}</h4>
                          <p className="text-sm text-gray-600">{model.description}</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3">
                        <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(model.status)}`}>
                          {model.status}
                        </span>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={(e) => {
                            e.stopPropagation();
                            retrainModel(model.id);
                          }}
                          disabled={trainingStatus[model.id] === 'training'}
                          loading={trainingStatus[model.id] === 'training'}
                        >
                          <PlayIcon className="h-4 w-4 mr-1" />
                          Retrain
                        </Button>
                      </div>
                    </div>
                    
                    <div className="mt-3 grid grid-cols-3 gap-4 text-sm">
                      <div>
                        <span className="text-gray-500">Accuracy:</span>
                        <span className={`ml-1 font-medium ${getAccuracyColor(model.accuracy)}`}>
                          {model.accuracy}%
                        </span>
                      </div>
                      <div>
                        <span className="text-gray-500">Type:</span>
                        <span className="ml-1 font-medium text-gray-900 capitalize">
                          {model.type}
                        </span>
                      </div>
                      <div>
                        <span className="text-gray-500">Last Trained:</span>
                        <span className="ml-1 font-medium text-gray-900">
                          {new Date(model.lastTrained).toLocaleDateString()}
                        </span>
                      </div>
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-center py-8">
                  <CpuChipIcon className="mx-auto h-12 w-12 text-gray-400" />
                  <p className="text-gray-500 mt-2">No models available</p>
                </div>
              )}
            </div>
          </Card>
        </div>

        {/* Model Details */}
        <div className="lg:col-span-1">
          <Card title="Model Details">
            {selectedModel ? (
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-medium text-gray-900">{selectedModel.name}</h3>
                  <p className="text-sm text-gray-600">{selectedModel.description}</p>
                </div>

                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Model Type:</span>
                    <span className="text-sm font-medium text-gray-900 capitalize">{selectedModel.type}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Status:</span>
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(selectedModel.status)}`}>
                      {selectedModel.status}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Accuracy:</span>
                    <span className={`text-sm font-medium ${getAccuracyColor(selectedModel.accuracy)}`}>
                      {selectedModel.accuracy}%
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Precision:</span>
                    <span className="text-sm font-medium text-gray-900">{selectedModel.precision}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">Recall:</span>
                    <span className="text-sm font-medium text-gray-900">{selectedModel.recall}%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm text-gray-500">F1 Score:</span>
                    <span className="text-sm font-medium text-gray-900">{selectedModel.f1Score}</span>
                  </div>
                </div>

                <div className="border-t pt-4">
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Training History</h4>
                  <div className="space-y-2">
                    {selectedModel.trainingHistory?.map((training, index) => (
                      <div key={index} className="text-sm">
                        <div className="flex justify-between">
                          <span className="text-gray-600">{new Date(training.date).toLocaleDateString()}</span>
                          <span className="font-medium">{training.accuracy}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-1 mt-1">
                          <div 
                            className="bg-primary-500 h-1 rounded-full" 
                            style={{ width: `${training.accuracy}%` }}
                          ></div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="border-t pt-4">
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Model Parameters</h4>
                  <div className="space-y-2">
                    {selectedModel.parameters && Object.entries(selectedModel.parameters).map(([key, value]) => (
                      <div key={key} className="flex justify-between text-sm">
                        <span className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}:</span>
                        <span className="font-medium text-gray-900">{value}</span>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="border-t pt-4">
                  <Button
                    onClick={() => retrainModel(selectedModel.id)}
                    disabled={trainingStatus[selectedModel.id] === 'training'}
                    loading={trainingStatus[selectedModel.id] === 'training'}
                    className="w-full"
                  >
                    <PlayIcon className="h-4 w-4 mr-2" />
                    Retrain Model
                  </Button>
                </div>
              </div>
            ) : (
              <div className="text-center py-8">
                <CpuChipIcon className="mx-auto h-12 w-12 text-gray-400" />
                <p className="text-gray-500 mt-2">Select a model to view details</p>
              </div>
            )}
          </Card>
        </div>
      </div>

      {/* Model Performance Overview */}
      <div className="mt-6">
        <Card title="Model Performance Overview">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <h4 className="text-sm font-medium text-blue-600">Total Models</h4>
              <p className="text-2xl font-bold text-blue-900">{models.length}</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <h4 className="text-sm font-medium text-green-600">Active Models</h4>
              <p className="text-2xl font-bold text-green-900">
                {models.filter(m => m.status === 'active').length}
              </p>
            </div>
            <div className="text-center p-4 bg-yellow-50 rounded-lg">
              <h4 className="text-sm font-medium text-yellow-600">Average Accuracy</h4>
              <p className="text-2xl font-bold text-yellow-900">
                {models.length > 0 
                  ? Math.round(models.reduce((sum, m) => sum + m.accuracy, 0) / models.length)
                  : 0}%
              </p>
            </div>
            <div className="text-center p-4 bg-purple-50 rounded-lg">
              <h4 className="text-sm font-medium text-purple-600">Last Training</h4>
              <p className="text-sm font-bold text-purple-900">
                {models.length > 0 
                  ? new Date(Math.max(...models.map(m => new Date(m.lastTrained)))).toLocaleDateString()
                  : 'N/A'}
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default MLModels; 