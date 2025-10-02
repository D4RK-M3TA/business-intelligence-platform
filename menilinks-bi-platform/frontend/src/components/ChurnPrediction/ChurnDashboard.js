import React from 'react';
import { Card } from '../common';
import { 
  ExclamationTriangleIcon, 
  UserGroupIcon, 
  ChartBarIcon, 
  CurrencyDollarIcon,
  ArrowTrendingDownIcon,
  ArrowTrendingUpIcon
} from '@heroicons/react/24/outline';

const ChurnDashboard = ({ data, loading }) => {
  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">No dashboard data available</p>
      </div>
    );
  }

  const {
    total_customers = 0,
    high_risk_customers = 0,
    average_churn_probability = 0,
    total_potential_revenue_at_risk = 0,
    recent_predictions = [],
    risk_distribution = {},
    model_performance = null
  } = data;

  const getRiskColor = (risk) => {
    switch (risk) {
      case 'high':
      case 'critical':
        return 'text-red-600 bg-red-100';
      case 'medium':
        return 'text-yellow-600 bg-yellow-100';
      case 'low':
        return 'text-green-600 bg-green-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const getRiskIcon = (risk) => {
    switch (risk) {
      case 'high':
      case 'critical':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-600" />;
      case 'medium':
        return <ArrowTrendingDownIcon className="h-5 w-5 text-yellow-600" />;
      case 'low':
        return <ArrowTrendingUpIcon className="h-5 w-5 text-green-600" />;
      default:
        return <UserGroupIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <UserGroupIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Customers</p>
              <p className="text-2xl font-semibold text-gray-900">{total_customers}</p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ExclamationTriangleIcon className="h-8 w-8 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">High Risk Customers</p>
              <p className="text-2xl font-semibold text-red-600">{high_risk_customers}</p>
              <p className="text-xs text-gray-500">
                {total_customers > 0 ? `${((high_risk_customers / total_customers) * 100).toFixed(1)}%` : '0%'} of total
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ChartBarIcon className="h-8 w-8 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Avg Churn Probability</p>
              <p className="text-2xl font-semibold text-orange-600">
                {(average_churn_probability * 100).toFixed(1)}%
              </p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CurrencyDollarIcon className="h-8 w-8 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Revenue at Risk</p>
              <p className="text-2xl font-semibold text-green-600">
                R{total_potential_revenue_at_risk.toLocaleString()}
              </p>
            </div>
          </div>
        </Card>
      </div>

      {/* Risk Distribution and Model Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Distribution */}
        <Card title="Risk Distribution">
          <div className="space-y-4">
            {Object.entries(risk_distribution).map(([risk, count]) => (
              <div key={risk} className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  {getRiskIcon(risk)}
                  <span className="capitalize font-medium">{risk} Risk</span>
                </div>
                <div className="flex items-center space-x-2">
                  <span className="text-lg font-semibold">{count}</span>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getRiskColor(risk)}`}>
                    {total_customers > 0 ? `${((count / total_customers) * 100).toFixed(1)}%` : '0%'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </Card>

        {/* Model Performance */}
        <Card title="Model Performance">
          {model_performance ? (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-500">AUC Score</p>
                  <p className="text-lg font-semibold text-gray-900">
                    {model_performance.auc_score?.toFixed(3) || 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">F1 Score</p>
                  <p className="text-lg font-semibold text-gray-900">
                    {model_performance.f1_score?.toFixed(3) || 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Precision</p>
                  <p className="text-lg font-semibold text-gray-900">
                    {model_performance.precision?.toFixed(3) || 'N/A'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Recall</p>
                  <p className="text-lg font-semibold text-gray-900">
                    {model_performance.recall?.toFixed(3) || 'N/A'}
                  </p>
                </div>
              </div>
              <div className="pt-2 border-t border-gray-200">
                <p className="text-sm text-gray-500">Model Version</p>
                <p className="text-sm font-medium text-gray-900">{model_performance.model_version}</p>
                <p className="text-xs text-gray-500">
                  Trained: {new Date(model_performance.training_date).toLocaleDateString()}
                </p>
              </div>
            </div>
          ) : (
            <div className="text-center py-8">
              <p className="text-gray-500">No model performance data available</p>
            </div>
          )}
        </Card>
      </div>

      {/* Recent Predictions */}
      <Card title="Recent Predictions">
        {recent_predictions.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Customer
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Risk Level
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Churn Probability
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Volume Change
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Revenue at Risk
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {recent_predictions.slice(0, 10).map((prediction) => (
                  <tr key={prediction.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div>
                        <div className="text-sm font-medium text-gray-900">
                          {prediction.customer_name || prediction.customer_id}
                        </div>
                        <div className="text-sm text-gray-500">{prediction.customer_id}</div>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getRiskColor(prediction.risk_segment)}`}>
                        {prediction.risk_segment}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {(prediction.churn_probability * 100).toFixed(1)}%
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <span className={prediction.predicted_volume_change_pct < 0 ? 'text-red-600' : 'text-green-600'}>
                        {prediction.predicted_volume_change_pct > 0 ? '+' : ''}
                        {prediction.predicted_volume_change_pct.toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      R{prediction.potential_lost_revenue?.toLocaleString() || '0'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {new Date(prediction.as_of_date).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-gray-500">No recent predictions available</p>
          </div>
        )}
      </Card>
    </div>
  );
};

export default ChurnDashboard;
