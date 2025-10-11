import React, { useState } from 'react';
import { Card, Button } from '../common';
import { 
  ClockIcon, 
  CurrencyDollarIcon, 
  ChartBarIcon, 
  ExclamationTriangleIcon, 
  LightBulbIcon
} from '@heroicons/react/24/outline';

const ProjectPrediction = () => {
  const [loading, setLoading] = useState(false);
  const [projectData, setProjectData] = useState({
    taskType: 'Loading',
    loadCount: 10,
    materialStatus: 'Crushed',
    startDate: new Date().toISOString().split('T')[0] // Today's date
  });
  const [predictions, setPredictions] = useState(null);
  const [error, setError] = useState(null);

  const handleInputChange = (field, value) => {
    setProjectData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const generatePredictions = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // Test the API call first
      console.log('Making API call to Django backend...');
      
      const requestBody = JSON.stringify(projectData);
      console.log('Request body:', requestBody);
      
      const response = await fetch('http://localhost:8000/api/v1/ml/project-prediction/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: requestBody
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      console.log('Response data:', data);
      
      // Transform the Django response to match the expected format
      const transformedData = {
        // preserve fractional day predictions from backend
        predictedDuration: typeof data.predictedDuration === 'number' ? data.predictedDuration : Number(data.predictedDuration),
        predictedEndDate: data.predictedEndDate,
        durationConfidence: data.durationConfidence,
        predictedCost: data.predictedCost,
        costConfidence: data.costConfidence,
        successProbability: data.successProbability,
        sameDay: Boolean(data.sameDay ?? (data.predictedDuration < 1)),
        risks: data.risks || [
          {
            factor: 'Project Complexity',
            description: `Project complexity level: ${projectData.materialStatus}`,
            severity: projectData.materialStatus === 'Tailings' ? 'high' : 'medium'
          }
        ],
        recommendations: data.recommendations || [
          {
            category: 'Resource Planning',
            suggestion: 'Consider load count optimization for better efficiency',
            priority: 'medium'
          }
        ],
        inputParameters: {
          taskType: projectData.taskType,
          loadCount: projectData.loadCount,
          materialStatus: projectData.materialStatus,
          startDate: projectData.startDate
        },
        historicalStats: {
          total_projects: 2673,
          avg_duration: 7.6,
          avg_cost: 125000,
          avg_load_count: 15.2
        }
      };

      setPredictions(transformedData);
    } catch (error) {
      console.error('Error generating predictions:', error);
      setError('Failed to generate predictions. Please check if the server is running.');
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-ZA', {
      style: 'currency',
      currency: 'ZAR',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(amount);
  };

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Project Prediction</h1>
        <p className="text-gray-600">AI-powered project outcome predictions using machine learning</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Project Parameters Form */}
        <Card title="Project Parameters" className="lg:col-span-1">
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Task Type
              </label>
              <select
                value={projectData.taskType}
                onChange={(e) => handleInputChange('taskType', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="Loading">Loading</option>
                <option value="Transport">Transport</option>
                <option value="Washing">Washing</option>
                <option value="Weighing">Weighing</option>
                <option value="Crushing">Crushing</option>
                <option value="Quality Testing">Quality Testing</option>
              </select>
              <p className="text-xs text-gray-500 mt-1">Type of task to be performed</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Start Date
              </label>
              <input
                type="date"
                defaultValue={projectData.startDate}
                onBlur={(e) => handleInputChange('startDate', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
              <p className="text-xs text-gray-500 mt-1">Project start date</p>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Load Count
              </label>
              <input
                type="number"
                min="1"
                max="1000"
                step="1"
                defaultValue={projectData.loadCount}
                onBlur={(e) => {
                  const value = parseInt(e.target.value) || 1;
                  const constrainedValue = Math.max(1, Math.min(value, 1000));
                  handleInputChange('loadCount', constrainedValue);
                }}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="Enter number of loads"
              />
              <p className="text-xs text-gray-500 mt-1">Number of loads to process (1-1000)</p>
              {projectData.loadCount > 100 && (
                <p className="text-xs text-orange-600 mt-1">
                  ⚠️ Large project detected. Consider breaking into smaller phases.
                </p>
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Material Status
              </label>
              <select
                value={projectData.materialStatus}
                onChange={(e) => handleInputChange('materialStatus', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="Crushed">Crushed</option>
                <option value="Uncrushed">Uncrushed</option>
                <option value="Tailings">Tailings</option>
              </select>
              <p className="text-xs text-gray-500 mt-1">Current state of the material</p>
            </div>

            <Button
              onClick={generatePredictions}
              disabled={loading}
              className="w-full bg-primary-600 hover:bg-primary-700 text-white py-2 px-4 rounded-md transition-colors"
            >
              {loading ? 'Generating Predictions...' : 'Generate Predictions'}
            </Button>
          </div>
        </Card>

        {/* Prediction Results */}
        <div className="space-y-6">
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-md p-4">
              <div className="flex items-center gap-2">
                <ExclamationTriangleIcon className="h-5 w-5 text-red-600" />
                <p className="text-red-800">{error}</p>
              </div>
            </div>
          )}

          {predictions && (
            <>
              {/* Prediction Cards */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <Card>
                  <div className="p-4 text-center">
                    <ClockIcon className="h-8 w-8 text-blue-600 mx-auto mb-2" />
                    <div className="text-2xl font-bold text-blue-600">{predictions.predictedDuration} days</div>
                    <div className="text-sm text-gray-600">{predictions.durationConfidence}% confidence</div>
                  </div>
                </Card>

                <Card>
                  <div className="p-4 text-center">
                    <CurrencyDollarIcon className="h-8 w-8 text-green-600 mx-auto mb-2" />
                    <div className="text-2xl font-bold text-green-600">{formatCurrency(predictions.predictedCost)}</div>
                    <div className="text-sm text-gray-600">{predictions.costConfidence}% confidence</div>
                  </div>
                </Card>

                <Card>
                  <div className="p-4 text-center">
                    <ChartBarIcon className="h-8 w-8 text-purple-600 mx-auto mb-2" />
                    <div className="text-2xl font-bold text-purple-600">{predictions.successProbability}%</div>
                    <div className="text-sm text-gray-600">Success probability</div>
                  </div>
                </Card>
              </div>

              {/* Dates Summary */}
              <Card>
                <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-4 text-center">
                  <div>
                    <div className="text-sm text-gray-600">Start date</div>
                    <div className="text-lg font-semibold">{predictions.inputParameters.startDate}</div>
                  </div>
                  <div>
                    <div className="text-sm text-gray-600">Predicted end date</div>
                    <div className="text-lg font-semibold">{predictions.predictedEndDate}</div>
                  </div>
                </div>
              </Card>

              {/* Input Parameters */}
              <Card title="Input Parameters">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-sm font-medium text-gray-600">Task Type</div>
                    <div className="text-lg font-semibold text-gray-900">{predictions.inputParameters.taskType}</div>
                  </div>
                  <div>
                    <div className="text-sm font-medium text-gray-600">Load Count</div>
                    <div className="text-lg font-semibold text-gray-900">{predictions.inputParameters.loadCount}</div>
                  </div>
                  <div>
                    <div className="text-sm font-medium text-gray-600">Material Status</div>
                    <div className="text-lg font-semibold text-gray-900">{predictions.inputParameters.materialStatus}</div>
                  </div>
                  <div>
                    <div className="text-sm font-medium text-gray-600">Start Date</div>
                    <div className="text-lg font-semibold text-gray-900">{predictions.inputParameters.startDate}</div>
                  </div>
                </div>
              </Card>

              {/* Historical Statistics */}
              <Card title="Historical Statistics">
                <div className="grid grid-cols-2 gap-4">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-gray-900">{predictions.historicalStats.total_projects}</div>
                    <div className="text-sm text-gray-600">Total Projects</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-gray-900">{predictions.historicalStats.avg_duration} days</div>
                    <div className="text-sm text-gray-600">Avg Duration</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-gray-900">{formatCurrency(predictions.historicalStats.avg_cost)}</div>
                    <div className="text-sm text-gray-600">Avg Cost</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-gray-900">{predictions.historicalStats.avg_load_count}</div>
                    <div className="text-sm text-gray-600">Avg Load Count</div>
                  </div>
                </div>
              </Card>

              {/* Risk Analysis */}
              <Card title="Risk Analysis">
                {predictions.risks.length > 0 ? (
                  <div className="space-y-3">
                    {predictions.risks.map((risk, index) => (
                      <div key={index} className="flex items-start gap-3 p-3 bg-orange-50 rounded-lg">
                        <ExclamationTriangleIcon className="h-5 w-5 text-orange-600 mt-0.5 flex-shrink-0" />
                        <div>
                          <div className="font-medium text-orange-800">{risk.factor}</div>
                          <div className="text-sm text-orange-700">{risk.description}</div>
                          <div className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-orange-100 text-orange-800 mt-1">
                            {risk.severity} severity
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-4 text-gray-500">
                    <ExclamationTriangleIcon className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                    <p>No significant risks identified</p>
                  </div>
                )}
              </Card>

              {/* Recommendations */}
              <Card title="Recommendations">
                {predictions.recommendations.length > 0 ? (
                  <div className="space-y-3">
                    {predictions.recommendations.map((rec, index) => (
                      <div key={index} className="flex items-start gap-3 p-3 bg-blue-50 rounded-lg">
                        <LightBulbIcon className="h-5 w-5 text-blue-600 mt-0.5 flex-shrink-0" />
                        <div>
                          <div className="font-medium text-blue-800">{rec.title}</div>
                          <div className="text-sm text-blue-700">{rec.description}</div>
                          <div className="text-xs text-blue-600 mt-1">
                            <strong>Impact:</strong> {rec.impact}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-4 text-gray-500">
                    <LightBulbIcon className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                    <p>No specific recommendations at this time</p>
                  </div>
                )}
              </Card>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProjectPrediction; 