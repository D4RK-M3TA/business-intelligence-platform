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
  UsersIcon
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
  
  const [selectedTimeRange, setSelectedTimeRange] = useState('90d');
  const [selectedDashboard, setSelectedDashboard] = useState(null);
  const [isTransitioning, setIsTransitioning] = useState(false);
  const [cachedData, setCachedData] = useState(new Map());
  const [requestTimeout, setRequestTimeout] = useState(null);
  const [pendingRequests, setPendingRequests] = useState(new Set());

  const timeRangeOptions = [
    { value: '1d', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 3 Months' },
    { value: '1y', label: 'Last Year' },
  ];

  useEffect(() => {
    // Fetch initial data only - no aggressive preloading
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

  // Cleanup timeout on unmount
  useEffect(() => {
    return () => {
      if (requestTimeout) {
        clearTimeout(requestTimeout);
      }
    };
  }, [requestTimeout]);


  const handleTimeRangeChange = async (range) => {
    // Clear any pending timeout to prevent multiple rapid requests
    if (requestTimeout) {
      clearTimeout(requestTimeout);
    }
    
    // Optimistic update - change UI immediately
    setSelectedTimeRange(range);
    setIsTransitioning(true);
    
    console.log(`🔄 Time range changed to: ${range}`);
    
    // Check cache first
    const cacheKey = `dashboard_${range}`;
    if (cachedData.has(cacheKey)) {
      console.log('⚡ Using cached data for', range);
      const cached = cachedData.get(cacheKey);
      // Update Redux state with cached data
      dispatch({ type: 'dashboard/fetchKPIs/fulfilled', payload: cached.kpis });
      dispatch({ type: 'dashboard/fetchWidgets/fulfilled', payload: cached.widgets });
      setIsTransitioning(false);
      console.log('✅ Cached data loaded instantly');
      return;
    }
    
    // Throttle API requests to prevent database locks
    const timeout = setTimeout(async () => {
      // Check if request is already pending to prevent duplicates
      const requestKey = `kpis_${range}`;
      if (pendingRequests.has(requestKey)) {
        console.log(`⏳ Request for ${range} already pending, skipping`);
        setIsTransitioning(false);
        return;
      }

      // Mark request as pending
      setPendingRequests(prev => new Set(prev).add(requestKey));

      try {
        // Sequential fetch to reduce database load (instead of parallel)
        const startTime = performance.now();
        console.log(`🚀 Fetching fresh data for timeRange: ${range}`);
        
        // Fetch KPIs first, then widgets
        const kpisResult = await dispatch(fetchKPIs({ timeRange: range }));
        const widgetsResult = await dispatch(fetchWidgets({ timeRange: range }));
        
        const endTime = performance.now();
        console.log(`⚡ Data fetch completed in ${(endTime - startTime).toFixed(2)}ms`);
        
        // Cache the results
        const newCacheData = {
          kpis: kpisResult.payload,
          widgets: widgetsResult.payload,
          timestamp: Date.now()
        };
        
        setCachedData(prev => {
          const newMap = new Map(prev);
          newMap.set(cacheKey, newCacheData);
          // Keep only last 3 time ranges in cache to reduce memory usage
          if (newMap.size > 3) {
            const firstKey = newMap.keys().next().value;
            newMap.delete(firstKey);
          }
          return newMap;
        });
        
        console.log(`💾 Cached data for ${range}`);
        
      } catch (error) {
        console.error('❌ Error fetching dashboard data:', error);
      } finally {
        // Remove request from pending set
        setPendingRequests(prev => {
          const newSet = new Set(prev);
          newSet.delete(requestKey);
          return newSet;
        });
        setIsTransitioning(false);
        console.log(`✅ Transition completed for ${range}`);
      }
    }, 300); // 300ms delay to throttle requests
    
    setRequestTimeout(timeout);
  };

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
            Welcome back, {user?.first_name || user?.firstName || 'Tebello'}!
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Here's what's happening with your business today.
          </p>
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
        onTimeRangeChange={handleTimeRangeChange}
        widgets={widgets}
        loading={widgetLoading || isTransitioning}
        isTransitioning={isTransitioning}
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