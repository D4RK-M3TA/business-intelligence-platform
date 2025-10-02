import React, { useState, useEffect } from 'react';
import { Card, Button } from '../common';
import { 
  MagnifyingGlassIcon, 
  FunnelIcon,
  PlayIcon,
  DocumentArrowUpIcon,
  EyeIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

const ChurnPredictionsList = ({ predictions, onPredictChurn, onBatchPrediction, loading }) => {
  // Ensure predictions is always an array
  const safePredictions = Array.isArray(predictions) ? predictions : [];
  
  const [searchTerm, setSearchTerm] = useState('');
  const [riskFilter, setRiskFilter] = useState('all');
  const [showPredictionModal, setShowPredictionModal] = useState(false);
  const [showBatchModal, setShowBatchModal] = useState(false);
  const [selectedCustomers, setSelectedCustomers] = useState([]);
  const [customerInput, setCustomerInput] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);
  const [customers, setCustomers] = useState([]);
  const [customersLoading, setCustomersLoading] = useState(false);

  const filteredPredictions = safePredictions.filter(prediction => {
    const matchesSearch = prediction.customer_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (prediction.customer_name && prediction.customer_name.toLowerCase().includes(searchTerm.toLowerCase()));
    const matchesRisk = riskFilter === 'all' || prediction.risk_segment === riskFilter;
    return matchesSearch && matchesRisk;
  });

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

  const handlePredictChurn = () => {
    if (selectedCustomers.length > 0) {
      const customerIds = selectedCustomers.map(customer => customer.id);
      onPredictChurn(customerIds);
      setShowPredictionModal(false);
      setSelectedCustomers([]);
      setCustomerInput('');
    }
  };

  const handleBatchPrediction = () => {
    if (selectedFile) {
      onBatchPrediction(selectedFile);
      setShowBatchModal(false);
      setSelectedFile(null);
    }
  };

  const addCustomer = () => {
    if (customerInput.trim() && !selectedCustomers.includes(customerInput.trim())) {
      setSelectedCustomers([...selectedCustomers, customerInput.trim()]);
      setCustomerInput('');
    }
  };

  const removeCustomer = (customer) => {
    setSelectedCustomers(selectedCustomers.filter(c => c !== customer));
  };

  const fetchCustomers = async () => {
    setCustomersLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/customers/', {
        headers: {
          'Content-Type': 'application/json'
        }
      });
      if (response.ok) {
        const data = await response.json();
        setCustomers(data.customers || []);
        console.log('Fetched customers:', data.customers);
      } else {
        console.error('Failed to fetch customers:', response.status, response.statusText);
      }
    } catch (error) {
      console.error('Error fetching customers:', error);
    } finally {
      setCustomersLoading(false);
    }
  };

  const handleCustomerSelect = (customerId) => {
    const customer = customers.find(c => c.id === customerId);
    if (customer && !selectedCustomers.find(c => c.id === customerId)) {
      setSelectedCustomers([...selectedCustomers, customer]);
    }
  };

  // Fetch customers when modal opens
  useEffect(() => {
    if (showPredictionModal && customers.length === 0) {
      console.log('Modal opened, fetching customers...');
      fetchCustomers();
    }
  }, [showPredictionModal]);

  return (
    <div className="space-y-6">
      {/* Header with Actions */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Churn Predictions</h2>
          <p className="text-sm text-gray-600">
            {filteredPredictions.length} of {(predictions || []).length} predictions
          </p>
        </div>
        <div className="flex space-x-3">
          <Button
            onClick={() => setShowPredictionModal(true)}
            className="flex items-center space-x-2"
          >
            <PlayIcon className="h-4 w-4" />
            <span>Predict Churn</span>
          </Button>
          <Button
            onClick={() => setShowBatchModal(true)}
            variant="secondary"
            className="flex items-center space-x-2"
          >
            <DocumentArrowUpIcon className="h-4 w-4" />
            <span>Batch Upload</span>
          </Button>
        </div>
      </div>

      {/* Filters */}
      <Card>
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <div className="relative">
              <MagnifyingGlassIcon className="h-5 w-5 absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder="Search customers..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="pl-10 pr-4 py-2 w-full border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <FunnelIcon className="h-5 w-5 text-gray-400" />
            <select
              value={riskFilter}
              onChange={(e) => setRiskFilter(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="all">All Risk Levels</option>
              <option value="low">Low Risk</option>
              <option value="medium">Medium Risk</option>
              <option value="high">High Risk</option>
              <option value="critical">Critical Risk</option>
            </select>
          </div>
        </div>
      </Card>

      {/* Predictions Table */}
      <Card>
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
          </div>
        ) : filteredPredictions.length > 0 ? (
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
                    Status
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Date
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredPredictions.map((prediction) => (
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
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center">
                        <div className="text-sm font-medium text-gray-900">
                          {(prediction.churn_probability * 100).toFixed(1)}%
                        </div>
                        {(prediction.is_high_risk || prediction.risk_segment === 'high' || prediction.risk_segment === 'critical') && (
                          <ExclamationTriangleIcon className="h-4 w-4 text-red-500 ml-1" />
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                      <span className=                        {(prediction.predicted_volume_change_pct || 0) < 0 ? 'text-red-600' : 'text-green-600'}>
                        {(prediction.predicted_volume_change_pct || 0) > 0 ? '+' : ''}
                        {(prediction.predicted_volume_change_pct || 0).toFixed(1)}%
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                              R{(prediction.potential_lost_revenue || 0).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                        (prediction.is_contacted || false)
                          ? 'text-green-800 bg-green-100' 
                          : 'text-yellow-800 bg-yellow-100'
                      }`}>
                        {(prediction.is_contacted || false) ? 'Contacted' : 'Not Contacted'}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                                              {prediction.as_of_date ? new Date(prediction.as_of_date).toLocaleDateString() : 
                         prediction.prediction_date ? new Date(prediction.prediction_date).toLocaleDateString() : 
                         'N/A'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <Button
                        variant="text"
                        size="sm"
                        onClick={() => {/* TODO: View details */}}
                        className="flex items-center space-x-1"
                      >
                        <EyeIcon className="h-4 w-4" />
                        <span>View</span>
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-12">
            <p className="text-gray-500">No predictions found</p>
            <Button
              onClick={() => setShowPredictionModal(true)}
              className="mt-4"
            >
              Create First Prediction
            </Button>
          </div>
        )}
      </Card>

      {/* Prediction Modal */}
      {showPredictionModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Predict Churn for Customers</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Select Customers
                  </label>
                  {customersLoading ? (
                    <div className="flex items-center justify-center py-4">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary-500"></div>
                      <span className="ml-2 text-sm text-gray-500">Loading customers...</span>
                    </div>
                  ) : (
                    <select
                      onChange={(e) => handleCustomerSelect(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                      defaultValue=""
                    >
                      <option value="" disabled>Choose a customer...</option>
                      {customers.map((customer) => (
                        <option key={customer.id} value={customer.id}>
                          {customer.display_name}
                        </option>
                      ))}
                    </select>
                  )}
                </div>
                <div className="flex space-x-2">
                  <Button
                    onClick={() => setShowPredictionModal(false)}
                    variant="secondary"
                    size="sm"
                  >
                    Cancel
                  </Button>
                </div>
                {selectedCustomers.length > 0 && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Selected Customers ({selectedCustomers.length})
                    </label>
                    <div className="max-h-32 overflow-y-auto border border-gray-300 rounded-md p-2">
                      {selectedCustomers.map((customer, index) => (
                        <div key={customer.id} className="flex items-center justify-between py-1">
                          <span className="text-sm">{customer.display_name}</span>
                          <button
                            onClick={() => removeCustomer(customer)}
                            className="text-red-500 hover:text-red-700"
                          >
                            ×
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
                {selectedCustomers.length > 0 && (
                  <Button
                    onClick={handlePredictChurn}
                    className="w-full"
                    disabled={loading}
                  >
                    {loading ? 'Predicting...' : `Predict Churn for ${selectedCustomers.length} Customers`}
                  </Button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Batch Upload Modal */}
      {showBatchModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Batch Upload Customers</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Upload CSV File
                  </label>
                  <input
                    type="file"
                    accept=".csv"
                    onChange={(e) => setSelectedFile(e.target.files[0])}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                  <p className="text-xs text-gray-500 mt-1">
                    CSV should contain a "Customer" or "customer_id" column
                  </p>
                </div>
                <div className="flex space-x-2">
                  <Button
                    onClick={handleBatchPrediction}
                    disabled={!selectedFile || loading}
                    className="flex-1"
                  >
                    {loading ? 'Uploading...' : 'Upload and Predict'}
                  </Button>
                  <Button
                    onClick={() => setShowBatchModal(false)}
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

export default ChurnPredictionsList;
