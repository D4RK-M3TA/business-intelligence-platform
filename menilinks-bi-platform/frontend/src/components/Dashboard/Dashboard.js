import React, { useEffect, useState, useRef } from 'react';
import { useSelector } from 'react-redux';
import { Card, StatCard, Button } from '../common';
import {
  ChartBarIcon,
  CurrencyDollarIcon,
  TruckIcon,
  ClockIcon,
  Cog6ToothIcon,
} from '@heroicons/react/24/outline';
import KPICard from './KPICard';
import ChartWidget from './ChartWidget';
import { classNames } from '../../utils/helpers';

const Dashboard = () => {

  const { user } = useSelector((state) => state.auth);
  const {
    dashboards,
    kpis,
    widgets,
    loading,
    error,
    kpiLoading,
    kpiError,
  } = useSelector((state) => state.dashboard);

  // Debug auth state
  console.log('Auth state:', { user, token: localStorage.getItem('token') });

  const [selectedDashboard, setSelectedDashboard] = useState(null);
  const [timeRange, setTimeRange] = useState('90d');
  const hasSetDashboard = useRef(false);

  // Use direct fetch instead of Redux for now
  useEffect(() => {
    const fetchData = async () => {
      try {
        console.log('Dashboard: Fetching data directly...');
        const response = await fetch(`http://localhost:8000/api/v1/dashboard/kpis/?timeRange=${timeRange}`);
        if (response.ok) {
          const data = await response.json();
          console.log('Dashboard: Data received:', data);
          // Set the data directly in component state for now
          setKpisData(data);
        } else {
          console.error('Dashboard: HTTP error:', response.status);
        }
      } catch (error) {
        console.error('Dashboard: Error fetching data:', error);
      }
    };

    fetchData();
  }, [timeRange]);

  // Temporary state for direct data
  const [kpisData, setKpisData] = useState(null);

  useEffect(() => {
    if (dashboards && dashboards.length > 0 && !selectedDashboard && !hasSetDashboard.current) {
      // Set default dashboard based on user role
      const defaultDashboard = dashboards.find(d => 
        d.isDefault || d.name.toLowerCase().includes(user?.roles?.[0]?.toLowerCase())
      ) || dashboards[0];
      setSelectedDashboard(defaultDashboard);
      hasSetDashboard.current = true;
    } else if (!dashboards || dashboards.length === 0) {
      // Set a default dashboard when none are available
      setSelectedDashboard({
        id: 1,
        name: 'Main Dashboard',
        description: 'Default dashboard view',
        isDefault: true,
        widgets: []
      });
      hasSetDashboard.current = true;
    }
  }, [dashboards, user]); // eslint-disable-line react-hooks/exhaustive-deps

  const timeRangeOptions = [
    { value: '1d', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 3 Months' },
    { value: '1y', label: 'Last Year' },
  ];

  const quickStats = [
    {
      title: 'Total Revenue',
      value: kpisData?.totalRevenue?.value,
      change: kpisData?.totalRevenue?.change,
      changeType: kpisData?.totalRevenue?.changeType,
      icon: CurrencyDollarIcon,
    },
    {
      title: 'Chrome Processed',
      value: kpisData?.chromeProcessed?.value,
      change: kpisData?.chromeProcessed?.change,
      changeType: kpisData?.chromeProcessed?.changeType,
      icon: TruckIcon,
    },
    {
      title: 'Active Projects',
      value: kpisData?.activeProjects?.value,
      change: kpisData?.activeProjects?.change,
      changeType: kpisData?.activeProjects?.changeType,
      icon: ChartBarIcon,
    },
    {
      title: 'Avg Processing Time',
      value: kpisData?.avgProcessingTime?.value,
      change: kpisData?.avgProcessingTime?.change,
      changeType: kpisData?.avgProcessingTime?.changeType,
      icon: ClockIcon,
    },
  ];

  // Debug logging
  console.log('Dashboard state:', { loading, kpiLoading, error, kpiError, dashboards, kpis });
  console.log('Raw KPIs data:', kpis);
  console.log('Raw dashboards data:', dashboards);
  console.log('Chart data:', {
    revenueTrend: kpis?.revenueTrend,
    productionData: kpis?.productionData,
    costBreakdown: kpis?.costBreakdown,
    projectStatus: kpis?.projectStatus
  });
  console.log('Selected dashboard:', selectedDashboard);
  console.log('Has set dashboard:', hasSetDashboard.current);
  
  // Show loading state if data is still loading
  if (!kpisData) {
    console.log('Showing loading state - no data yet');
    return (
      <div className="p-6">
        <div className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
            <p className="text-gray-600">Loading dashboard data...</p>
          </div>
        </div>
      </div>
    );
  }

  console.log('Selected dashboard:', selectedDashboard);

  // Always render the dashboard, even with empty data
  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            {selectedDashboard?.name || 'Main Dashboard'}
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Welcome back, {user?.firstName || 'Admin'}! Here's what's happening with your operations.
          </p>
        </div>
        <div className="mt-4 sm:mt-0 flex items-center space-x-3">
          {/* Time Range Selector */}
          <select
            value={timeRange}
            onChange={(e) => setTimeRange(e.target.value)}
            className="rounded-md border-gray-300 text-sm focus:border-primary-500 focus:ring-primary-500"
          >
            {timeRangeOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>

          {/* Dashboard Selector */}
          {dashboards && dashboards.length > 1 && (
            <select
              value={selectedDashboard?.id || ''}
              onChange={(e) => {
                const dashboard = dashboards.find(d => d.id === parseInt(e.target.value));
                setSelectedDashboard(dashboard);
              }}
              className="rounded-md border-gray-300 text-sm focus:border-primary-500 focus:ring-primary-500"
            >
              {dashboards.map((dashboard) => (
                <option key={dashboard.id} value={dashboard.id}>
                  {dashboard.name}
                </option>
              ))}
            </select>
          )}

          <Button
            variant="outline"
            size="sm"
            icon={Cog6ToothIcon}
            onClick={() => {/* Navigate to dashboard settings */}}
          >
            Customize
          </Button>
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {quickStats.map((stat, index) => (
          <StatCard
            key={index}
            title={stat.title}
            value={stat.value}
            change={stat.change}
            changeType={stat.changeType}
            icon={stat.icon}
          />
        ))}
      </div>

      {/* KPI Cards */}
      {kpisData?.cards && kpisData.cards.length > 0 && (
        <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
          {kpisData.cards.map((kpi) => (
            <KPICard key={kpi.id} kpi={kpi} />
          ))}
        </div>
      )}

      {/* Charts and Widgets */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Revenue Trend Chart */}
        <Card title="Revenue Trend" className="lg:col-span-2">
          <ChartWidget
            type="line"
            data={kpisData?.revenueTrend || []}
            height={300}
            loading={false}
            config={{
              xAxis: "date",
              yAxis: "value",
              color: "#3B82F6"
            }}
          />
        </Card>

        {/* Production Overview */}
        <Card title="Production Overview">
          <ChartWidget
            type="bar"
            data={kpisData?.productionData || []}
            height={250}
            loading={false}
            config={{
              xAxis: "category",
              yAxis: "value",
              colors: ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4", "#F97316", "#84CC16", "#EC4899", "#14B8A6"]
            }}
          />
        </Card>

        {/* Cost Breakdown */}
        <Card title="Cost Breakdown">
          <ChartWidget
            type="pie"
            data={kpisData?.costBreakdown || []}
            height={250}
            loading={false}
            config={{
              colors: ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4", "#F97316", "#84CC16", "#EC4899", "#14B8A6", "#A855F7", "#22C55E"]
            }}
          />
        </Card>

        {/* Project Status */}
        <Card title="Project Status">
          <ChartWidget
            type="doughnut"
            data={kpisData?.projectStatus || []}
            height={250}
            loading={false}
            config={{
              colors: ["#10B981", "#3B82F6", "#F59E0B", "#EF4444", "#8B5CF6", "#06B6D4", "#F97316", "#84CC16", "#EC4899", "#14B8A6"]
            }}
          />
        </Card>

        {/* Recent Alerts */}
        <Card title="Recent Alerts" className="lg:col-span-2">
          <div className="p-4">
            {kpisData?.recentAlerts && kpisData.recentAlerts.length > 0 ? (
              <div className="space-y-3">
                {kpisData.recentAlerts.slice(0, 5).map((alert, index) => (
                  <div key={index} className="flex items-center space-x-3 p-3 bg-gray-50 rounded-lg">
                    <div className={classNames(
                      'flex-shrink-0 w-3 h-3 rounded-full',
                      alert.severity === 'high' && 'bg-red-500',
                      alert.severity === 'medium' && 'bg-yellow-500',
                      alert.severity === 'low' && 'bg-green-500'
                    )} />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-900">
                        {alert.title}
                      </p>
                      <p className="text-sm text-gray-500">
                        {alert.description}
                      </p>
                    </div>
                    <div className="text-xs text-gray-400">
                      {alert.time}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500 text-center py-4">No recent alerts</p>
            )}
          </div>
        </Card>
      </div>

      {/* Custom Widgets from Selected Dashboard */}
      {selectedDashboard?.widgets && selectedDashboard.widgets.length > 0 && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2 xl:grid-cols-3">
          {selectedDashboard.widgets.map((widgetId) => {
            const widget = widgets.find(w => w.id === widgetId);
            if (!widget) return null;
            
            return (
              <Card key={widgetId} title={widget.title}>
                <ChartWidget
                  type={widget.type}
                  data={widget.data || []}
                  height={200}
                  loading={false}
                  config={widget.config || {}}
                />
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default Dashboard;