import React, { useState, useEffect, useCallback } from 'react';
import { useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button, Table, Modal } from '../components/common';
import Input from '../components/common/Input';
import api from '../services/api';
import {
  BellIcon,
  ExclamationTriangleIcon,
  InformationCircleIcon,
  CheckCircleIcon,
  XCircleIcon,
  EyeIcon,
  TrashIcon,
  Cog6ToothIcon,
  PlusIcon,
  MagnifyingGlassIcon,
  ClockIcon,
  BellSlashIcon,
  ArrowPathIcon
} from '@heroicons/react/24/outline';

const Alerts = () => {
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('active');
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterSeverity, setFilterSeverity] = useState('all');
  const [filterCategory, setFilterCategory] = useState('all');
  const [loading, setLoading] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState(null);
  
  // Real data state
  const [alertSummary, setAlertSummary] = useState(null);
  const [activeAlerts, setActiveAlerts] = useState([]);
  const [alertHistory, setAlertHistory] = useState([]);
  const [alertCategories, setAlertCategories] = useState([]);
  const [alertSeverities, setAlertSeverities] = useState([]);
  const [pagination, setPagination] = useState({
    page: 1,
    pageSize: 10,
    total: 0,
    hasNext: false,
    hasPrevious: false
  });

  const tabs = [
    { id: 'active', label: 'Active Alerts', icon: BellIcon },
    { id: 'history', label: 'Alert History', icon: ClockIcon },
    { id: 'rules', label: 'Alert Rules', icon: Cog6ToothIcon },
    { id: 'settings', label: 'Settings', icon: Cog6ToothIcon }
  ];

  // API functions
  const fetchAlertSummary = useCallback(async () => {
    try {
      const response = await api.get('/alerts/api/summary/');
      setAlertSummary(response.data.summary);
    } catch (error) {
      console.error('Error fetching alert summary:', error);
    }
  }, []);

  const fetchActiveAlerts = useCallback(async (page = 1) => {
    setLoading(true);
    try {
      const params = {
        page: page.toString(),
        page_size: pagination.pageSize.toString(),
        ...(filterSeverity !== 'all' && { severity: filterSeverity }),
        ...(filterCategory !== 'all' && { category: filterCategory }),
        ...(searchTerm && { search: searchTerm }),
      };

      const response = await api.get('/alerts/api/active/', { params });
      setActiveAlerts(response.data.alerts);
      setPagination(response.data.pagination);
    } catch (error) {
      console.error('Error fetching active alerts:', error);
    } finally {
      setLoading(false);
    }
  }, [filterSeverity, filterCategory, searchTerm, pagination.pageSize]);

  const fetchAlertHistory = useCallback(async (page = 1) => {
    setLoading(true);
    try {
      const params = {
        page: page.toString(),
        page_size: pagination.pageSize.toString(),
      };

      const response = await api.get('/alerts/api/history/', { params });
      setAlertHistory(response.data.alerts);
      setPagination(response.data.pagination);
    } catch (error) {
      console.error('Error fetching alert history:', error);
    } finally {
      setLoading(false);
    }
  }, [pagination.pageSize]);

  const fetchAlertCategories = useCallback(async () => {
    try {
      const response = await api.get('/alerts/api/categories/');
      setAlertCategories(response.data.categories);
    } catch (error) {
      console.error('Error fetching alert categories:', error);
    }
  }, []);

  const fetchAlertSeverities = useCallback(async () => {
    try {
      const response = await api.get('/alerts/api/severities/');
      setAlertSeverities(response.data.severities);
    } catch (error) {
      console.error('Error fetching alert severities:', error);
    }
  }, []);

  // Load data on component mount and when filters change
  useEffect(() => {
    fetchAlertSummary();
    fetchAlertCategories();
    fetchAlertSeverities();
  }, [fetchAlertSummary, fetchAlertCategories, fetchAlertSeverities]);

  useEffect(() => {
    if (activeTab === 'active') {
      fetchActiveAlerts(1);
    } else if (activeTab === 'history') {
      fetchAlertHistory(1);
    }
  }, [activeTab, fetchActiveAlerts, fetchAlertHistory]);

  useEffect(() => {
    if (activeTab === 'active') {
      fetchActiveAlerts(1);
    }
  }, [filterSeverity, filterCategory, searchTerm, fetchActiveAlerts]);


  // Alert action handlers
  const handleAcknowledgeAlert = async (alert) => {
    try {
      await api.post(`/alerts/api/${alert.id}/acknowledge/`);
      toast.success(`Alert acknowledged: ${alert.title}`);
      fetchActiveAlerts(pagination.page);
      fetchAlertSummary();
    } catch (error) {
      console.error('Error acknowledging alert:', error);
      toast.error('Failed to acknowledge alert');
    }
  };

  const handleResolveAlert = async (alert) => {
    try {
      await api.post(`/alerts/api/${alert.id}/resolve/`);
      toast.success(`Alert resolved: ${alert.title}`);
      fetchActiveAlerts(pagination.page);
      fetchAlertSummary();
    } catch (error) {
      console.error('Error resolving alert:', error);
      toast.error('Failed to resolve alert');
    }
  };

  const handleBulkAcknowledge = async () => {
    const unacknowledgedAlerts = activeAlerts.filter(alert => alert.status === 'active');
    if (unacknowledgedAlerts.length === 0) {
      toast.info('No unacknowledged alerts to acknowledge');
      return;
    }

    try {
      await api.post('/alerts/api/bulk-acknowledge/', {
        alert_ids: unacknowledgedAlerts.map(alert => alert.id)
      });
      toast.success(`${unacknowledgedAlerts.length} alerts acknowledged`);
      fetchActiveAlerts(pagination.page);
      fetchAlertSummary();
    } catch (error) {
      console.error('Error bulk acknowledging alerts:', error);
      toast.error('Failed to acknowledge alerts');
    }
  };

  const handleRefresh = () => {
    if (activeTab === 'active') {
      fetchActiveAlerts(pagination.page);
    } else if (activeTab === 'history') {
      fetchAlertHistory(pagination.page);
    }
    fetchAlertSummary();
  };

  // Transform real alert data for display
  const transformAlertForDisplay = (alert) => ({
    id: alert.id,
    title: alert.title,
    description: alert.message,
    severity: alert.severity,
    category: alert.category || alert.context_data?.category || 'General',
    source: alert.source || alert.context_data?.source || 'System',
    triggeredAt: alert.triggered_at_formatted || alert.triggered_at,
    status: alert.status,
    acknowledged: alert.status === 'acknowledged',
    acknowledgedBy: alert.acknowledged_by_name,
    acknowledgedAt: alert.acknowledged_at_formatted,
    resolvedBy: alert.resolved_by_name,
    resolvedAt: alert.resolved_at_formatted,
    triggeredValue: alert.triggered_value,
    expectedValue: alert.expected_value,
    deviationPercentage: alert.deviation_percentage
  });

  const displayActiveAlerts = activeAlerts.map(transformAlertForDisplay);
  const displayAlertHistory = alertHistory.map(transformAlertForDisplay);

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return <XCircleIcon className="h-5 w-5 text-red-500" />;
      case 'high':
        return <ExclamationTriangleIcon className="h-5 w-5 text-orange-500" />;
      case 'warning':
        return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />;
      case 'medium':
        return <InformationCircleIcon className="h-5 w-5 text-blue-500" />;
      case 'info':
        return <InformationCircleIcon className="h-5 w-5 text-gray-500" />;
      default:
        return <InformationCircleIcon className="h-5 w-5 text-gray-500" />;
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-100 text-red-800';
      case 'high':
        return 'bg-orange-100 text-orange-800';
      case 'warning':
        return 'bg-yellow-100 text-yellow-800';
      case 'medium':
        return 'bg-blue-100 text-blue-800';
      case 'info':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const activeAlertsColumns = [
    { 
      key: 'severity', 
      label: 'Severity', 
      sortable: true,
      render: (value) => (
        <div className="flex items-center">
          {getSeverityIcon(value)}
          <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getSeverityColor(value)}`}>
            {value.charAt(0).toUpperCase() + value.slice(1)}
          </span>
        </div>
      )
    },
    { key: 'title', label: 'Alert Title', sortable: true },
    { key: 'category', label: 'Category', sortable: true },
    { key: 'source', label: 'Source', sortable: true },
    { 
      key: 'acknowledged', 
      label: 'Status', 
      sortable: true,
      render: (value, row) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value ? 'bg-blue-100 text-blue-800' : 'bg-red-100 text-red-800'
        }`}>
          {value ? 'Acknowledged' : 'Unacknowledged'}
        </span>
      )
    },
    { key: 'triggeredAt', label: 'Triggered At', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewAlert(row)}
          >
            View
          </Button>
          {!row.acknowledged && (
            <Button
              variant="ghost"
              size="sm"
              icon={CheckCircleIcon}
              onClick={() => handleAcknowledgeAlert(row)}
            >
              Acknowledge
            </Button>
          )}
          <Button
            variant="ghost"
            size="sm"
            icon={XCircleIcon}
            onClick={() => handleResolveAlert(row)}
            className="text-green-600 hover:text-green-700"
          >
            Resolve
          </Button>
        </div>
      )
    }
  ];

  const historyColumns = [
    { 
      key: 'severity', 
      label: 'Severity', 
      sortable: true,
      render: (value) => (
        <div className="flex items-center">
          {getSeverityIcon(value)}
          <span className={`ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getSeverityColor(value)}`}>
            {value.charAt(0).toUpperCase() + value.slice(1)}
          </span>
        </div>
      )
    },
    { key: 'title', label: 'Alert Title', sortable: true },
    { key: 'category', label: 'Category', sortable: true },
    { key: 'triggeredAt', label: 'Triggered At', sortable: true },
    { key: 'resolvedAt', label: 'Resolved At', sortable: true },
    { key: 'resolvedBy', label: 'Resolved By', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewAlert(row)}
          >
            View
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={TrashIcon}
            onClick={() => handleDeleteAlert(row)}
            className="text-red-600 hover:text-red-700"
          >
            Delete
          </Button>
        </div>
      )
    }
  ];

  const rulesColumns = [
    { key: 'name', label: 'Rule Name', sortable: true },
    { key: 'condition', label: 'Condition', sortable: false },
    { 
      key: 'severity', 
      label: 'Severity', 
      sortable: true,
      render: (value) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getSeverityColor(value)}`}>
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      )
    },
    { 
      key: 'enabled', 
      label: 'Status', 
      sortable: true,
      render: (value) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
        }`}>
          {value ? 'Enabled' : 'Disabled'}
        </span>
      )
    },
    { key: 'triggerCount', label: 'Trigger Count', sortable: true },
    { key: 'lastTriggered', label: 'Last Triggered', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => handleToggleRule(row)}
          >
            {row.enabled ? 'Disable' : 'Enable'}
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={Cog6ToothIcon}
            onClick={() => handleEditRule(row)}
          >
            Edit
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={TrashIcon}
            onClick={() => handleDeleteRule(row)}
            className="text-red-600 hover:text-red-700"
          >
            Delete
          </Button>
        </div>
      )
    }
  ];

  // Filter alerts (now handled by backend API)
  const filteredActiveAlerts = displayActiveAlerts;

  const handleViewAlert = (alert) => {
    setSelectedAlert(alert);
    toast(`Viewing alert: ${alert.title}`);
  };

  const handleDeleteAlert = (alert) => {
    toast.success(`Alert deleted: ${alert.title}`);
  };

  const handleToggleRule = (rule) => {
    const action = rule.enabled ? 'disabled' : 'enabled';
    toast.success(`Rule ${action}: ${rule.name}`);
  };

  const handleEditRule = (rule) => {
    toast(`Editing rule: ${rule.name}`);
  };

  const handleDeleteRule = (rule) => {
    toast.success(`Rule deleted: ${rule.name}`);
  };

  const handleCreateAlert = () => {
    setShowCreateModal(true);
  };

  const handleCreateRule = () => {
    toast.success('New alert rule created');
    setShowCreateModal(false);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Alerts & Notifications</h1>
          <p className="mt-1 text-sm text-gray-500">
            Monitor and manage system alerts and notifications
          </p>
        </div>
        <div className="mt-4 sm:mt-0 flex space-x-3">
          <Button variant="outline" icon={BellSlashIcon}>
            Mute All
          </Button>
          <Button variant="primary" icon={PlusIcon} onClick={handleCreateAlert}>
            Create Alert Rule
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <BellIcon className="h-8 w-8 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Active Alerts</p>
              <p className="text-2xl font-semibold text-gray-900">
                {alertSummary?.total_active || 0}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <XCircleIcon className="h-8 w-8 text-red-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Critical</p>
              <p className="text-2xl font-semibold text-gray-900">
                {alertSummary?.critical_count || 0}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ExclamationTriangleIcon className="h-8 w-8 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Unacknowledged</p>
              <p className="text-2xl font-semibold text-gray-900">
                {alertSummary?.unacknowledged_count || 0}
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <Cog6ToothIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Resolved</p>
              <p className="text-2xl font-semibold text-gray-900">
                {alertSummary?.total_resolved || 0}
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
      {activeTab === 'active' && (
        <Card className="p-6">
          {/* Filters */}
          <div className="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
            <div className="flex space-x-4">
              <div className="relative">
                <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search alerts..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <select
                value={filterSeverity}
                onChange={(e) => setFilterSeverity(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Severities</option>
                {alertSeverities.map(severity => (
                  <option key={severity} value={severity}>
                    {severity.charAt(0).toUpperCase() + severity.slice(1)}
                  </option>
                ))}
              </select>
              <select
                value={filterCategory}
                onChange={(e) => setFilterCategory(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Categories</option>
                {alertCategories.map(category => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </div>
            <div className="flex space-x-2">
              <Button variant="outline" icon={CheckCircleIcon} onClick={handleBulkAcknowledge}>
                Acknowledge All
              </Button>
              <Button variant="outline" icon={ArrowPathIcon} onClick={handleRefresh}>
                Refresh
              </Button>
            </div>
          </div>

          <Table
            columns={activeAlertsColumns}
            data={filteredActiveAlerts}
            loading={loading}
            sortable
            pagination={pagination}
            pageSize={pagination.pageSize}
          />
        </Card>
      )}

      {activeTab === 'history' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Alert History</h3>
            <p className="text-sm text-gray-500">View resolved and dismissed alerts</p>
          </div>
          
          <Table
            columns={historyColumns}
            data={displayAlertHistory}
            loading={loading}
            sortable
            pagination={pagination}
            pageSize={pagination.pageSize}
          />
        </Card>
      )}

      {activeTab === 'rules' && (
        <Card className="p-6">
          <div className="mb-4 flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Alert Rules</h3>
              <p className="text-sm text-gray-500">Configure automated alert conditions</p>
            </div>
            <Button variant="primary" icon={PlusIcon} onClick={handleCreateAlert}>
              Create Rule
            </Button>
          </div>
          
          <Table
            columns={rulesColumns}
            data={[]}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'settings' && (
        <Card className="p-6">
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Notification Settings</h3>
              
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">Email Notifications</h4>
                    <p className="text-sm text-gray-500">Receive alerts via email</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
                
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">SMS Notifications</h4>
                    <p className="text-sm text-gray-500">Receive critical alerts via SMS</p>
                  </div>
                  <input type="checkbox" className="h-4 w-4 text-blue-600" />
                </div>
                
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">Browser Notifications</h4>
                    <p className="text-sm text-gray-500">Show desktop notifications</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
                
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">Slack Integration</h4>
                    <p className="text-sm text-gray-500">Send alerts to Slack channels</p>
                  </div>
                  <input type="checkbox" className="h-4 w-4 text-blue-600" />
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Alert Thresholds</h3>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    CPU Usage Threshold (%)
                  </label>
                  <Input type="number" defaultValue="80" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Memory Usage Threshold (%)
                  </label>
                  <Input type="number" defaultValue="85" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Disk Usage Threshold (%)
                  </label>
                  <Input type="number" defaultValue="90" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Response Time Threshold (ms)
                  </label>
                  <Input type="number" defaultValue="5000" />
                </div>
              </div>
            </div>

            <div className="flex justify-end">
              <Button variant="primary">
                Save Settings
              </Button>
            </div>
          </div>
        </Card>
      )}

      {/* Create Alert Rule Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create Alert Rule"
        size="lg"
      >
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Rule Name
            </label>
            <Input placeholder="Enter rule name" />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Description
            </label>
            <textarea
              placeholder="Enter rule description"
              className="w-full h-24 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Metric
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option>CPU Usage</option>
                <option>Memory Usage</option>
                <option>Disk Usage</option>
                <option>Response Time</option>
                <option>Revenue</option>
                <option>Error Rate</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Condition
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option>Greater than</option>
                <option>Less than</option>
                <option>Equal to</option>
                <option>Not equal to</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Threshold Value
              </label>
              <Input type="number" placeholder="Enter threshold value" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Severity
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option>Critical</option>
                <option>High</option>
                <option>Warning</option>
                <option>Medium</option>
                <option>Info</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Notification Recipients (comma-separated emails)
            </label>
            <Input placeholder="john@company.com, jane@company.com" />
          </div>

          <div className="flex justify-end space-x-3">
            <Button
              variant="outline"
              onClick={() => setShowCreateModal(false)}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleCreateRule}
            >
              Create Rule
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default Alerts;