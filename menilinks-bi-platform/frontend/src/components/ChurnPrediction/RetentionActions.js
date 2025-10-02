import React, { useState, useEffect } from 'react';
import { Card, Button } from '../common';
import { 
  UserGroupIcon, 
  PlusIcon,
  CheckCircleIcon,
  CurrencyDollarIcon
} from '@heroicons/react/24/outline';

const RetentionActions = ({ actions, onRefresh }) => {
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [filter, setFilter] = useState('all');
  const [newAction, setNewAction] = useState({
    customer_id: '',
    action_type: 'contact',
    action_description: '',
    cost: '',
    expected_revenue_impact: '',
    planned_date: '',
    notes: ''
  });
  const [customers, setCustomers] = useState([]);
  const [customersLoading, setCustomersLoading] = useState(false);

  const filteredActions = actions.filter(action => {
    switch (filter) {
      case 'pending':
        return action.result === 'pending';
      case 'successful':
        return action.result === 'successful';
      case 'failed':
        return action.result === 'failed';
      default:
        return true;
    }
  });

  const getResultColor = (result) => {
    switch (result) {
      case 'successful':
        return 'text-green-600 bg-green-100';
      case 'partial':
        return 'text-yellow-600 bg-yellow-100';
      case 'failed':
        return 'text-red-600 bg-red-100';
      case 'pending':
        return 'text-blue-600 bg-blue-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const getActionTypeIcon = (type) => {
    switch (type) {
      case 'contact':
        return <UserGroupIcon className="h-5 w-5" />;
      case 'discount':
        return <CurrencyDollarIcon className="h-5 w-5" />;
      case 'service':
        return <CheckCircleIcon className="h-5 w-5" />;
      case 'training':
        return <UserGroupIcon className="h-5 w-5" />;
      case 'visit':
        return <UserGroupIcon className="h-5 w-5" />;
      default:
        return <UserGroupIcon className="h-5 w-5" />;
    }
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
        console.log('Fetched customers for retention actions:', data.customers);
      } else {
        console.error('Failed to fetch customers:', response.status, response.statusText);
      }
    } catch (error) {
      console.error('Error fetching customers:', error);
    } finally {
      setCustomersLoading(false);
    }
  };

  const handleCreateAction = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/churn/retention-actions/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify(newAction)
      });
      
      if (response.ok) {
        setShowCreateModal(false);
        setNewAction({
          customer_id: '',
          action_type: 'contact',
          action_description: '',
          cost: '',
          expected_revenue_impact: '',
          planned_date: '',
          notes: ''
        });
        onRefresh();
      }
    } catch (error) {
      console.error('Error creating retention action:', error);
    }
  };

  // Fetch customers when modal opens
  useEffect(() => {
    if (showCreateModal && customers.length === 0) {
      fetchCustomers();
    }
  }, [showCreateModal]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Retention Actions</h2>
          <p className="text-sm text-gray-600">
            {filteredActions.length} of {actions.length} actions
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2 focus:ring-primary-500 focus:border-primary-500"
          >
            <option value="all">All Actions</option>
            <option value="pending">Pending</option>
            <option value="successful">Successful</option>
            <option value="failed">Failed</option>
          </select>
          <Button
            onClick={() => setShowCreateModal(true)}
            className="flex items-center space-x-2"
          >
            <PlusIcon className="h-4 w-4" />
            <span>New Action</span>
          </Button>
        </div>
      </div>

      {/* Actions List */}
      <Card>
        {filteredActions.length > 0 ? (
          <div className="space-y-4">
            {filteredActions.map((action) => (
              <div
                key={action.id}
                className="border rounded-lg p-4 hover:bg-gray-50"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3 flex-1">
                    {getActionTypeIcon(action.action_type)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <h3 className="text-sm font-medium text-gray-900">
                          {action.customer_id}
                        </h3>
                        <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                          {action.action_type}
                        </span>
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getResultColor(action.result)}`}>
                          {action.result}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-2">{action.action_description}</p>
                      <div className="flex items-center space-x-4 text-xs text-gray-500">
                        <span>Planned: {new Date(action.planned_date).toLocaleDateString()}</span>
                        {action.executed_date && (
                          <span>Executed: {new Date(action.executed_date).toLocaleDateString()}</span>
                        )}
                        {action.cost && (
                          <span>Cost: R{parseFloat(action.cost).toLocaleString()}</span>
                        )}
                        {action.expected_revenue_impact && (
                          <span>Expected Impact: R{parseFloat(action.expected_revenue_impact).toLocaleString()}</span>
                        )}
                        {action.actual_revenue_impact && (
                          <span>Actual Impact: R{parseFloat(action.actual_revenue_impact).toLocaleString()}</span>
                        )}
                      </div>
                      {action.notes && (
                        <p className="text-xs text-gray-500 mt-1">Notes: {action.notes}</p>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <UserGroupIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">No retention actions found</p>
            <Button
              onClick={() => setShowCreateModal(true)}
              className="mt-4"
            >
              Create First Action
            </Button>
          </div>
        )}
      </Card>

      {/* Create Action Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
            <div className="mt-3">
              <h3 className="text-lg font-medium text-gray-900 mb-4">Create Retention Action</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Customer
                  </label>
                  {customersLoading ? (
                    <div className="flex items-center justify-center py-4">
                      <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary-500"></div>
                      <span className="ml-2 text-sm text-gray-500">Loading customers...</span>
                    </div>
                  ) : (
                    <select
                      value={newAction.customer_id}
                      onChange={(e) => setNewAction({...newAction, customer_id: e.target.value})}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                    >
                      <option value="">Choose a customer...</option>
                      {customers.map((customer) => (
                        <option key={customer.id} value={customer.id}>
                          {customer.display_name}
                        </option>
                      ))}
                    </select>
                  )}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Action Type
                  </label>
                  <select
                    value={newAction.action_type}
                    onChange={(e) => setNewAction({...newAction, action_type: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  >
                    <option value="contact">Customer Contact</option>
                    <option value="discount">Discount Offer</option>
                    <option value="service">Service Improvement</option>
                    <option value="training">Customer Training</option>
                    <option value="visit">Site Visit</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Description
                  </label>
                  <textarea
                    value={newAction.action_description}
                    onChange={(e) => setNewAction({...newAction, action_description: e.target.value})}
                    rows="3"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Cost (R)
                    </label>
                    <input
                      type="number"
                      value={newAction.cost}
                      onChange={(e) => setNewAction({...newAction, cost: e.target.value})}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Expected Revenue Impact (R)
                    </label>
                    <input
                      type="number"
                      value={newAction.expected_revenue_impact}
                      onChange={(e) => setNewAction({...newAction, expected_revenue_impact: e.target.value})}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Planned Date
                  </label>
                  <input
                    type="date"
                    value={newAction.planned_date}
                    onChange={(e) => setNewAction({...newAction, planned_date: e.target.value})}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Notes
                  </label>
                  <textarea
                    value={newAction.notes}
                    onChange={(e) => setNewAction({...newAction, notes: e.target.value})}
                    rows="2"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
                <div className="flex space-x-2">
                  <Button
                    onClick={handleCreateAction}
                    className="flex-1"
                    disabled={!newAction.customer_id || !newAction.action_description || !newAction.planned_date}
                  >
                    Create Action
                  </Button>
                  <Button
                    onClick={() => setShowCreateModal(false)}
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

export default RetentionActions;
