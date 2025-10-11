import React, { useState, useEffect } from 'react';
import { Card, Button } from '../common';
import ChartWidget from '../Dashboard/ChartWidget';
import { 
  ChartBarIcon, 
  PlayIcon, 
  EyeIcon,
  ArrowTrendingUpIcon,
  CurrencyDollarIcon,
  CalendarIcon,
  CheckCircleIcon,
  DocumentTextIcon,
  TableCellsIcon
} from '@heroicons/react/24/outline';

const SalesForecast = () => {
  const [forecastData, setForecastData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [forecastPeriods, setForecastPeriods] = useState(12);
  const [selectedMetric, setSelectedMetric] = useState('revenue');
  const [forecastHistory, setForecastHistory] = useState([]);
  const [modelInfo, setModelInfo] = useState(null);

  useEffect(() => {
    fetchModelInfo();
    fetchForecastHistory();
  }, []);

  const fetchModelInfo = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/ml_models/');
      if (response.ok) {
        const data = await response.json();
        // Handle both array and object responses
        const models = Array.isArray(data) ? data : (data.models || []);
        const salesModel = models.find(model => model.model_type === 'sales_forecast');
        if (salesModel) {
          setModelInfo(salesModel);
        }
      } else {
        console.warn('Failed to fetch model info:', response.status);
      }
    } catch (error) {
      console.error('Error fetching model info:', error);
    }
  };

  const fetchForecastHistory = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/ml_models/predictions/');
      if (response.ok) {
        const data = await response.json();
        // Handle both array and object responses
        const predictions = Array.isArray(data) ? data : (data.predictions || []);
        const salesPredictions = predictions.filter(pred => 
          pred.model_type === 'sales_forecast'
        );
        setForecastHistory(salesPredictions);
      } else {
        console.warn('Failed to fetch forecast history:', response.status);
      }
    } catch (error) {
      console.error('Error fetching forecast history:', error);
    }
  };

  const generateForecast = async () => {
    console.log('Generating forecast with:', { periods: forecastPeriods, metric: selectedMetric });
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/ml_models/enhanced-sales-forecast/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          periods: forecastPeriods,
          metric: selectedMetric
        })
      });

      console.log('Response status:', response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log('Forecast data received:', data);
        
        // Ensure the data has the expected structure
        if (data && data.forecast && Array.isArray(data.forecast)) {
        setForecastData(data);
        fetchForecastHistory(); // Refresh history
        } else {
          console.error('Invalid forecast data structure:', data);
          // Set a fallback structure
          setForecastData({
            forecast: [],
            message: 'No forecast data available'
          });
        }
      } else {
        const errorText = await response.text();
        console.error('Failed to generate forecast:', response.status, errorText);
      }
    } catch (error) {
      console.error('Error generating forecast:', error);
    } finally {
      setLoading(false);
    }
  };

  // Test function to debug the issue
  const testForecast = async () => {
    console.log('=== TESTING FORECAST ===');
    console.log('Current state:', { forecastData, loading, forecastPeriods, selectedMetric });
    
    try {
      const testResponse = await fetch('http://localhost:8000/api/v1/ml_models/enhanced-sales-forecast/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          periods: 6,
          metric: 'revenue'
        })
      });
      
      console.log('Test response status:', testResponse.status);
      
      if (testResponse.ok) {
        const testData = await testResponse.json();
        console.log('Test data received:', testData);
        setForecastData(testData);
        console.log('Forecast data set successfully');
      } else {
        console.error('Test failed:', testResponse.status);
      }
    } catch (error) {
      console.error('Test error:', error);
    }
  };

  const exportForecastCSV = () => {
    if (!forecastData) return;

    const headers = ['Date', 'Revenue Forecast (ZAR)', 'Profit Forecast (ZAR)', 'Total Expenses (ZAR)', 'Labor Expense', 'Utilities Expense', 'Maintenance Expense', 'Chemicals Expense', 'Admin Expense'];
    const csvContent = [
      headers.join(','),
      ...forecastData.forecast.map(item => [
        item.date,
        item.revenue_forecast?.toFixed(2) || 0,
        item.profit_forecast?.toFixed(2) || 0,
        item.total_expense_forecast?.toFixed(2) || 0,
        item.expense_forecasts?.labor_expense?.toFixed(2) || 0,
        item.expense_forecasts?.utilities_expense?.toFixed(2) || 0,
        item.expense_forecasts?.maintenance_expense?.toFixed(2) || 0,
        item.expense_forecasts?.chemicals_expense?.toFixed(2) || 0,
        item.expense_forecasts?.admin_expense?.toFixed(2) || 0
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', `sales_forecast_${new Date().toISOString().split('T')[0]}.csv`);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const exportForecastPDF = async () => {
    if (!forecastData) return;

    try {
      // Show loading state
      setLoading(true);
      
      // Call backend endpoint to generate PDF with visualizations
      const response = await fetch(`/api/v1/ml_models/export-forecast-pdf/?periods=${forecastPeriods}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      // Get the PDF blob
      const blob = await response.blob();
      
      // Create download link
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `sales_forecast_report_${new Date().toISOString().slice(0, 10)}.pdf`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
      
    } catch (error) {
      console.error('Error exporting PDF:', error);
      alert('Failed to export PDF. Please try again.');
    } finally {
      setLoading(false);
    }
  };


  // CSV export helper (can be used for future export button)
  // const createCSVContent = () => {
  //   const headers = ['Date', 'Revenue Forecast (ZAR)', 'Profit Forecast (ZAR)', 'Total Expenses (ZAR)', 'Labor Expense', 'Utilities Expense', 'Maintenance Expense', 'Chemicals Expense', 'Admin Expense'];
  //   return [
  //     headers.join(','),
  //     ...forecastData.forecast.map(item => [
  //       item.date,
  //       item.revenue_forecast?.toFixed(2) || 0,
  //       item.profit_forecast?.toFixed(2) || 0,
  //       item.total_expense_forecast?.toFixed(2) || 0,
  //       item.expense_forecasts?.labor_expense?.toFixed(2) || 0,
  //       item.expense_forecasts?.utilities_expense?.toFixed(2) || 0,
  //       item.expense_forecasts?.maintenance_expense?.toFixed(2) || 0,
  //       item.expense_forecasts?.chemicals_expense?.toFixed(2) || 0,
  //       item.expense_forecasts?.admin_expense?.toFixed(2) || 0
  //     ].join(','))
  //   ].join('\n');
  // };

  const getChartData = () => {
    if (!forecastData?.forecast || !Array.isArray(forecastData.forecast) || forecastData.forecast.length === 0) {
      return { labels: [], datasets: [] };
    }

    const labels = forecastData.forecast.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
    });

    const data = forecastData.forecast.map(item => 
      selectedMetric === 'revenue' ? item.revenue_forecast : item.profit_forecast
    );

    return {
      labels,
      datasets: [
        {
          label: selectedMetric === 'revenue' ? 'Revenue Forecast (ZAR)' : 'Profit Forecast (ZAR)',
          data: data,
          borderColor: selectedMetric === 'revenue' ? 'rgb(59, 130, 246)' : 'rgb(34, 197, 94)',
          backgroundColor: selectedMetric === 'revenue' ? 'rgba(59, 130, 246, 0.1)' : 'rgba(34, 197, 94, 0.1)',
          tension: 0.4,
          fill: true
        }
      ]
    };
  };

  const getChartOptions = () => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      title: {
        display: true,
        text: `${selectedMetric === 'revenue' ? 'Revenue' : 'Profit'} Forecast (${forecastPeriods} months)`
      },
      legend: {
        display: true,
        position: 'top'
      },
      tooltip: {
        mode: 'index',
        intersect: false,
        callbacks: {
          label: function(context) {
            const label = context.dataset.label || '';
            const value = context.parsed.y;
              return `${label}: R${value.toLocaleString()}`;
          }
        }
      }
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: selectedMetric === 'revenue' ? 'Revenue (ZAR)' : 'Profit (ZAR)'
        },
        ticks: {
          callback: function(value) {
            return 'R' + (value / 1000000).toFixed(1) + 'M';
          }
        }
      }
    },
    interaction: {
      mode: 'nearest',
      axis: 'x',
      intersect: false
    }
  });

  const getForecastSummary = () => {
    if (!forecastData?.forecast || !Array.isArray(forecastData.forecast) || forecastData.forecast.length === 0) {
      return null;
    }

    const forecasts = forecastData.forecast.filter(item => 
      (selectedMetric === 'revenue' ? item.revenue_forecast : item.profit_forecast) > 0
    );

    if (forecasts.length === 0) return null;

    const totalForecast = forecasts.reduce((sum, item) => 
      sum + (selectedMetric === 'revenue' ? item.revenue_forecast : item.profit_forecast), 0
    );

    const avgConfidence = forecasts.reduce((sum, item) => sum + item.confidence, 0) / forecasts.length;

    const firstForecast = forecasts[0];
    const lastForecast = forecasts[forecasts.length - 1];
    const growthRate = ((lastForecast[selectedMetric === 'revenue' ? 'revenue_forecast' : 'profit_forecast'] - 
                        firstForecast[selectedMetric === 'revenue' ? 'revenue_forecast' : 'profit_forecast']) / 
                        firstForecast[selectedMetric === 'revenue' ? 'revenue_forecast' : 'profit_forecast']) * 100;

    return {
      totalForecast,
      avgConfidence: avgConfidence * 100,
      growthRate,
      forecastPeriods: forecasts.length
    };
  };

  const summary = getForecastSummary();

  const getExpenseChartData = (type) => {
    if (!forecastData?.forecast || !Array.isArray(forecastData.forecast) || forecastData.forecast.length === 0) {
      return { labels: [], datasets: [] };
    }

    const labels = forecastData.forecast.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
    });

    if (type === 'total') {
      const data = forecastData.forecast.map(item => item.total_expense_forecast || 0);
      
      return {
        labels,
        datasets: [
          {
            label: 'Total Expenses (ZAR)',
            data: data,
            borderColor: 'rgb(239, 68, 68)',
            backgroundColor: 'rgba(239, 68, 68, 0.1)',
            tension: 0.4,
            fill: true
          }
        ]
      };
    }

    return { labels: [], datasets: [] };
  };

  const getIndividualExpenseChartData = () => {
    if (!forecastData?.forecast || !Array.isArray(forecastData.forecast) || forecastData.forecast.length === 0) {
      return { labels: [], datasets: [] };
    }

    const labels = forecastData.forecast.map(item => {
      const date = new Date(item.date);
      return date.toLocaleDateString('en-US', { month: 'short', year: 'numeric' });
    });

    // Get all expense categories from the first forecast item
    const firstForecast = forecastData.forecast[0];
    if (!firstForecast.expense_forecasts) {
      return { labels, datasets: [] };
    }

    const expenseCategories = Object.keys(firstForecast.expense_forecasts);
    const colors = [
      'rgb(239, 68, 68)',   // Red
      'rgb(34, 197, 94)',   // Green
      'rgb(59, 130, 246)',  // Blue
      'rgb(245, 158, 11)',  // Yellow
      'rgb(168, 85, 247)',  // Purple
      'rgb(236, 72, 153)'   // Pink
    ];

    const datasets = expenseCategories.map((category, index) => {
      const data = forecastData.forecast.map(item => 
        item.expense_forecasts?.[category] || 0
      );
      
      return {
        label: category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
        data: data,
        borderColor: colors[index % colors.length],
        backgroundColor: colors[index % colors.length].replace('rgb', 'rgba').replace(')', ', 0.1)'),
        tension: 0.4,
        fill: false
      };
    });

    return {
      labels,
      datasets
    };
  };

  const getExpenseChartOptions = (title) => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      title: {
        display: true,
        text: title
      },
      legend: {
        display: true,
        position: 'top'
      },
      tooltip: {
        mode: 'index',
        intersect: false,
        callbacks: {
          label: function(context) {
            const label = context.dataset.label || '';
            const value = context.parsed.y;
            return `${label}: R${value.toLocaleString()}`;
          }
        }
      }
    },
    scales: {
      y: {
        type: 'linear',
        display: true,
        position: 'left',
        title: {
          display: true,
          text: 'Amount (ZAR)'
        },
        ticks: {
          callback: function(value) {
            if (value >= 1000000) {
              return 'R' + (value / 1000000).toFixed(1) + 'M';
            } else if (value >= 1000) {
              return 'R' + (value / 1000).toFixed(0) + 'K';
            }
            return 'R' + value.toFixed(0);
          }
        }
      }
    }
  });

  const getExpenseBreakdownData = () => {
    if (!forecastData?.forecast || !Array.isArray(forecastData.forecast) || forecastData.forecast.length === 0) {
      return { labels: [], datasets: [] };
    }

    // Calculate average expenses across all forecast periods
    const firstForecast = forecastData.forecast[0];
    if (!firstForecast.expense_forecasts) {
      return { labels: [], datasets: [] };
    }

    const expenseCategories = Object.keys(firstForecast.expense_forecasts);
    const colors = [
      'rgb(239, 68, 68)',   // Red
      'rgb(34, 197, 94)',   // Green
      'rgb(59, 130, 246)',  // Blue
      'rgb(245, 158, 11)',  // Yellow
      'rgb(168, 85, 247)',  // Purple
      'rgb(236, 72, 153)'   // Pink
    ];

    // Calculate total for each expense category across all periods
    const expenseTotals = expenseCategories.map(category => {
      const total = forecastData.forecast.reduce((sum, item) => 
        sum + (item.expense_forecasts?.[category] || 0), 0
      );
      return total;
    });

    const labels = expenseCategories.map(category => 
      category.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())
    );

    return {
      labels,
      datasets: [
        {
          data: expenseTotals,
          backgroundColor: colors.slice(0, expenseCategories.length),
          borderColor: colors.slice(0, expenseCategories.length).map(color => 
            color.replace('rgb', 'rgba').replace(')', ', 0.8)')
          ),
          borderWidth: 2
        }
      ]
    };
  };

  const getExpenseBreakdownOptions = () => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      title: {
        display: true,
        text: 'Expense Breakdown (Total)'
      },
      legend: {
        display: true,
        position: 'bottom'
      },
      tooltip: {
        callbacks: {
          label: function(context) {
            const label = context.label || '';
            const value = context.parsed;
            const total = context.dataset.data.reduce((a, b) => a + b, 0);
            const percentage = ((value / total) * 100).toFixed(1);
            return `${label}: R${value.toLocaleString()} (${percentage}%)`;
          }
        }
      }
    }
  });

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Sales Forecasting</h1>
          <p className="mt-1 text-sm text-gray-500">
            Generate and analyze sales forecasts using machine learning models
          </p>
        </div>
        
        <div className="mt-4 sm:mt-0 flex flex-col sm:flex-row gap-3">
          <div className="flex flex-col sm:flex-row gap-2">
            <Button
              variant="outline"
              size="sm"
              icon={TableCellsIcon}
              onClick={exportForecastCSV}
              disabled={!forecastData}
            >
              Export CSV
            </Button>
            <Button
              variant="outline"
              size="sm"
              icon={DocumentTextIcon}
              onClick={exportForecastPDF}
              disabled={!forecastData}
            >
              Export PDF
            </Button>
          </div>
          <div className="flex flex-col sm:flex-row gap-2">
            <Button
              variant="primary"
              size="sm"
              icon={PlayIcon}
              onClick={generateForecast}
              loading={loading}
            >
              Generate Forecast
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={testForecast}
            >
              Test Forecast
            </Button>
          </div>
        </div>
      </div>

      {/* Model Information */}
      {modelInfo && (
        <Card className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Sales Forecasting Model</h3>
              <p className="text-sm text-gray-600">{modelInfo.description}</p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-center">
                <p className="text-sm text-gray-500">Accuracy</p>
                <p className="text-lg font-semibold text-green-600">
                  {forecastData?.model_accuracy ? 
                    (forecastData.model_accuracy * 100).toFixed(1) : 
                    (modelInfo?.performance_metrics?.revenue_r2 ? 
                      (modelInfo.performance_metrics.revenue_r2 * 100).toFixed(1) : 'N/A')}%
                </p>
              </div>
              <div className="text-center">
                <p className="text-sm text-gray-500">Last Updated</p>
                <p className="text-sm font-medium text-gray-900">
                  {forecastData?.last_updated ? 
                    new Date(forecastData.last_updated).toLocaleDateString() :
                    (modelInfo?.created_at ? 
                      new Date(modelInfo.created_at).toLocaleDateString() : 'N/A')}
                </p>
              </div>
            </div>
          </div>
        </Card>
      )}

      {/* Forecast Controls */}
      <Card className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Forecast Periods
            </label>
            <select
              value={forecastPeriods}
              onChange={(e) => setForecastPeriods(Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value={6}>6 months</option>
              <option value={12}>12 months</option>
              <option value={18}>18 months</option>
              <option value={24}>24 months</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Forecast Metric
            </label>
            <select
              value={selectedMetric}
              onChange={(e) => setSelectedMetric(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="revenue">Revenue</option>
              <option value="profit">Profit</option>
            </select>
          </div>

          <div className="flex items-end">
            <Button
              variant="primary"
              className="w-full"
              onClick={generateForecast}
              loading={loading}
            >
              <PlayIcon className="h-4 w-4 mr-2" />
              Generate Forecast
            </Button>
          </div>
        </div>
      </Card>

      {/* Forecast Results */}
      {forecastData && (
        <div className="space-y-6">
          {/* Forecast Summary Cards */}
          {summary && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <Card className="p-4">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <CurrencyDollarIcon className="h-8 w-8 text-blue-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Total Forecast</p>
                    <p className="text-2xl font-semibold text-gray-900">
                      R{(summary.totalForecast / 1000000).toFixed(1)}M
                    </p>
                  </div>
                </div>
              </Card>
              
              <Card className="p-4">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <CheckCircleIcon className="h-8 w-8 text-green-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Avg Confidence</p>
                    <p className="text-2xl font-semibold text-gray-900">
                      {summary.avgConfidence.toFixed(1)}%
                    </p>
                  </div>
                </div>
              </Card>
              
              <Card className="p-4">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <ArrowTrendingUpIcon className="h-8 w-8 text-purple-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Growth Rate</p>
                    <p className={`text-2xl font-semibold ${summary.growthRate >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {summary.growthRate >= 0 ? '+' : ''}{summary.growthRate.toFixed(1)}%
                    </p>
                  </div>
                </div>
              </Card>
              
              <Card className="p-4">
                <div className="flex items-center">
                  <div className="flex-shrink-0">
                    <CalendarIcon className="h-8 w-8 text-orange-600" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">Forecast Periods</p>
                    <p className="text-2xl font-semibold text-gray-900">
                      {summary.forecastPeriods}
                    </p>
                  </div>
                </div>
              </Card>
            </div>
          )}

          {/* Forecast Chart */}
          <Card className="p-6">
            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Forecast Visualization</h3>
              <p className="text-sm text-gray-500">
                {selectedMetric === 'revenue' ? 'Revenue' : 'Profit'} forecast
              </p>
            </div>
            
            <div className="h-96">
              <ChartWidget
                type="line"
                data={getChartData()}
                options={getChartOptions()}
              />
            </div>
          </Card>

          {/* Expense Forecast Charts */}
          <Card className="p-6">
            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Expense Forecasts</h3>
              <p className="text-sm text-gray-500">
                Breakdown of different expense categories over time
              </p>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Total Expenses Chart */}
              <div className="h-80">
                <ChartWidget
                  type="line"
                  data={getExpenseChartData('total')}
                  options={getExpenseChartOptions('Total Expenses')}
                />
              </div>
              
              {/* Individual Expenses Chart */}
              <div className="h-80">
                <ChartWidget
                  type="line"
                  data={getIndividualExpenseChartData()}
                  options={getExpenseChartOptions('Individual Expense Categories')}
                />
              </div>
              
              {/* Expense Breakdown Pie Chart */}
              <div className="h-80">
                <ChartWidget
                  type="doughnut"
                  data={getExpenseBreakdownData()}
                  options={getExpenseBreakdownOptions()}
                />
              </div>
            </div>
          </Card>

          {/* Forecast Details Table */}
          <Card className="p-6">
            <div className="mb-4">
              <h3 className="text-lg font-semibold text-gray-900">Forecast Details</h3>
              <p className="text-sm text-gray-500">Monthly forecast breakdown</p>
            </div>
            
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Date
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      {selectedMetric === 'revenue' ? 'Revenue Forecast' : 'Profit Forecast'}
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Confidence
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {forecastData.forecast && Array.isArray(forecastData.forecast) ? forecastData.forecast.map((item, index) => (
                    <tr key={index}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {new Date(item.date).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        R{(selectedMetric === 'revenue' ? item.revenue_forecast : item.profit_forecast).toLocaleString()}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                          item.confidence >= 0.8 ? 'bg-green-100 text-green-800' :
                          item.confidence >= 0.6 ? 'bg-yellow-100 text-yellow-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {(item.confidence * 100).toFixed(0)}%
                        </span>
                      </td>
                    </tr>
                  )) : (
                    <tr>
                      <td colSpan="3" className="px-6 py-4 text-center text-sm text-gray-500">
                        No forecast data available
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      )}

      {/* Forecast History */}
      {forecastHistory.length > 0 && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Forecast History</h3>
            <p className="text-sm text-gray-500">Previous forecast generations</p>
          </div>
          
          <div className="space-y-4">
            {forecastHistory.slice(0, 5).map((prediction, index) => (
              <div key={index} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center space-x-3">
                  <EyeIcon className="h-5 w-5 text-gray-400" />
                  <div>
                    <p className="text-sm font-medium text-gray-900">
                      Forecast generated on {new Date(prediction.created_at).toLocaleDateString()}
                    </p>
                    <p className="text-sm text-gray-500">
                      {prediction.input_data?.periods || 'Unknown'} periods
                    </p>
                  </div>
                </div>
                <div className="text-sm text-gray-500">
                  Confidence: {prediction.confidence_score ? (prediction.confidence_score * 100).toFixed(1) : 'N/A'}%
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Debug Info */}
      <Card className="p-4 bg-yellow-50">
        <div className="text-sm">
          <p><strong>Debug Info:</strong></p>
          <p>forecastData: {forecastData ? 'EXISTS' : 'NULL'}</p>
          <p>loading: {loading ? 'TRUE' : 'FALSE'}</p>
          <p>forecastPeriods: {forecastPeriods}</p>
          <p>selectedMetric: {selectedMetric}</p>
          {forecastData && (
            <p>forecastData.forecast: {forecastData.forecast ? `${forecastData.forecast.length} items` : 'NULL'}</p>
          )}
        </div>
      </Card>

      {/* No Forecast Data */}
      {!forecastData && (
        <Card className="p-12 text-center">
          <ChartBarIcon className="mx-auto h-12 w-12 text-gray-400" />
          <h3 className="mt-2 text-sm font-medium text-gray-900">No forecast data</h3>
          <p className="mt-1 text-sm text-gray-500">
            Generate a new forecast to see predictions and analysis.
          </p>
          <div className="mt-6">
            <Button
              variant="primary"
              onClick={generateForecast}
              loading={loading}
            >
              <PlayIcon className="h-4 w-4 mr-2" />
              Generate First Forecast
            </Button>
          </div>
        </Card>
      )}
    </div>
  );
};

export default SalesForecast;
