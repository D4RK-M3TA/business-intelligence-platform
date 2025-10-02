import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { 
  fetchDashboards, 
  fetchKPIs, 
  fetchWidgets,
  setCurrentDashboard 
} from '../store/slices/dashboardSlice';
import { Dashboard as DashboardComponent } from '../components/Dashboard';
import { Card, StatCard, Loading, Button } from '../components/common';
import { 
  ChartBarIcon, 
  CurrencyDollarIcon, 
  ArrowTrendingUpIcon, 
  UsersIcon,
  ExclamationTriangleIcon,
  PlusIcon,
  AdjustmentsHorizontalIcon
} from '@heroicons/react/24/outline';

const Dashboard = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const { 
    dashboards, 
    currentDashboard, 
    kpis, 
    widgets, 
    loading, 
    kpiLoading, 
    widgetLoading, 
    error 
  } = useSelector((state) => state.dashboard);
  
  const { user } = useSelector((state) => state.auth);
  
  const [selectedTimeRange, setSelectedTimeRange] = useState('7d');
  const [selectedDashboard, setSelectedDashboard] = useState(null);

  useEffect(() => {
    // Fetch initial data
    dispatch(fetchDashboards());
    dispatch(fetchKPIs());
    dispatch(fetchWidgets());
  }, [dispatch]);

  useEffect(() => {
    if (error) {
      toast.error(error);
    }
  }, [error]);

  useEffect(() => {
    // Set default dashboard if available
    if (dashboards.length > 0 && !selectedDashboard) {
      const defaultDashboard = dashboards.find(d => d.is_default) || dashboards[0];
      setSelectedDashboard(defaultDashboard);
      dispatch(setCurrentDashboard(defaultDashboard));
    }
  }, [dashboards, selectedDashboard, dispatch]);

  const handleDashboardChange = (dashboard) => {
    setSelectedDashboard(dashboard);
    dispatch(setCurrentDashboard(dashboard));
  };

  const handleTimeRangeChange = (range) => {
    setSelectedTimeRange(range);
    // Refetch data with new time range
    dispatch(fetchKPIs({ timeRange: range }));
    dispatch(fetchWidgets({ timeRange: range }));
  };

  const timeRangeOptions = [
    { value: '1d', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 3 Months' },
    { value: '1y', label: 'Last Year' },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loading size="lg" text="Loading dashboard..." />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Welcome back, {user?.first_name || 'User'}!
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Here's what's happening with your business today.
          </p>
        </div>
        
        <div className="mt-4 sm:mt-0 flex flex-col sm:flex-row gap-3">
          {/* Time Range Selector */}
          <select
            value={selectedTimeRange}
            onChange={(e) => handleTimeRangeChange(e.target.value)}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {timeRangeOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>

          {/* Dashboard Selector */}
          {dashboards.length > 0 && (
            <select
              value={selectedDashboard?.id || ''}
              onChange={(e) => {
                const dashboard = dashboards.find(d => d.id === parseInt(e.target.value));
                handleDashboardChange(dashboard);
              }}
              className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {dashboards.map((dashboard) => (
                <option key={dashboard.id} value={dashboard.id}>
                  {dashboard.name}
                </option>
              ))}
            </select>
          )}

          {/* Action Buttons */}
          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              icon={AdjustmentsHorizontalIcon}
            >
              Customize
            </Button>
            <Button
              variant="primary"
              size="sm"
              icon={PlusIcon}
            >
              Add Widget
            </Button>
          </div>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {(kpis.length > 0 ? kpis : []).map((kpi) => (
          <StatCard
            key={kpi.id}
            title={kpi.title}
            value={kpi.value}
            change={kpi.change}
            trend={kpi.trend}
            icon={kpi.icon}
            color={kpi.color}
            description={kpi.description}
            loading={kpiLoading}
          />
        ))}
      </div>

      {/* Main Dashboard Component */}
      <DashboardComponent
        dashboard={currentDashboard}
        timeRange={selectedTimeRange}
        widgets={widgets}
        loading={widgetLoading}
      />

      {/* Quick Actions */}
      <Card className="p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <Button
            variant="outline"
            className="h-20 flex-col"
            onClick={() => navigate('/reports')}
          >
            <ChartBarIcon className="h-6 w-6 mb-2" />
            Generate Report
          </Button>
          <Button
            variant="outline"
            className="h-20 flex-col"
            onClick={() => navigate('/data-ingestion')}
          >
            <ArrowTrendingUpIcon className="h-6 w-6 mb-2" />
            Import Data
          </Button>
          <Button
            variant="outline"
            className="h-20 flex-col"
            onClick={() => navigate('/ml-models')}
          >
            <CurrencyDollarIcon className="h-6 w-6 mb-2" />
            Run Prediction
          </Button>
          <Button
            variant="outline"
            className="h-20 flex-col"
            onClick={() => navigate('/chat')}
          >
            <UsersIcon className="h-6 w-6 mb-2" />
            Ask AI Assistant
          </Button>
        </div>
      </Card>

      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">System Status</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Data Pipeline</span>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Operational
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">ML Services</span>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Operational
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">Database</span>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                Maintenance
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600">API Gateway</span>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Operational
              </span>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;