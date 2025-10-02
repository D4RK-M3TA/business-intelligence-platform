import React, { useState, useEffect } from 'react';

const TestDashboard = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch all dashboard data directly
        const [kpisResponse, dashboardsResponse, widgetsResponse] = await Promise.all([
          fetch('http://localhost:8000/api/v1/dashboard/kpis/'),
          fetch('http://localhost:8000/api/v1/dashboard/dashboards/'),
          fetch('http://localhost:8000/api/v1/dashboard/widgets/')
        ]);

        const kpis = await kpisResponse.json();
        const dashboards = await dashboardsResponse.json();
        const widgets = await widgetsResponse.json();

        setData({ kpis, dashboards, widgets });
        setError(null);
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl">Loading Test Dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-xl text-red-600">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Test Dashboard</h1>
        
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {/* Display KPI cards from the API response */}
          {data?.kpis?.cards?.map((card, index) => (
            <div key={index} className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900">{card.title}</h3>
              <p className="text-3xl font-bold text-blue-600">{card.value}</p>
              <p className="text-sm text-gray-500">{card.change} {card.changeType}</p>
            </div>
          ))}
          
          {/* Display main KPIs if cards don't exist */}
          {(!data?.kpis?.cards || data.kpis.cards.length === 0) && (
            <>
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900">Total Revenue</h3>
                <p className="text-3xl font-bold text-blue-600">{data?.kpis?.totalRevenue?.value || 'N/A'}</p>
                <p className="text-sm text-gray-500">{data?.kpis?.totalRevenue?.change || ''}</p>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900">Chrome Processed</h3>
                <p className="text-3xl font-bold text-blue-600">{data?.kpis?.chromeProcessed?.value || 'N/A'}</p>
                <p className="text-sm text-gray-500">{data?.kpis?.chromeProcessed?.change || ''}</p>
              </div>
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900">Active Projects</h3>
                <p className="text-3xl font-bold text-blue-600">{data?.kpis?.activeProjects?.value || 'N/A'}</p>
                <p className="text-sm text-gray-500">{data?.kpis?.activeProjects?.change || ''}</p>
              </div>
            </>
          )}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Available Dashboards</h3>
            {data?.dashboards?.map((dashboard, index) => (
              <div key={index} className="mb-4 p-4 border rounded-lg">
                <h4 className="font-semibold text-gray-800">{dashboard.name}</h4>
                <p className="text-sm text-gray-600">{dashboard.description}</p>
                <div className="mt-2 text-xs text-gray-500">
                  ID: {dashboard.id} | Default: {dashboard.isDefault ? 'Yes' : 'No'}
                </div>
              </div>
            ))}
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Available Widgets</h3>
            {data?.widgets?.map((widget, index) => (
              <div key={index} className="mb-4 p-4 border rounded-lg">
                <h4 className="font-semibold text-gray-800">{widget.title}</h4>
                <p className="text-sm text-gray-600">{widget.description}</p>
                <div className="mt-2 text-xs text-gray-500">
                  Type: {widget.type} | ID: {widget.id}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default TestDashboard; 