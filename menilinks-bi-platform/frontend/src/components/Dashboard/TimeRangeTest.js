import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchKPIs, fetchWidgets } from '../../store/slices/dashboardSlice';

const TimeRangeTest = () => {
  const dispatch = useDispatch();
  const { kpis, kpiLoading, widgetLoading } = useSelector((state) => state.dashboard);
  const [selectedTimeRange, setSelectedTimeRange] = useState('90d');
  const [testResults, setTestResults] = useState([]);

  const timeRangeOptions = [
    { value: '1d', label: 'Last 24 Hours' },
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 3 Months' },
    { value: '1y', label: 'Last Year' },
  ];

  const testTimeRange = async (range) => {
    const startTime = performance.now();
    console.log(`🧪 Testing time range: ${range}`);
    
    try {
      // Sequential requests to reduce database load
      const kpisResult = await dispatch(fetchKPIs({ timeRange: range }));
      const widgetsResult = await dispatch(fetchWidgets({ timeRange: range }));
      
      const endTime = performance.now();
      const duration = endTime - startTime;
      
      const result = {
        timeRange: range,
        duration: `${duration.toFixed(2)}ms`,
        kpis: kpisResult.payload,
        widgets: widgetsResult.payload,
        timestamp: new Date().toLocaleTimeString()
      };
      
      setTestResults(prev => [result, ...prev.slice(0, 9)]); // Keep last 10 results
      console.log(`✅ Test completed for ${range}:`, result);
      
    } catch (error) {
      console.error(`❌ Test failed for ${range}:`, error);
    }
  };

  const handleTimeRangeChange = (range) => {
    setSelectedTimeRange(range);
    testTimeRange(range);
  };

  const runAllTests = async () => {
    console.log('🚀 Running all time range tests...');
    for (const option of timeRangeOptions) {
      await testTimeRange(option.value);
      // Small delay between tests
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    console.log('✅ All tests completed!');
  };

  const getRevenueData = (kpisData) => {
    if (!kpisData) return 'N/A';
    return {
      value: kpisData.totalRevenue?.value || 'N/A',
      change: kpisData.totalRevenue?.change || 'N/A',
      changeType: kpisData.totalRevenue?.changeType || 'neutral'
    };
  };

  const getChromeData = (kpisData) => {
    if (!kpisData) return 'N/A';
    return {
      value: kpisData.chromeProcessed?.value || 'N/A',
      change: kpisData.chromeProcessed?.change || 'N/A',
      changeType: kpisData.chromeProcessed?.changeType || 'neutral'
    };
  };

  const getProjectsData = (kpisData) => {
    if (!kpisData) return 'N/A';
    return {
      value: kpisData.activeProjects?.value || 'N/A',
      change: kpisData.activeProjects?.change || 'N/A',
      changeType: kpisData.activeProjects?.changeType || 'neutral'
    };
  };

  const getProcessingTimeData = (kpisData) => {
    if (!kpisData) return 'N/A';
    return {
      value: kpisData.avgProcessingTime?.value || 'N/A',
      change: kpisData.avgProcessingTime?.change || 'N/A',
      changeType: kpisData.avgProcessingTime?.changeType || 'neutral'
    };
  };

  useEffect(() => {
    // Initial test
    testTimeRange(selectedTimeRange);
  }, [selectedTimeRange]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="p-6 space-y-6">
      <div className="bg-white rounded-lg shadow p-6">
        <h1 className="text-2xl font-bold mb-4">Time Range Selector Test</h1>
        
        {/* Time Range Selector */}
        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select Time Range:
          </label>
          <select
            value={selectedTimeRange}
            onChange={(e) => handleTimeRangeChange(e.target.value)}
            disabled={kpiLoading || widgetLoading}
            className="px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white disabled:opacity-50"
          >
            {timeRangeOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
          <button
            onClick={runAllTests}
            className="ml-4 px-4 py-2 bg-blue-600 text-white rounded-md text-sm hover:bg-blue-700 disabled:opacity-50"
            disabled={kpiLoading || widgetLoading}
          >
            Run All Tests
          </button>
        </div>

        {/* Current Data Display */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-medium text-gray-900">Total Revenue</h3>
            <p className="text-xl font-bold text-green-600">{getRevenueData(kpis).value}</p>
            <p className="text-sm text-gray-500">{getRevenueData(kpis).change}</p>
          </div>
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-medium text-gray-900">Chrome Processed</h3>
            <p className="text-xl font-bold text-blue-600">{getChromeData(kpis).value}</p>
            <p className="text-sm text-gray-500">{getChromeData(kpis).change}</p>
          </div>
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-medium text-gray-900">Active Projects</h3>
            <p className="text-xl font-bold text-purple-600">{getProjectsData(kpis).value}</p>
            <p className="text-sm text-gray-500">{getProjectsData(kpis).change}</p>
          </div>
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="font-medium text-gray-900">Avg Processing Time</h3>
            <p className="text-xl font-bold text-orange-600">{getProcessingTimeData(kpis).value}</p>
            <p className="text-sm text-gray-500">{getProcessingTimeData(kpis).change}</p>
          </div>
        </div>

        {/* Loading State */}
        {(kpiLoading || widgetLoading) && (
          <div className="flex items-center justify-center py-4">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mr-3"></div>
            <span className="text-gray-600">Loading data...</span>
          </div>
        )}

        {/* Raw Data Debug */}
        <div className="bg-gray-100 p-4 rounded-lg">
          <h3 className="font-medium text-gray-900 mb-2">Raw KPIs Data:</h3>
          <pre className="text-xs text-gray-700 overflow-auto max-h-40">
            {JSON.stringify(kpis, null, 2)}
          </pre>
        </div>
      </div>

      {/* Test Results */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-bold mb-4">Test Results History</h2>
        {testResults.length === 0 ? (
          <p className="text-gray-500">No tests run yet. Select a time range above.</p>
        ) : (
          <div className="space-y-3">
            {testResults.map((result, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4">
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-medium text-gray-900">
                    Time Range: {timeRangeOptions.find(opt => opt.value === result.timeRange)?.label}
                  </h3>
                  <span className="text-sm text-gray-500">{result.timestamp}</span>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="font-medium">Duration:</span> {result.duration}
                  </div>
                  <div>
                    <span className="font-medium">Revenue:</span> {result.kpis?.totalRevenue?.value || 'N/A'}
                  </div>
                  <div>
                    <span className="font-medium">Chrome:</span> {result.kpis?.chromeProcessed?.value || 'N/A'}
                  </div>
                  <div>
                    <span className="font-medium">Projects:</span> {result.kpis?.activeProjects?.value || 'N/A'}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default TimeRangeTest;
