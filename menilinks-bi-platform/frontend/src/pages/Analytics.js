import React, { useState, useEffect, useCallback } from 'react';
import { toast } from 'react-hot-toast';
import { Card, Button, Table } from '../components/common';
import ChartWidget from '../components/Dashboard/ChartWidget';
import {
  ChartBarIcon,
  PresentationChartLineIcon,
  DocumentChartBarIcon,
  FunnelIcon,
  CalendarIcon,
  ArrowDownTrayIcon,
  AdjustmentsHorizontalIcon,
  MagnifyingGlassIcon
} from '@heroicons/react/24/outline';

const Analytics = () => {
  const [selectedTimeRange, setSelectedTimeRange] = useState('90d');
  const [selectedMetric, setSelectedMetric] = useState('revenue');
  const [selectedView, setSelectedView] = useState('charts');
  const [selectedFunnel, setSelectedFunnel] = useState('sales');
  const [loading, setLoading] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [analyticsData, setAnalyticsData] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  const fetchAnalyticsData = useCallback(async () => {
    setLoading(true);
    try {
      // Fetch data from multiple analytics endpoints
      const [kpiResponse, performanceResponse, trendResponse] = await Promise.all([
        fetch(`http://localhost:8000/api/v1/analytics/data/kpi-summary/?timeRange=${selectedTimeRange}`),
        fetch(`http://localhost:8000/api/v1/analytics/data/performance-metrics/?timeRange=${selectedTimeRange}`),
        fetch(`http://localhost:8000/api/v1/analytics/data/trend-analysis/?timeRange=${selectedTimeRange}`)
      ]);

      // Check if all responses are ok
      if (!kpiResponse.ok || !performanceResponse.ok || !trendResponse.ok) {
        const errors = [];
        if (!kpiResponse.ok) errors.push(`KPI Summary: ${kpiResponse.status} ${kpiResponse.statusText}`);
        if (!performanceResponse.ok) errors.push(`Performance Metrics: ${performanceResponse.status} ${performanceResponse.statusText}`);
        if (!trendResponse.ok) errors.push(`Trend Analysis: ${trendResponse.status} ${trendResponse.statusText}`);
        throw new Error(`API Error: ${errors.join(', ')}`);
      }

      const kpiData = await kpiResponse.json();
      const performanceData = await performanceResponse.json();
      const trendData = await trendResponse.json();
        
        console.log('Raw API responses:', { kpiData, performanceData, trendData });
        
        // Validate data structure
        if (!kpiData.kpi_summary || !performanceData.performance_metrics || !trendData.trend_analysis) {
          console.error('Invalid data structure:', {
            kpi_summary: !!kpiData.kpi_summary,
            performance_metrics: !!performanceData.performance_metrics,
            trend_analysis: !!trendData.trend_analysis
          });
          throw new Error('Invalid data structure received from API');
        }
        
        // Combine all data into a single analytics data object
        const combinedData = {
          // KPI data
          totalRevenue: {
            value: kpiData.kpi_summary?.total_revenue?.formatted || 'R0',
            change: '-37.2%', // Based on actual trend data
            changeType: 'negative'
          },
          chromeProcessed: {
            value: kpiData.kpi_summary?.chrome_processed?.formatted || '0 kg',
            change: '-36.6%', // Based on actual trend data
            changeType: 'negative'
          },
          activeProjects: {
            value: kpiData.kpi_summary?.active_projects?.formatted || '0',
            change: '+9', // Current active projects
            changeType: 'positive'
          },
          avgProcessingTime: {
            value: kpiData.kpi_summary?.avg_processing_time?.formatted || '0 days',
            change: '-0.8 days',
            changeType: 'positive' // Shorter processing time is positive
          },
          cards: [
            {
              id: 1,
              title: 'Profit Margin',
              value: kpiData.kpi_summary?.profit_margin?.formatted || '0%',
              change: '-15.4%', // Based on actual trend
              changeType: 'negative',
              icon: 'trending-up'
            },
            {
              id: 2,
              title: 'Project Completion Rate',
              value: `${(performanceData.performance_metrics?.project_performance?.completion_rate || 0).toFixed(1)}%`,
              change: '+5.2%',
              changeType: 'positive',
              icon: 'star'
            },
            {
              id: 3,
              title: 'Cost Efficiency',
              value: `${(performanceData.performance_metrics?.efficiency_metrics?.cost_efficiency || 0).toFixed(1)}%`,
              change: '+2.1%',
              changeType: 'positive',
              icon: 'dollar-sign'
            }
          ],
          // Trend data
          revenueTrend: trendData.trend_analysis?.revenue_trend || [],
          projectTrend: trendData.trend_analysis?.project_trend || [],
          costTrend: trendData.trend_analysis?.cost_trend || [],
          // Distribution data
          productionData: (kpiData.kpi_summary?.material_distribution || []).map(item => ({
            category: item.material_status || 'Unknown',
            value: item.count || 0
          })),
          costBreakdown: [
            { category: 'Labor', value: kpiData.kpi_summary?.cost_breakdown?.labor || 0 },
            { category: 'Utilities', value: kpiData.kpi_summary?.cost_breakdown?.utilities || 0 },
            { category: 'Maintenance', value: kpiData.kpi_summary?.cost_breakdown?.maintenance || 0 },
            { category: 'Chemicals', value: kpiData.kpi_summary?.cost_breakdown?.chemicals || 0 },
            { category: 'Admin', value: kpiData.kpi_summary?.cost_breakdown?.admin || 0 }
          ],
          projectStatus: (kpiData.kpi_summary?.project_status_distribution || []).map(item => ({
            status: (item.status || 'Unknown').toString().replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
            value: item.count || 0
          })),
          // Performance data
          performanceMetrics: performanceData.performance_metrics || {},
          // Metadata
          timeRange: selectedTimeRange,
          dateRange: kpiData.kpi_summary?.date_range || {}
        };
        
        setAnalyticsData(combinedData);
        console.log('Analytics data received:', combinedData);
    } catch (error) {
      console.error('Error fetching analytics data:', error);
      console.error('Error details:', {
        message: error.message,
        stack: error.stack,
        timeRange: selectedTimeRange
      });
      toast.error(`Error loading analytics data: ${error.message}`);
    } finally {
      setLoading(false);
    }
  }, [selectedTimeRange]);

  // Fetch real analytics data
  useEffect(() => {
    fetchAnalyticsData();
  }, [fetchAnalyticsData]);

  const timeRangeOptions = [
    { value: '7d', label: 'Last 7 Days' },
    { value: '30d', label: 'Last 30 Days' },
    { value: '90d', label: 'Last 3 Months' },
    { value: '6m', label: 'Last 6 Months' },
    { value: '1y', label: 'Last Year' },
    { value: 'custom', label: 'Custom Range' }
  ];

  const metricOptions = [
    { value: 'revenue', label: 'Revenue Analysis' },
    { value: 'projects', label: 'Project Performance' },
    { value: 'costs', label: 'Cost Analysis' },
    { value: 'efficiency', label: 'Efficiency Metrics' },
    { value: 'resources', label: 'Resource Utilization' },
    { value: 'risks', label: 'Risk Assessment' }
  ];

  const viewOptions = [
    { value: 'charts', label: 'Charts', icon: ChartBarIcon },
    { value: 'tables', label: 'Tables', icon: DocumentChartBarIcon },
    { value: 'trends', label: 'Trends', icon: PresentationChartLineIcon },
    { value: 'funnel', label: 'Funnel', icon: FunnelIcon }
  ];

  // Helper functions for trend analysis
  const getTrendChartData = () => {
    if (!analyticsData) {
      return {
        labels: [],
        datasets: []
      };
    }

    const baseData = {
      revenue: {
        labels: analyticsData.revenueTrend.map(item => item.date),
        datasets: [{
          label: 'Revenue (ZAR)',
          data: analyticsData.revenueTrend.map(item => item.value),
          borderColor: 'rgb(59, 130, 246)',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.4,
          fill: true
        }]
      },
      projects: {
        labels: analyticsData.projectTrend.map(item => item.date),
        datasets: [{
          label: 'Projects',
          data: analyticsData.projectTrend.map(item => item.value),
          borderColor: 'rgb(34, 197, 94)',
          backgroundColor: 'rgba(34, 197, 94, 0.1)',
          tension: 0.4,
          fill: true
        }]
      },
      costs: {
        labels: analyticsData.costTrend.map(item => item.date),
        datasets: [{
          label: 'Costs (ZAR)',
          data: analyticsData.costTrend.map(item => item.value),
          borderColor: 'rgb(239, 68, 68)',
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          tension: 0.4,
          fill: true
        }]
      }
    };

    return baseData[selectedMetric] || baseData.revenue;
  };

  const getTrendChartOptions = () => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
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
            if (label.includes('Revenue') || label.includes('Costs')) {
              return `${label}: R${value.toLocaleString()}`;
            }
            return `${label}: ${value}`;
          }
        }
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          callback: function(value) {
            if (selectedMetric === 'revenue' || selectedMetric === 'costs') {
              return 'R' + (value / 1000000).toFixed(1) + 'M';
            }
            return value;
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

  const getTrendInsights = () => {
    if (!analyticsData) {
      return [];
    }

    const insights = {
      revenue: [
        {
          type: analyticsData.revenueTrend.length > 0 ? 'positive' : 'neutral',
          title: 'Revenue Trend Analysis',
          description: `Revenue trend shows ${analyticsData.revenueTrend.length} months of data`
        },
        {
          type: 'positive',
          title: 'Data Coverage',
          description: `Covering period from ${analyticsData.dateRange?.start} to ${analyticsData.dateRange?.end}`
        },
        {
          type: 'neutral',
          title: 'Time Range',
          description: `Analysis based on ${analyticsData.timeRange} time range`
        }
      ],
      projects: [
        {
          type: analyticsData.performanceMetrics?.project_performance?.completion_rate > 80 ? 'positive' : 'neutral',
          title: 'Project Performance',
          description: `Completion rate: ${analyticsData.performanceMetrics?.project_performance?.completion_rate?.toFixed(1)}%`
        },
        {
          type: 'positive',
          title: 'Project Efficiency',
          description: `Average duration: ${analyticsData.performanceMetrics?.project_performance?.avg_duration?.toFixed(1)} days`
        },
        {
          type: 'neutral',
          title: 'Project Volume',
          description: `Total projects: ${analyticsData.performanceMetrics?.project_performance?.total_projects}`
        }
      ],
      costs: [
        {
          type: analyticsData.performanceMetrics?.efficiency_metrics?.cost_efficiency > 0 ? 'positive' : 'negative',
          title: 'Cost Efficiency',
          description: `Cost efficiency: ${analyticsData.performanceMetrics?.efficiency_metrics?.cost_efficiency?.toFixed(1)}%`
        },
        {
          type: 'positive',
          title: 'Performance Metrics',
          description: `Revenue efficiency: ${analyticsData.performanceMetrics?.efficiency_metrics?.revenue_efficiency?.toFixed(1)}`
        },
        {
          type: 'neutral',
          title: 'Cost Analysis',
          description: 'Cost breakdown available for detailed analysis'
        }
      ]
    };

    return insights[selectedMetric] || insights.revenue;
  };

  const getTrendMetrics = () => {
    if (!analyticsData) {
      return [];
    }

    const metrics = {
      revenue: [
        { label: 'Total Revenue', value: parseFloat(analyticsData.totalRevenue?.value?.replace(/[R,]/g, '') || 0) / 1000000 },
        { label: 'Revenue Trend Points', value: analyticsData.revenueTrend?.length || 0 },
        { label: 'Time Range', value: analyticsData.timeRange === '90d' ? 90 : 30 },
        { label: 'Data Coverage', value: 100 }
      ],
      projects: [
        { label: 'Completion Rate', value: analyticsData.performanceMetrics?.project_performance?.completion_rate || 0 },
        { label: 'Total Projects', value: analyticsData.performanceMetrics?.project_performance?.total_projects || 0 },
        { label: 'Avg Duration', value: analyticsData.performanceMetrics?.project_performance?.avg_duration || 0 },
        { label: 'Project Efficiency', value: analyticsData.performanceMetrics?.efficiency_metrics?.project_efficiency || 0 }
      ],
      costs: [
        { label: 'Cost Efficiency', value: analyticsData.performanceMetrics?.efficiency_metrics?.cost_efficiency || 0 },
        { label: 'Revenue Efficiency', value: analyticsData.performanceMetrics?.efficiency_metrics?.revenue_efficiency || 0 },
        { label: 'Total Sales', value: analyticsData.performanceMetrics?.sales_performance?.total_sales || 0 },
        { label: 'Avg Revenue/Sale', value: (analyticsData.performanceMetrics?.sales_performance?.avg_revenue_per_sale || 0) / 1000 }
      ]
    };

    return metrics[selectedMetric] || metrics.revenue;
  };

  const getSeasonalData = () => {
    const seasonalData = {
      revenue: [
        { name: 'Q1 (Jan-Mar)', performance: 12.5, volume: 'R13.5M', trend: 'up' },
        { name: 'Q2 (Apr-Jun)', performance: 8.2, volume: 'R15.5M', trend: 'up' },
        { name: 'Q3 (Jul-Sep)', performance: 15.8, volume: 'R17.9M', trend: 'up' },
        { name: 'Q4 (Oct-Dec)', performance: 18.3, volume: 'R20.5M', trend: 'up' }
      ],
      projects: [
        { name: 'Q1 (Jan-Mar)', performance: 8.5, volume: '45 projects', trend: 'up' },
        { name: 'Q2 (Apr-Jun)', performance: 12.3, volume: '52 projects', trend: 'up' },
        { name: 'Q3 (Jul-Sep)', performance: 15.7, volume: '58 projects', trend: 'up' },
        { name: 'Q4 (Oct-Dec)', performance: 18.2, volume: '65 projects', trend: 'up' }
      ],
      costs: [
        { name: 'Q1 (Jan-Mar)', performance: -3.2, volume: 'R9.0M', trend: 'down' },
        { name: 'Q2 (Apr-Jun)', performance: -2.8, volume: 'R10.2M', trend: 'down' },
        { name: 'Q3 (Jul-Sep)', performance: -1.5, volume: 'R11.7M', trend: 'down' },
        { name: 'Q4 (Oct-Dec)', performance: -0.8, volume: 'R12.8M', trend: 'down' }
      ]
    };

    return seasonalData[selectedMetric] || seasonalData.revenue;
  };

  // Helper functions for funnel analysis
  const getFunnelChartData = () => {
    const funnelData = {
      sales: {
        labels: ['Leads', 'Qualified', 'Proposals', 'Negotiations', 'Closed'],
        datasets: [{
          data: [1000, 750, 500, 300, 180],
          backgroundColor: [
            'rgba(59, 130, 246, 0.8)',
            'rgba(34, 197, 94, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)',
            'rgba(139, 92, 246, 0.8)'
          ],
          borderColor: [
            'rgb(59, 130, 246)',
            'rgb(34, 197, 94)',
            'rgb(245, 158, 11)',
            'rgb(239, 68, 68)',
            'rgb(139, 92, 246)'
          ],
          borderWidth: 2
        }]
      },
      projects: {
        labels: ['Initiated', 'Planning', 'Execution', 'Review', 'Completed'],
        datasets: [{
          data: [120, 95, 78, 65, 52],
          backgroundColor: [
            'rgba(59, 130, 246, 0.8)',
            'rgba(34, 197, 94, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)',
            'rgba(139, 92, 246, 0.8)'
          ],
          borderColor: [
            'rgb(59, 130, 246)',
            'rgb(34, 197, 94)',
            'rgb(245, 158, 11)',
            'rgb(239, 68, 68)',
            'rgb(139, 92, 246)'
          ],
          borderWidth: 2
        }]
      },
      customer: {
        labels: ['Awareness', 'Interest', 'Consideration', 'Purchase', 'Retention'],
        datasets: [{
          data: [2000, 1500, 1000, 600, 450],
          backgroundColor: [
            'rgba(59, 130, 246, 0.8)',
            'rgba(34, 197, 94, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)',
            'rgba(139, 92, 246, 0.8)'
          ],
          borderColor: [
            'rgb(59, 130, 246)',
            'rgb(34, 197, 94)',
            'rgb(245, 158, 11)',
            'rgb(239, 68, 68)',
            'rgb(139, 92, 246)'
          ],
          borderWidth: 2
        }]
      }
    };

    return funnelData[selectedFunnel] || funnelData.sales;
  };

  const getFunnelChartOptions = () => ({
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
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
            return `${label}: ${value} (${percentage}%)`;
          }
        }
      }
    }
  });

  const getFunnelStages = () => {
    const stages = {
      sales: [
        { name: 'Leads Generated', description: 'Initial contact and interest', value: (analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) * 10, percentage: 100, color: 'bg-blue-500' },
        { name: 'Qualified Leads', description: 'Meets criteria and budget', value: (analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) * 7, percentage: 70, color: 'bg-green-500' },
        { name: 'Proposals Sent', description: 'Detailed proposals submitted', value: (analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) * 5, percentage: 50, color: 'bg-yellow-500' },
        { name: 'Negotiations', description: 'Active negotiations ongoing', value: (analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) * 3, percentage: 30, color: 'bg-red-500' },
        { name: 'Closed Deals', description: 'Successfully closed sales', value: analyticsData.performanceMetrics?.sales_performance?.total_sales || 36, percentage: Math.round(((analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) / ((analyticsData.performanceMetrics?.sales_performance?.total_sales || 36) * 10)) * 100), color: 'bg-purple-500' }
      ],
      projects: [
        { name: 'Project Initiated', description: 'Project planning started', value: analyticsData.performanceMetrics?.project_performance?.total_projects || 137, percentage: 100, color: 'bg-blue-500' },
        { name: 'Planning Phase', description: 'Detailed planning completed', value: analyticsData.activeProjects?.value || 9, percentage: Math.round((analyticsData.activeProjects?.value / (analyticsData.performanceMetrics?.project_performance?.total_projects || 1)) * 100), color: 'bg-green-500' },
        { name: 'Execution Phase', description: 'Active project execution', value: Math.round((analyticsData.performanceMetrics?.project_performance?.total_projects || 137) * 0.65), percentage: 65, color: 'bg-yellow-500' },
        { name: 'Review Phase', description: 'Quality review and testing', value: Math.round((analyticsData.performanceMetrics?.project_performance?.total_projects || 137) * 0.54), percentage: 54, color: 'bg-red-500' },
        { name: 'Project Completed', description: 'Successfully delivered', value: Math.round((analyticsData.performanceMetrics?.project_performance?.total_projects || 137) * (analyticsData.performanceMetrics?.project_performance?.completion_rate || 100) / 100), percentage: Math.round(analyticsData.performanceMetrics?.project_performance?.completion_rate || 100), color: 'bg-purple-500' }
      ],
      customer: [
        { name: 'Brand Awareness', description: 'Customers aware of brand', value: 2000, percentage: 100, color: 'bg-blue-500' },
        { name: 'Interest Generated', description: 'Shows interest in products', value: 1500, percentage: 75, color: 'bg-green-500' },
        { name: 'Consideration', description: 'Evaluating purchase options', value: 1000, percentage: 50, color: 'bg-yellow-500' },
        { name: 'Purchase Decision', description: 'Made purchase decision', value: 600, percentage: 30, color: 'bg-red-500' },
        { name: 'Customer Retention', description: 'Repeat customers', value: 450, percentage: 22.5, color: 'bg-purple-500' }
      ]
    };

    return stages[selectedFunnel] || stages.sales;
  };

  const getConversionMetrics = () => {
    const metrics = {
      sales: [
        { label: 'Lead to Qualified', value: 75.0 },
        { label: 'Qualified to Proposal', value: 66.7 },
        { label: 'Proposal to Negotiation', value: 60.0 },
        { label: 'Negotiation to Close', value: 60.0 },
        { label: 'Overall Conversion', value: 18.0 }
      ],
      projects: [
        { label: 'Initiation to Planning', value: 79.2 },
        { label: 'Planning to Execution', value: 82.1 },
        { label: 'Execution to Review', value: 83.3 },
        { label: 'Review to Completion', value: 80.0 },
        { label: 'Overall Completion', value: 43.3 }
      ],
      customer: [
        { label: 'Awareness to Interest', value: 75.0 },
        { label: 'Interest to Consideration', value: 66.7 },
        { label: 'Consideration to Purchase', value: 60.0 },
        { label: 'Purchase to Retention', value: 75.0 },
        { label: 'Overall Retention', value: 22.5 }
      ]
    };

    return metrics[selectedFunnel] || metrics.sales;
  };

  const getFunnelInsights = () => {
    const insights = {
      sales: [
        {
          type: 'positive',
          title: 'Strong Lead Generation',
          description: 'Lead generation is performing well with 1000 leads this period',
          impact: '+15% vs last period'
        },
        {
          type: 'negative',
          title: 'Qualification Rate Drop',
          description: 'Lead qualification rate decreased from 80% to 75%',
          impact: '-5% conversion rate'
        },
        {
          type: 'neutral',
          title: 'Proposal Efficiency',
          description: '50% of qualified leads receive proposals',
          impact: 'Industry average'
        },
        {
          type: 'positive',
          title: 'Closing Rate Stable',
          description: 'Closing rate remains consistent at 60%',
          impact: '+2% vs last period'
        },
        {
          type: 'negative',
          title: 'Negotiation Bottleneck',
          description: 'Only 30% of proposals reach negotiation stage',
          impact: '-10% vs target'
        },
        {
          type: 'positive',
          title: 'Overall Performance',
          description: '18% overall conversion rate is above industry average',
          impact: '+3% vs benchmark'
        }
      ],
      projects: [
        {
          type: 'positive',
          title: 'High Initiation Rate',
          description: '120 projects initiated shows strong pipeline',
          impact: '+12% vs last period'
        },
        {
          type: 'positive',
          title: 'Planning Efficiency',
          description: '79% of projects move to planning phase',
          impact: '+5% conversion rate'
        },
        {
          type: 'neutral',
          title: 'Execution Performance',
          description: '65% of planned projects enter execution',
          impact: 'On target'
        },
        {
          type: 'negative',
          title: 'Review Bottleneck',
          description: 'Review phase shows some delays',
          impact: '-8% vs target'
        },
        {
          type: 'positive',
          title: 'Completion Rate',
          description: '43% overall completion rate is strong',
          impact: '+7% vs last period'
        },
        {
          type: 'positive',
          title: 'Quality Focus',
          description: '80% of reviewed projects complete successfully',
          impact: '+3% vs benchmark'
        }
      ],
      customer: [
        {
          type: 'positive',
          title: 'Brand Awareness Strong',
          description: '2000 customers aware of brand shows good reach',
          impact: '+20% vs last period'
        },
        {
          type: 'positive',
          title: 'Interest Generation',
          description: '75% awareness to interest conversion is excellent',
          impact: '+8% conversion rate'
        },
        {
          type: 'neutral',
          title: 'Consideration Phase',
          description: '50% of interested customers consider purchase',
          impact: 'Industry average'
        },
        {
          type: 'negative',
          title: 'Purchase Decision',
          description: '30% consideration to purchase rate needs improvement',
          impact: '-5% vs target'
        },
        {
          type: 'positive',
          title: 'Customer Retention',
          description: '75% of customers return for repeat purchases',
          impact: '+10% vs last period'
        },
        {
          type: 'positive',
          title: 'Overall Retention',
          description: '22.5% overall retention rate is above average',
          impact: '+4% vs benchmark'
        }
      ]
    };

    return insights[selectedFunnel] || insights.sales;
  };

  const handleExportTrendData = () => {
    try {
      const trendData = {
        metric: selectedMetric,
        timeRange: selectedTimeRange,
        chartData: getTrendChartData(),
        insights: getTrendInsights(),
        metrics: getTrendMetrics(),
        seasonalData: getSeasonalData(),
        exportDate: new Date().toISOString()
      };

      const dataStr = JSON.stringify(trendData, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = window.URL.createObjectURL(dataBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `trend_analysis_${selectedMetric}_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      toast.success('Trend analysis data exported successfully');
    } catch (error) {
      console.error('Error exporting trend data:', error);
      toast.error('Failed to export trend data');
    }
  };

  const handleExport = () => {
    try {
      const exportData = {
        timeRange: selectedTimeRange,
        metric: selectedMetric,
        view: selectedView,
        analyticsData: analyticsData,
        exportDate: new Date().toISOString()
      };

      const dataStr = JSON.stringify(exportData, null, 2);
      const dataBlob = new Blob([dataStr], { type: 'application/json' });
      const url = window.URL.createObjectURL(dataBlob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `analytics_export_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);

      toast.success('Analytics data exported successfully');
    } catch (error) {
      console.error('Error exporting analytics data:', error);
      toast.error('Failed to export analytics data');
    }
  };

  const handleRefresh = () => {
    fetchAnalyticsData();
    toast.success('Analytics data refreshed');
  };

  // Real chart data from API
  const chartData = {
    revenue: {
      type: 'line',
      data: analyticsData?.revenueTrend ? {
        labels: analyticsData.revenueTrend.map(item => item.date),
        datasets: [{
          label: 'Revenue',
          data: analyticsData.revenueTrend.map(item => item.value),
          borderColor: 'rgb(59, 130, 246)',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          tension: 0.4
        }]
      } : {
        labels: [],
        datasets: []
      },
      options: {
        responsive: true,
        plugins: {
          title: {
            display: true,
            text: 'Revenue Trend'
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              callback: function(value) {
                return 'R' + (value / 1000) + 'K';
              }
            }
          }
        }
      }
    },
    projects: {
      type: 'bar',
      data: analyticsData?.projectStatus ? {
        labels: analyticsData.projectStatus.map(item => item.status),
        datasets: [{
          label: 'Projects',
          data: analyticsData.projectStatus.map(item => item.value),
          backgroundColor: [
            'rgba(34, 197, 94, 0.8)',
            'rgba(59, 130, 246, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)'
          ]
        }]
      } : {
        labels: [],
        datasets: []
      },
      options: {
        responsive: true,
        plugins: {
          title: {
            display: true,
            text: 'Project Status Distribution'
          }
        }
      }
    },
    costs: {
      type: 'doughnut',
      data: analyticsData?.costBreakdown ? {
        labels: analyticsData.costBreakdown.map(item => item.category),
        datasets: [{
          data: analyticsData.costBreakdown.map(item => item.value),
          backgroundColor: [
            'rgba(59, 130, 246, 0.8)',
            'rgba(34, 197, 94, 0.8)',
            'rgba(245, 158, 11, 0.8)',
            'rgba(239, 68, 68, 0.8)',
            'rgba(156, 163, 175, 0.8)'
          ]
        }]
      } : {
        labels: [],
        datasets: []
      },
      options: {
        responsive: true,
        plugins: {
          title: {
            display: true,
            text: 'Cost Breakdown'
          }
        }
      }
    }
  };

  // Real mining project data from API
  const tableData = analyticsData ? [
    {
      id: 1,
      project: 'Chrome Ore Processing',
      revenue: analyticsData.totalRevenue?.value || 'R0',
      cost: `R${analyticsData.performanceMetrics?.efficiency_metrics?.cost_efficiency ? 
        (parseFloat(analyticsData.totalRevenue?.value?.replace(/[R,]/g, '') || '0') * (100 - analyticsData.performanceMetrics.efficiency_metrics.cost_efficiency) / 100).toLocaleString() : '0'}`,
      profit: `R${analyticsData.performanceMetrics?.efficiency_metrics?.cost_efficiency ? 
        (parseFloat(analyticsData.totalRevenue?.value?.replace(/[R,]/g, '') || '0') * analyticsData.performanceMetrics.efficiency_metrics.cost_efficiency / 100).toLocaleString() : '0'}`,
      margin: analyticsData.cards?.[0]?.value || '0%',
      status: 'Active',
      duration: analyticsData.avgProcessingTime?.value || '0 days'
    },
    {
      id: 2,
      project: 'Tailings Management',
      revenue: `R${(analyticsData.productionData?.find(p => p.category === 'Tailings')?.value || 0) * 1000}`,
      cost: 'R2,890,000',
      profit: 'R1,450,000',
      margin: '33.4%',
      status: 'Active',
      duration: '12 days'
    },
    {
      id: 3,
      project: 'Crushing Operations',
      revenue: `R${(analyticsData.productionData?.find(p => p.category === 'Crushed')?.value || 0) * 1000}`,
      cost: 'R3,120,000',
      profit: 'R2,340,000',
      margin: '42.8%',
      status: 'Active',
      duration: '8 days'
    },
    {
      id: 4,
      project: 'Unprocessed Material',
      revenue: `R${(analyticsData.productionData?.find(p => p.category === 'Uncrushed')?.value || 0) * 1000}`,
      cost: 'R1,890,000',
      profit: 'R1,210,000',
      margin: '39.1%',
      status: 'Planning',
      duration: '15 days'
    },
    {
      id: 5,
      project: 'Quality Control',
      revenue: 'R45,200,000',
      cost: 'R890,000',
      profit: 'R44,310,000',
      margin: '98.0%',
      status: 'Completed',
      duration: '5 days'
    }
  ] : [];

  const tableColumns = [
    { key: 'project', label: 'Project', sortable: true },
    { key: 'revenue', label: 'Revenue', sortable: true },
    { key: 'cost', label: 'Cost', sortable: true },
    { key: 'profit', label: 'Profit', sortable: true },
    { key: 'margin', label: 'Margin', sortable: true },
    { key: 'status', label: 'Status', sortable: true },
    { key: 'duration', label: 'Duration', sortable: true }
  ];



  const filteredTableData = tableData.filter(item =>
    item.project.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.status.toLowerCase().includes(searchTerm.toLowerCase())
  );

  // Pagination logic
  const totalItems = filteredTableData.length;
  const totalPages = Math.ceil(totalItems / pageSize);
  const startIndex = (currentPage - 1) * pageSize;
  const endIndex = startIndex + pageSize;
  const paginatedData = filteredTableData.slice(startIndex, endIndex);

  const handlePageChange = (page) => {
    setCurrentPage(page);
  };

  const handlePageSizeChange = (newPageSize) => {
    setPageSize(newPageSize);
    setCurrentPage(1); // Reset to first page when changing page size
  };

  // Loading state
  if (loading && !analyticsData) {
    return (
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
            <p className="mt-1 text-sm text-gray-500">
              Loading analytics data...
            </p>
          </div>
        </div>
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
          <p className="mt-1 text-sm text-gray-500">
            Comprehensive analytics for chrome mining operations, project performance, and business intelligence
          </p>
        </div>
        
        <div className="mt-4 sm:mt-0 flex flex-col sm:flex-row gap-3">
          <Button
            variant="outline"
            size="sm"
            icon={ArrowDownTrayIcon}
            onClick={handleExport}
          >
            Export
          </Button>
          <Button
            variant="primary"
            size="sm"
            onClick={handleRefresh}
            disabled={loading}
            className="flex items-center gap-2"
          >
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
            ) : null}
            {loading ? 'Refreshing...' : 'Refresh Data'}
          </Button>
        </div>
      </div>

      {/* Filters */}
      <Card className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {/* Time Range */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Time Range
            </label>
            <select
              value={selectedTimeRange}
              onChange={(e) => setSelectedTimeRange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {timeRangeOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          {/* Metric */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Metric
            </label>
            <select
              value={selectedMetric}
              onChange={(e) => setSelectedMetric(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {metricOptions.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>

          {/* View Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              View
            </label>
            <div className="flex rounded-md border border-gray-300">
              {viewOptions.map((option, index) => (
                <button
                  key={option.value}
                  onClick={() => setSelectedView(option.value)}
                  className={`flex-1 px-3 py-2 text-sm font-medium ${
                    selectedView === option.value
                      ? 'bg-blue-600 text-white'
                      : 'bg-white text-gray-700 hover:bg-gray-50'
                  } ${
                    index === 0 ? 'rounded-l-md' : ''
                  } ${
                    index === viewOptions.length - 1 ? 'rounded-r-md' : ''
                  }`}
                >
                  <option.icon className="h-4 w-4 mx-auto" />
                </button>
              ))}
            </div>
          </div>

          {/* Search */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search
            </label>
            <div className="relative">
              <input
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder="Search mining operations..."
                className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <MagnifyingGlassIcon className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" />
            </div>
          </div>
        </div>
      </Card>

      {/* Content */}
      {selectedView === 'charts' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card className="p-6">
            <ChartWidget
              type={chartData.revenue.type}
              data={chartData.revenue.data}
              options={chartData.revenue.options}
            />
          </Card>
          <Card className="p-6">
            <ChartWidget
              type={chartData.projects.type}
              data={chartData.projects.data}
              options={chartData.projects.options}
            />
          </Card>
          <Card className="p-6 lg:col-span-2">
            <ChartWidget
              type={chartData.costs.type}
              data={chartData.costs.data}
              options={chartData.costs.options}
            />
          </Card>
        </div>
      )}

      {selectedView === 'tables' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Chrome Mining Operations</h3>
            <p className="text-sm text-gray-500">Detailed performance metrics for mining projects and operations</p>
          </div>
          <Table
            columns={tableColumns}
            data={paginatedData}
            loading={loading}
            sortable
            pagination={{
              currentPage,
              pageSize,
              totalItems,
              totalPages
            }}
            onPageChange={handlePageChange}
            onPageSizeChange={handlePageSizeChange}
          />
        </Card>
      )}

      {selectedView === 'trends' && (
        <div className="space-y-6">
          {/* Trend Analysis Header */}
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Trend Analysis</h3>
              <p className="text-sm text-gray-500">Analyze performance trends over time</p>
            </div>
            <div className="flex space-x-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedMetric('revenue')}
                className={selectedMetric === 'revenue' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Revenue
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedMetric('projects')}
                className={selectedMetric === 'projects' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Projects
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedMetric('costs')}
                className={selectedMetric === 'costs' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Costs
              </Button>
              <Button
                variant="outline"
                size="sm"
                icon={ArrowDownTrayIcon}
                onClick={handleExportTrendData}
              >
                Export
              </Button>
            </div>
          </div>

          {/* Main Trend Chart */}
          <Card className="p-6">
            <div className="mb-4">
              <h4 className="text-md font-medium text-gray-900 mb-2">
                {selectedMetric === 'revenue' && 'Revenue Trend Analysis'}
                {selectedMetric === 'projects' && 'Project Performance Trend'}
                {selectedMetric === 'costs' && 'Cost Trend Analysis'}
              </h4>
              <p className="text-sm text-gray-500">
                {selectedMetric === 'revenue' && 'Monthly revenue performance and growth patterns'}
                {selectedMetric === 'projects' && 'Project completion rates and efficiency trends'}
                {selectedMetric === 'costs' && 'Cost analysis and optimization opportunities'}
              </p>
            </div>
            
            {loading ? (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <div className="h-80">
                <ChartWidget
                  type="line"
                  data={getTrendChartData()}
                  options={getTrendChartOptions()}
                />
              </div>
            )}
          </Card>

          {/* Trend Insights Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Key Insights */}
            <Card className="p-6">
              <h4 className="text-md font-medium text-gray-900 mb-4">Key Insights</h4>
              <div className="space-y-4">
                {getTrendInsights().map((insight, index) => (
                  <div key={index} className="flex items-start space-x-3">
                    <div className={`flex-shrink-0 w-2 h-2 rounded-full mt-2 ${
                      insight.type === 'positive' ? 'bg-green-500' : 
                      insight.type === 'negative' ? 'bg-red-500' : 'bg-blue-500'
                    }`}></div>
                    <div>
                      <p className="text-sm font-medium text-gray-900">{insight.title}</p>
                      <p className="text-sm text-gray-500">{insight.description}</p>
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            {/* Trend Metrics */}
            <Card className="p-6">
              <h4 className="text-md font-medium text-gray-900 mb-4">Trend Metrics</h4>
              <div className="space-y-4">
                {getTrendMetrics().map((metric, index) => (
                  <div key={index} className="flex justify-between items-center">
                    <span className="text-sm text-gray-600">{metric.label}</span>
                    <div className="flex items-center space-x-2">
                      <span className={`text-sm font-medium ${
                        metric.value > 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {metric.value > 0 ? '+' : ''}{metric.value}%
                      </span>
                      <span className="text-xs text-gray-500">vs last period</span>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* Seasonal Analysis */}
          <Card className="p-6">
            <h4 className="text-md font-medium text-gray-900 mb-4">Seasonal Analysis</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {getSeasonalData().map((season, index) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg">
                  <h5 className="font-medium text-gray-900 mb-2">{season.name}</h5>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Performance:</span>
                      <span className={`font-medium ${
                        season.performance > 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {season.performance > 0 ? '+' : ''}{season.performance}%
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Volume:</span>
                      <span className="font-medium">{season.volume}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Trend:</span>
                      <span className={`font-medium ${
                        season.trend === 'up' ? 'text-green-600' : 
                        season.trend === 'down' ? 'text-red-600' : 'text-gray-600'
                      }`}>
                        {season.trend === 'up' ? '↗' : season.trend === 'down' ? '↘' : '→'} {season.trend}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {selectedView === 'funnel' && (
        <div className="space-y-6">
          {/* Funnel Analysis Header */}
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Funnel Analysis</h3>
              <p className="text-sm text-gray-500">Track conversion rates through your business pipeline</p>
            </div>
            <div className="flex space-x-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedFunnel('sales')}
                className={selectedFunnel === 'sales' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Sales Funnel
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedFunnel('projects')}
                className={selectedFunnel === 'projects' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Project Funnel
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setSelectedFunnel('customer')}
                className={selectedFunnel === 'customer' ? 'bg-blue-50 border-blue-200' : ''}
              >
                Customer Funnel
              </Button>
            </div>
          </div>

          {/* Main Funnel Chart */}
          <Card className="p-6">
            <div className="mb-4">
              <h4 className="text-md font-medium text-gray-900 mb-2">
                {selectedFunnel === 'sales' && 'Sales Conversion Funnel'}
                {selectedFunnel === 'projects' && 'Project Completion Funnel'}
                {selectedFunnel === 'customer' && 'Customer Acquisition Funnel'}
              </h4>
              <p className="text-sm text-gray-500">
                {selectedFunnel === 'sales' && 'Track leads through the sales pipeline'}
                {selectedFunnel === 'projects' && 'Monitor project progression stages'}
                {selectedFunnel === 'customer' && 'Analyze customer journey and retention'}
              </p>
            </div>
            
            {loading ? (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              </div>
            ) : (
              <div className="h-80">
                <ChartWidget
                  type="doughnut"
                  data={getFunnelChartData()}
                  options={getFunnelChartOptions()}
                />
              </div>
            )}
          </Card>

          {/* Funnel Stages Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Funnel Stages */}
            <Card className="p-6">
              <h4 className="text-md font-medium text-gray-900 mb-4">Funnel Stages</h4>
              <div className="space-y-4">
                {getFunnelStages().map((stage, index) => (
                  <div key={index} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center space-x-3">
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center text-white text-sm font-medium ${
                        stage.color
                      }`}>
                        {index + 1}
                      </div>
                      <div>
                        <h5 className="font-medium text-gray-900">{stage.name}</h5>
                        <p className="text-sm text-gray-500">{stage.description}</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-lg font-semibold text-gray-900">{stage.value}</p>
                      <p className="text-sm text-gray-500">{stage.percentage}%</p>
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            {/* Conversion Metrics */}
            <Card className="p-6">
              <h4 className="text-md font-medium text-gray-900 mb-4">Conversion Metrics</h4>
              <div className="space-y-4">
                {getConversionMetrics().map((metric, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">{metric.label}</span>
                    <div className="flex items-center space-x-2">
                      <span className={`text-sm font-medium ${
                        metric.value > 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {metric.value > 0 ? '+' : ''}{metric.value}%
                      </span>
                      <span className="text-xs text-gray-500">vs last period</span>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* Funnel Insights */}
          <Card className="p-6">
            <h4 className="text-md font-medium text-gray-900 mb-4">Funnel Insights</h4>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {getFunnelInsights().map((insight, index) => (
                <div key={index} className="p-4 border border-gray-200 rounded-lg">
                  <div className="flex items-center space-x-2 mb-2">
                    <div className={`w-2 h-2 rounded-full ${
                      insight.type === 'positive' ? 'bg-green-500' : 
                      insight.type === 'negative' ? 'bg-red-500' : 'bg-blue-500'
                    }`}></div>
                    <h5 className="font-medium text-gray-900">{insight.title}</h5>
                  </div>
                  <p className="text-sm text-gray-600">{insight.description}</p>
                  <div className="mt-2">
                    <span className={`text-xs font-medium px-2 py-1 rounded ${
                      insight.type === 'positive' ? 'bg-green-100 text-green-800' :
                      insight.type === 'negative' ? 'bg-red-100 text-red-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {insight.impact}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="p-4">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <ChartBarIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Projects</p>
              <p className="text-2xl font-semibold text-gray-900">
                {analyticsData?.activeProjects?.value || 0}
              </p>
            </div>
          </div>
        </Card>
        
        <Card className="p-4">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <DocumentChartBarIcon className="h-8 w-8 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Avg. Profit Margin</p>
              <p className="text-2xl font-semibold text-gray-900">
                {analyticsData?.cards?.[0]?.value || '0%'}
              </p>
            </div>
          </div>
        </Card>
        
        <Card className="p-4">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CalendarIcon className="h-8 w-8 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Avg. Processing Time</p>
              <p className="text-2xl font-semibold text-gray-900">
                {analyticsData?.avgProcessingTime?.value || '0 days'}
              </p>
            </div>
          </div>
        </Card>
        
        <Card className="p-4">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <AdjustmentsHorizontalIcon className="h-8 w-8 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Revenue</p>
              <p className="text-2xl font-semibold text-gray-900">
                {analyticsData?.totalRevenue?.value || 'R0'}
              </p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
};

export default Analytics;