import React, { useState, useEffect } from 'react';
import { Card } from '../common';
import { 
  LightBulbIcon,
  ExclamationTriangleIcon,
  ClockIcon,
  CurrencyDollarIcon,
  ChartBarIcon,
  UserGroupIcon,
  ArrowTrendingUpIcon,
  CheckCircleIcon
} from '@heroicons/react/24/outline';

const ChurnRecommendations = () => {
  const [recommendations, setRecommendations] = useState([]);
  const [summary, setSummary] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCustomer, setSelectedCustomer] = useState(null);

  useEffect(() => {
    fetchRecommendations();
  }, []);

  // No sample data - only real data from backend

  const fetchRecommendations = async () => {
    try {
      setLoading(true);
      const response = await fetch('/api/v1/churn/recommendations/');
      if (!response.ok) {
        throw new Error('Failed to fetch recommendations');
      }
      const data = await response.json();
      setRecommendations(data.recommendations || []);
      setSummary(data.summary || {});
    } catch (err) {
      setError(err.message);
      // Set fallback data when API is not available
      setRecommendations([]);
      setSummary({
        total_recommendations: 0,
        total_estimated_cost_zar: 0,
        total_expected_revenue_zar: 0,
        total_roi_multiplier: 0,
        priority_distribution: {},
        customer_summaries: []
      });
    } finally {
      setLoading(false);
    }
  };

  const fetchCustomerRecommendations = async (customerId) => {
    try {
      const response = await fetch(`/api/v1/churn/recommendations/${customerId}/`);
      if (!response.ok) {
        throw new Error('Failed to fetch customer recommendations');
      }
      const data = await response.json();
      setSelectedCustomer(data);
    } catch (err) {
      console.error('Error fetching customer recommendations:', err);
      // Set fallback data when API is not available
      setSelectedCustomer({
        customer: {
          customer_id: customerId,
          customer_name: 'Customer ' + customerId,
          risk_segment: 'medium',
          churn_probability: 0.5,
          current_revenue: 0,
          potential_lost_revenue: 0
        },
        recommendations: []
      });
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority.toLowerCase()) {
      case 'critical':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'high':
        return 'bg-orange-100 text-orange-800 border-orange-200';
      case 'medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'Immediate Action':
        return <ExclamationTriangleIcon className="h-5 w-5" />;
      case 'Retention Strategy':
        return <UserGroupIcon className="h-5 w-5" />;
      case 'Revenue Recovery':
        return <CurrencyDollarIcon className="h-5 w-5" />;
      case 'Experience Improvement':
        return <CheckCircleIcon className="h-5 w-5" />;
      case 'Competitive Analysis':
        return <ChartBarIcon className="h-5 w-5" />;
      default:
        return <LightBulbIcon className="h-5 w-5" />;
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-ZA', {
      style: 'currency',
      currency: 'ZAR',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  if (error && recommendations.length === 0) {
    return (
      <div className="text-center py-12">
        <div className="text-red-500 mb-4">
          <ExclamationTriangleIcon className="h-12 w-12 mx-auto" />
        </div>
        <p className="text-red-600 mb-2">Error loading recommendations</p>
        <p className="text-gray-500 text-sm">{error}</p>
        <p className="text-gray-400 text-sm mt-2">
          This usually means the backend API is not running or the recommendations endpoint is not available.
        </p>
        <button
          onClick={fetchRecommendations}
          className="mt-4 px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600"
        >
          Retry
        </button>
        <div className="mt-4 text-sm text-gray-500">
          <p>To fix this issue:</p>
          <ul className="list-disc list-inside mt-2 space-y-1">
            <li>Start your Django backend: <code className="bg-gray-100 px-1 rounded">python manage.py runserver</code></li>
            <li>Ensure the churn prediction app is properly configured</li>
            <li>Check that the API endpoints are accessible at <code className="bg-gray-100 px-1 rounded">/api/v1/churn/</code></li>
          </ul>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">

      
      {/* Summary Cards */}
      {summary && summary.total_recommendations > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card>
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded-lg">
                <LightBulbIcon className="h-6 w-6 text-blue-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Recommendations</p>
                <p className="text-2xl font-bold text-gray-900">{summary.total_recommendations || 0}</p>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <CurrencyDollarIcon className="h-6 w-6 text-green-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Expected Revenue</p>
                        <p className="text-2xl font-bold text-gray-900">
          {formatCurrency(summary.total_expected_revenue_zar || 0)}
        </p>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center">
              <div className="p-2 bg-orange-100 rounded-lg">
                <CurrencyDollarIcon className="h-6 w-6 text-orange-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Estimated Cost</p>
                        <p className="text-2xl font-bold text-gray-900">
          {formatCurrency(summary.total_estimated_cost_zar || 0)}
        </p>
              </div>
            </div>
          </Card>

          <Card>
            <div className="flex items-center">
              <div className="p-2 bg-purple-100 rounded-lg">
                <ArrowTrendingUpIcon className="h-6 w-6 text-purple-600" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">ROI Multiplier</p>
                        <p className="text-2xl font-bold text-gray-900">
          {(summary.total_roi_multiplier || 0).toFixed(1)}x
        </p>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Priority Distribution */}
      {summary && summary.priority_distribution && (
        <Card>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recommendations by Priority</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {Object.entries(summary.priority_distribution).map(([priority, count]) => (
              <div key={priority} className="text-center">
                <div className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium border ${getPriorityColor(priority)}`}>
                  {priority}
                </div>
                <p className="text-2xl font-bold text-gray-900 mt-2">{count}</p>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Recommendations List */}
      <Card>
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-lg font-semibold text-gray-900">Actionable Recommendations</h3>
          <button
            onClick={fetchRecommendations}
            className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 text-sm"
          >
            Refresh
          </button>
        </div>

        {recommendations.length === 0 ? (
          <div className="text-center py-12">
            <LightBulbIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">No recommendations available</p>
            <p className="text-gray-400 text-sm">All customers may be low risk or recommendations are being generated</p>
          </div>
        ) : (
          <div className="space-y-4">
            {recommendations.map((rec, index) => (
              <div
                key={index}
                className="border border-gray-200 rounded-lg p-4 hover:border-primary-300 transition-colors"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3">
                    <div className="p-2 bg-primary-100 rounded-lg">
                      {getCategoryIcon(rec.category)}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <h4 className="font-semibold text-gray-900">{rec.action}</h4>
                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium border ${getPriorityColor(rec.priority)}`}>
                          {rec.priority}
                        </span>
                      </div>
                      
                      {rec.description && (
                        <p className="text-gray-600 text-sm mb-3">{rec.description}</p>
                      )}

                      {/* Customer Info */}
                      {rec.customer_name && (
                        <div className="bg-gray-50 rounded-lg p-3 mb-3">
                          <div className="flex items-center justify-between text-sm">
                            <span className="font-medium text-gray-700">Customer: {rec.customer_name}</span>
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                              rec.risk_segment === 'high' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                            }`}>
                              {rec.risk_segment?.toUpperCase()} Risk
                            </span>
                          </div>
                          {rec.churn_probability && (
                            <div className="mt-2 text-sm text-gray-600">
                              Churn Probability: {(rec.churn_probability * 100).toFixed(1)}%
                            </div>
                          )}
                        </div>
                      )}

                      {/* Business Metrics */}
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-3">
                        <div className="text-center">
                          <p className="text-xs text-gray-500">Cost</p>
                          <p className="font-semibold text-red-600">{formatCurrency(rec.estimated_cost_zar)}</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500">Expected Revenue</p>
                          <p className="font-semibold text-green-600">{formatCurrency(rec.expected_recovered_revenue_zar)}</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500">ROI</p>
                          <p className="font-semibold text-blue-600">{rec.roi_multiplier?.toFixed(1)}x</p>
                        </div>
                        <div className="text-center">
                          <p className="text-xs text-gray-500">Success Rate</p>
                          <p className="font-semibold text-purple-600">{(rec.success_probability * 100).toFixed(0)}%</p>
                        </div>
                      </div>

                      {/* Response Time */}
                      <div className="flex items-center text-sm text-gray-500 mb-3">
                        <ClockIcon className="h-4 w-4 mr-1" />
                        Response Time: {rec.response_time_hours} hours
                      </div>

                      {/* Execution Steps */}
                      {rec.execution_steps && rec.execution_steps.length > 0 && (
                        <div className="bg-blue-50 rounded-lg p-3">
                          <h5 className="font-medium text-blue-900 mb-2">Execution Steps:</h5>
                          <ol className="list-decimal list-inside space-y-1 text-sm text-blue-800">
                            {rec.execution_steps.map((step, stepIndex) => (
                              <li key={stepIndex}>{step}</li>
                            ))}
                          </ol>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>

      {/* Customer Summary */}
      {summary && summary.customer_summaries && summary.customer_summaries.length > 0 && (
        <Card>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Customers at Risk</h3>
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
                    Current Revenue
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Revenue at Risk
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {summary.customer_summaries.map((customer, index) => (
                  <tr key={index} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900">{customer.customer_name}</div>
                      <div className="text-sm text-gray-500">{customer.customer_id}</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                        customer.risk_segment === 'high' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {customer.risk_segment?.toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {(customer.churn_probability * 100).toFixed(1)}%
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatCurrency(customer.current_revenue)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      {formatCurrency(customer.potential_lost_revenue)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button
                        onClick={() => fetchCustomerRecommendations(customer.customer_id)}
                        className="text-primary-600 hover:text-primary-900"
                      >
                        View Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
};

export default ChurnRecommendations;
