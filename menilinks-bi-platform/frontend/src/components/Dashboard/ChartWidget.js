import React, { useEffect, useRef } from 'react';
import { Loading } from '../common';
import { Chart, registerables } from 'chart.js';

// Register Chart.js components
Chart.register(...registerables);

const ChartWidget = ({
  type = 'line',
  data,
  config = {},
  height = 300,
  loading = false,
  className = '',
}) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    if (!data || loading || (Array.isArray(data) && data.length === 0)) return;

    const ctx = chartRef.current?.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart
    if (chartInstance.current) {
      chartInstance.current.destroy();
    }

    // Default chart options
    const defaultOptions = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
        },
        tooltip: {
          mode: 'index',
          intersect: false,
        },
      },
      scales: {
        x: {
          display: true,
          grid: {
            display: false,
          },
        },
        y: {
          display: true,
          grid: {
            color: 'rgba(0, 0, 0, 0.1)',
          },
        },
      },
    };

    // Chart type specific configurations
    const typeSpecificOptions = {
      line: {
        elements: {
          line: {
            tension: 0.4,
          },
          point: {
            radius: 4,
            hoverRadius: 6,
          },
        },
      },
      bar: {
        plugins: {
          legend: {
            display: data.datasets?.length > 1,
          },
        },
      },
      pie: {
        plugins: {
          legend: {
            position: 'right',
          },
        },
        scales: {
          x: {
            display: false,
          },
          y: {
            display: false,
          },
        },
      },
      doughnut: {
        plugins: {
          legend: {
            position: 'right',
          },
        },
        scales: {
          x: {
            display: false,
          },
          y: {
            display: false,
          },
        },
        cutout: '60%',
      },
    };

    // Merge options
    const chartOptions = {
      ...defaultOptions,
      ...typeSpecificOptions[type],
      ...config,
    };

    // Color palette - use config colors if provided, otherwise use default
    const defaultColors = [
      'rgba(59, 130, 246, 0.8)', // Blue
      'rgba(16, 185, 129, 0.8)', // Green
      'rgba(245, 158, 11, 0.8)', // Yellow
      'rgba(239, 68, 68, 0.8)',  // Red
      'rgba(139, 92, 246, 0.8)', // Purple
      'rgba(236, 72, 153, 0.8)', // Pink
      'rgba(6, 182, 212, 0.8)',  // Cyan
      'rgba(34, 197, 94, 0.8)',  // Emerald
    ];

    // Convert hex colors to rgba if config colors are provided
    const colors = config.colors ? 
      config.colors.map(hex => {
        // Convert hex to rgba
        const r = parseInt(hex.slice(1, 3), 16);
        const g = parseInt(hex.slice(3, 5), 16);
        const b = parseInt(hex.slice(5, 7), 16);
        return `rgba(${r}, ${g}, ${b}, 0.8)`;
      }) : 
      defaultColors;

    // Process data for Chart.js format
    let processedData;
    
    if (data.datasets) {
      // Data is already in Chart.js format
      processedData = {
        ...data,
        datasets: data.datasets.map((dataset, index) => ({
          ...dataset,
          backgroundColor: dataset.backgroundColor || colors[index % colors.length],
          borderColor: dataset.borderColor || colors[index % colors.length].replace('0.8', '1'),
          borderWidth: dataset.borderWidth || (type === 'line' ? 2 : 1),
        })),
      };
    } else if (Array.isArray(data)) {
      // Data is in simple array format, convert to Chart.js format
      const labels = data.map(item => item.date || item.category || item.status || item.label || '');
      const values = data.map(item => item.value || 0);
      
      // For bar and pie charts, use different colors for each category
      if (type === 'bar' || type === 'pie' || type === 'doughnut') {
        processedData = {
          labels: labels,
          datasets: [{
            label: config.label || 'Data',
            data: values,
            backgroundColor: labels.map((_, index) => colors[index % colors.length]),
            borderColor: labels.map((_, index) => colors[index % colors.length].replace('0.8', '1')),
            borderWidth: type === 'line' ? 2 : 1,
            fill: type === 'line' ? false : true,
          }]
        };
      } else {
        // For line charts, use single color
        processedData = {
          labels: labels,
          datasets: [{
            label: config.label || 'Data',
            data: values,
            backgroundColor: colors[0],
            borderColor: colors[0].replace('0.8', '1'),
            borderWidth: type === 'line' ? 2 : 1,
            fill: type === 'line' ? false : true,
          }]
        };
      }
    } else {
      // No valid data
      processedData = {
        labels: [],
        datasets: []
      };
    }

    // Create chart
    chartInstance.current = new Chart(ctx, {
      type,
      data: processedData,
      options: chartOptions,
    });

    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }
    };
  }, [data, type, config, loading]);

  if (loading) {
    return (
      <div style={{ height }} className="flex items-center justify-center">
        <Loading text="Loading chart..." />
      </div>
    );
  }

  if (!data || (data.datasets && data.datasets.length === 0) || (Array.isArray(data) && data.length === 0)) {
    return (
      <div 
        style={{ height }} 
        className="flex items-center justify-center text-gray-500"
      >
        No data available
      </div>
    );
  }

  return (
    <div style={{ height }} className={className}>
      <canvas ref={chartRef} />
    </div>
  );
};

// Predefined chart configurations
export const chartConfigs = {
  revenue: {
    type: 'line',
    options: {
      plugins: {
        title: {
          display: true,
          text: 'Revenue Trend',
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            callback: function(value) {
              return 'R' + value.toLocaleString();
            },
          },
        },
      },
    },
  },
  production: {
    type: 'bar',
    options: {
      plugins: {
        title: {
          display: true,
          text: 'Production Volume',
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          ticks: {
            callback: function(value) {
              return value + ' kg';
            },
          },
        },
      },
    },
  },
  costs: {
    type: 'pie',
    options: {
      plugins: {
        title: {
          display: true,
          text: 'Cost Breakdown',
        },
        tooltip: {
          callbacks: {
            label: function(context) {
              const label = context.label || '';
              const value = context.parsed;
              const total = context.dataset.data.reduce((a, b) => a + b, 0);
              const percentage = ((value / total) * 100).toFixed(1);
              return `${label}: R${value.toLocaleString()} (${percentage}%)`;
            },
          },
        },
      },
    },
  },
};

export default ChartWidget;