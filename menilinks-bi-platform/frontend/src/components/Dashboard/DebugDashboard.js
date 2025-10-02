import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchKPIs, fetchDashboards, fetchWidgets } from '../../store/slices/dashboardSlice';

const DebugDashboard = () => {
  const dispatch = useDispatch();
  const { kpis, dashboards, widgets, loading, kpiLoading, error, kpiError } = useSelector((state) => state.dashboard);
  const [manualData, setManualData] = useState(null);

  useEffect(() => {
    console.log('DebugDashboard: Dispatching actions');
    const promises = [
      dispatch(fetchKPIs({ timeRange: '7d' })),
      dispatch(fetchDashboards()),
      dispatch(fetchWidgets())
    ];
    
    Promise.all(promises).then((results) => {
      console.log('All actions completed:', results);
    }).catch((error) => {
      console.error('Error in actions:', error);
    });
  }, [dispatch]);

  const fetchManual = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/v1/dashboard/kpis/');
      const data = await response.json();
      setManualData(data);
      console.log('Manual fetch result:', data);
    } catch (error) {
      console.error('Manual fetch error:', error);
    }
  };

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Debug Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-2">Redux State</h2>
          <p>Loading: {loading ? 'true' : 'false'}</p>
          <p>KPI Loading: {kpiLoading ? 'true' : 'false'}</p>
          <p>Error: {error || 'none'}</p>
          <p>KPI Error: {kpiError || 'none'}</p>
          <p>KPIs: {kpis ? 'loaded' : 'not loaded'}</p>
          <p>Dashboards: {dashboards ? 'loaded' : 'not loaded'}</p>
          <p>Widgets: {widgets ? 'loaded' : 'not loaded'}</p>
        </div>
        
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-2">Actions</h2>
          <button 
            onClick={fetchManual}
            className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600"
          >
            Manual Fetch
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-2">KPIs Data</h2>
          <pre className="text-xs overflow-auto max-h-96">
            {JSON.stringify(kpis, null, 2)}
          </pre>
        </div>
        
        <div className="bg-white p-4 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-2">Manual Fetch Data</h2>
          <pre className="text-xs overflow-auto max-h-96">
            {JSON.stringify(manualData, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  );
};

export default DebugDashboard; 