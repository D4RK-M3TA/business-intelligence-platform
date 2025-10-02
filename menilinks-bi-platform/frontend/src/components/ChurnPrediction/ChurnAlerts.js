import React, { useState } from 'react';
import { Card, Button } from '../common';
import { 
  BellIcon, 
  ExclamationTriangleIcon,
  CheckCircleIcon,
  EyeIcon
} from '@heroicons/react/24/outline';

const ChurnAlerts = ({ alerts, onRefresh }) => {
  const [filter, setFilter] = useState('all');

  const filteredAlerts = alerts.filter(alert => {
    switch (filter) {
      case 'unread':
        return !alert.is_read;
      case 'unresolved':
        return !alert.is_resolved;
      case 'high':
        return alert.severity === 'high' || alert.severity === 'critical';
      default:
        return true;
    }
  });

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical':
        return 'text-red-600 bg-red-100';
      case 'high':
        return 'text-orange-600 bg-orange-100';
      case 'medium':
        return 'text-yellow-600 bg-yellow-100';
      case 'low':
        return 'text-green-600 bg-green-100';
      default:
        return 'text-gray-600 bg-gray-100';
    }
  };

  const getAlertIcon = (severity) => {
    switch (severity) {
      case 'critical':
      case 'high':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-600" />;
      case 'medium':
        return <BellIcon className="h-5 w-5 text-yellow-600" />;
      case 'low':
        return <CheckCircleIcon className="h-5 w-5 text-green-600" />;
      default:
        return <BellIcon className="h-5 w-5 text-gray-600" />;
    }
  };

  const handleMarkAsRead = async (alertId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/churn/alerts/${alertId}/update/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({ is_read: true })
      });
      
      if (response.ok) {
        onRefresh();
      }
    } catch (error) {
      console.error('Error marking alert as read:', error);
    }
  };

  const handleMarkAsResolved = async (alertId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/churn/alerts/${alertId}/update/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        },
        body: JSON.stringify({ is_resolved: true })
      });
      
      if (response.ok) {
        onRefresh();
      }
    } catch (error) {
      console.error('Error marking alert as resolved:', error);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Churn Alerts</h2>
          <p className="text-sm text-gray-600">
            {filteredAlerts.length} of {alerts.length} alerts
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="border border-gray-300 rounded-md px-3 py-2 focus:ring-primary-500 focus:border-primary-500"
          >
            <option value="all">All Alerts</option>
            <option value="unread">Unread</option>
            <option value="unresolved">Unresolved</option>
            <option value="high">High Priority</option>
          </select>
          <Button onClick={onRefresh} variant="secondary" size="sm">
            Refresh
          </Button>
        </div>
      </div>

      {/* Alerts List */}
      <Card>
        {filteredAlerts.length > 0 ? (
          <div className="space-y-4">
            {filteredAlerts.map((alert) => (
              <div
                key={alert.id}
                className={`border rounded-lg p-4 ${
                  alert.is_read ? 'bg-gray-50' : 'bg-white'
                } ${!alert.is_resolved ? 'border-l-4 border-l-red-500' : ''}`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3 flex-1">
                    {getAlertIcon(alert.severity)}
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <h3 className="text-sm font-medium text-gray-900">
                          {alert.title}
                        </h3>
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getSeverityColor(alert.severity)}`}>
                          {alert.severity}
                        </span>
                        {!alert.is_read && (
                          <span className="inline-flex px-2 py-1 text-xs font-semibold rounded-full bg-blue-100 text-blue-800">
                            New
                          </span>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mb-2">{alert.message}</p>
                      <div className="flex items-center space-x-4 text-xs text-gray-500">
                        <span>Customer: {alert.customer_id}</span>
                        <span>Churn Probability: {(alert.churn_probability * 100).toFixed(1)}%</span>
                        <span>Risk: {alert.risk_segment}</span>
                        <span>{new Date(alert.created_at).toLocaleDateString()}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    {!alert.is_read && (
                      <Button
                        onClick={() => handleMarkAsRead(alert.id)}
                        variant="text"
                        size="sm"
                        className="text-blue-600 hover:text-blue-800"
                      >
                        <EyeIcon className="h-4 w-4" />
                      </Button>
                    )}
                    {!alert.is_resolved && (
                      <Button
                        onClick={() => handleMarkAsResolved(alert.id)}
                        variant="text"
                        size="sm"
                        className="text-green-600 hover:text-green-800"
                      >
                        <CheckCircleIcon className="h-4 w-4" />
                      </Button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-12">
            <BellIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">No alerts found</p>
          </div>
        )}
      </Card>
    </div>
  );
};

export default ChurnAlerts;


