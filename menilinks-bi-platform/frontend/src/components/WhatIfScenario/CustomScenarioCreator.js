import React, { useState } from 'react';

const CustomScenarioCreator = ({ onScenarioCreated }) => {
  const [formData, setFormData] = useState({
    name: '',
    type: 'combined',
    // Revenue parameters
    sale_price_change: '',
    quantity_change: '',
    // Cost parameters
    labor_change: '',
    utilities_change: '',
    maintenance_change: '',
    chemicals_change: '',
    admin_change: '',
    cost_price_change: '',
    // Market parameters
    chrome_price_change: ''
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      // Filter out empty values
      const filteredData = Object.fromEntries(
        Object.entries(formData).filter(([key, value]) => 
          value !== '' && value !== null && value !== undefined
        )
      );

      const response = await fetch('/api/v1/scenarios/scenarios/create-custom/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(filteredData)
      });

      const data = await response.json();

      if (data.status === 'success') {
        setResult({
          type: 'success',
          message: data.message,
          scenario: data
        });
        
        // Notify parent component
        if (onScenarioCreated) {
          onScenarioCreated(data);
        }
      } else {
        setResult({
          type: 'error',
          message: data.message || 'Failed to create scenario'
        });
      }
    } catch (error) {
      setResult({
        type: 'error',
        message: `Network error: ${error.message}`
      });
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      type: 'combined',
      sale_price_change: '',
      quantity_change: '',
      labor_change: '',
      utilities_change: '',
      maintenance_change: '',
      chemicals_change: '',
      admin_change: '',
      cost_price_change: '',
      chrome_price_change: ''
    });
    setResult(null);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">Create Custom Scenario</h2>
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Basic Information */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Scenario Name
              </label>
              <input
                type="text"
                name="name"
                value={formData.name}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Enter scenario name"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Scenario Type
              </label>
              <select
                name="type"
                value={formData.type}
                onChange={handleInputChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="combined">Combined</option>
                <option value="cost">Cost</option>
                <option value="price">Price</option>
                <option value="operational">Operational</option>
                <option value="market">Market</option>
                <option value="volume">Volume</option>
              </select>
            </div>
          </div>

          {/* Revenue Parameters */}
          <div className="border-t pt-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Revenue Parameters</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Sale Price Change (%)
                </label>
                <input
                  type="number"
                  name="sale_price_change"
                  value={formData.sale_price_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 15 for 15% increase"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Quantity Change (%)
                </label>
                <input
                  type="number"
                  name="quantity_change"
                  value={formData.quantity_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 20 for 20% increase"
                  step="0.1"
                />
              </div>
            </div>
          </div>

          {/* Cost Parameters */}
          <div className="border-t pt-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Cost Parameters</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Labor Change (%)
                </label>
                <input
                  type="number"
                  name="labor_change"
                  value={formData.labor_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., -10 for 10% decrease"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Utilities Change (%)
                </label>
                <input
                  type="number"
                  name="utilities_change"
                  value={formData.utilities_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., -15 for 15% decrease"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Maintenance Change (%)
                </label>
                <input
                  type="number"
                  name="maintenance_change"
                  value={formData.maintenance_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., -5 for 5% decrease"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Chemicals Change (%)
                </label>
                <input
                  type="number"
                  name="chemicals_change"
                  value={formData.chemicals_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 5 for 5% increase"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Admin Change (%)
                </label>
                <input
                  type="number"
                  name="admin_change"
                  value={formData.admin_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 0 for no change"
                  step="0.1"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Cost Price Change (%)
                </label>
                <input
                  type="number"
                  name="cost_price_change"
                  value={formData.cost_price_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 10 for 10% increase"
                  step="0.1"
                />
              </div>
            </div>
          </div>

          {/* Market Parameters */}
          <div className="border-t pt-4">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Market Parameters</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Chrome Ore Price Change (%)
                </label>
                <input
                  type="number"
                  name="chrome_price_change"
                  value={formData.chrome_price_change}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., 25 for 25% increase"
                  step="0.1"
                />
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-end space-x-4 pt-4 border-t">
            <button
              type="button"
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 border border-gray-300 rounded-md hover:bg-gray-200 focus:outline-none focus:ring-2 focus:ring-gray-500 disabled:opacity-50"
              onClick={resetForm}
              disabled={loading}
            >
              Reset
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 border border-transparent rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
              disabled={loading}
            >
              {loading ? 'Creating...' : 'Create & Analyze Scenario'}
            </button>
          </div>
        </form>

        {/* Result Display */}
        {result && (
          <div className={`mt-6 p-4 rounded-md ${
            result.type === 'success' 
              ? 'bg-green-50 border border-green-200' 
              : 'bg-red-50 border border-red-200'
          }`}>
            <div className={`text-sm font-medium ${
              result.type === 'success' ? 'text-green-800' : 'text-red-800'
            }`}>
              {result.message}
            </div>
            {result.scenario && (
              <div className="mt-2 text-sm text-gray-600">
                <p>Scenario ID: {result.scenario.scenario_id}</p>
                <p>Changes Applied: {Object.keys(result.scenario.changes).length} parameters</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default CustomScenarioCreator;

