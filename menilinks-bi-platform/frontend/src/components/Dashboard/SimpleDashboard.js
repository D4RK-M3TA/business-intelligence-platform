import React, { useEffect, useState } from 'react';

const SimpleDashboard = () => {
  const [kpis, setKpis] = useState(null);
  const [dashboards, setDashboards] = useState(null);
  const [widgets, setWidgets] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Fetch KPIs
        const kpisResponse = await fetch('http://localhost:8000/api/v1/dashboard/kpis/');
        const kpisData = await kpisResponse.json();
        setKpis(kpisData);

        // Fetch Dashboards
        const dashboardsResponse = await fetch('http://localhost:8000/api/v1/dashboard/dashboards/');
        const dashboardsData = await dashboardsResponse.json();
        setDashboards(dashboardsData);

        // Fetch Widgets
        const widgetsResponse = await fetch('http://localhost:8000/api/v1/dashboard/widgets/');
        const widgetsData = await widgetsResponse.json();
        setWidgets(widgetsData);

        setLoading(false);
      } catch (error) {
        console.error('Error fetching data:', error);
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return <div className="p-6">Loading dashboard data...</div>;
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Simple Dashboard Test</h1>
      
      {/* KPIs */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">KPIs</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {kpis && (
            <>
              <div className="bg-white p-4 rounded-lg shadow">
                <h3 className="font-medium text-gray-900">Total Revenue</h3>
                <p className="text-2xl font-bold text-green-600">{kpis.totalRevenue?.value}</p>
                <p className="text-sm text-green-600">{kpis.totalRevenue?.change}</p>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <h3 className="font-medium text-gray-900">Chrome Processed</h3>
                <p className="text-2xl font-bold text-blue-600">{kpis.chromeProcessed?.value}</p>
                <p className="text-sm text-blue-600">{kpis.chromeProcessed?.change}</p>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <h3 className="font-medium text-gray-900">Active Projects</h3>
                <p className="text-2xl font-bold text-purple-600">{kpis.activeProjects?.value}</p>
                <p className="text-sm text-purple-600">{kpis.activeProjects?.change}</p>
              </div>
              <div className="bg-white p-4 rounded-lg shadow">
                <h3 className="font-medium text-gray-900">Avg Processing Time</h3>
                <p className="text-2xl font-bold text-orange-600">{kpis.avgProcessingTime?.value}</p>
                <p className="text-sm text-orange-600">{kpis.avgProcessingTime?.change}</p>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Dashboards */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">Dashboards</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {dashboards && dashboards.map((dashboard) => (
            <div key={dashboard.id} className="bg-white p-4 rounded-lg shadow">
              <h3 className="font-medium text-gray-900">{dashboard.name}</h3>
              <p className="text-sm text-gray-600">{dashboard.description}</p>
              <p className="text-xs text-gray-500 mt-2">Default: {dashboard.isDefault ? 'Yes' : 'No'}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Widgets */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">Widgets</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {widgets && widgets.map((widget) => (
            <div key={widget.id} className="bg-white p-4 rounded-lg shadow">
              <h3 className="font-medium text-gray-900">{widget.title}</h3>
              <p className="text-sm text-gray-600">Type: {widget.type}</p>
              <p className="text-xs text-gray-500 mt-2">Data points: {widget.data?.length || 0}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Raw Data */}
      <div className="mb-8">
        <h2 className="text-xl font-semibold mb-4">Raw Data (for debugging)</h2>
        <details className="bg-gray-100 p-4 rounded">
          <summary className="cursor-pointer font-medium">Click to expand</summary>
          <pre className="mt-2 text-xs overflow-auto">
            {JSON.stringify({ kpis, dashboards, widgets }, null, 2)}
          </pre>
        </details>
      </div>
    </div>
  );
};

export default SimpleDashboard; 