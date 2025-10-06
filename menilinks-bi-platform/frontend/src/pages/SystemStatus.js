import React, { useEffect, useState } from 'react';

const SystemStatus = () => {
  const [status, setStatus] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchStatus = async () => {
      try {
        const resp = await fetch('/api/v1/database/api/status/');
        if (!resp.ok) throw new Error('Failed to fetch status');
        const data = await resp.json();
        setStatus(data);
      } catch (e) {
        setError(e.message);
      }
    };
    fetchStatus();
  }, []);

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">System Status</h1>
      {error && (
        <div className="p-3 rounded border border-red-200 bg-red-50 text-red-700 mb-4">{error}</div>
      )}
      {!status ? (
        <div>Loading...</div>
      ) : (
        <div className="space-y-4">
          <div className="p-4 rounded border bg-white">
            <div className="font-semibold">Overall</div>
            <div className="text-gray-700">{status.overall_health} ({status.health_score})</div>
            <div className="text-sm text-gray-500">Last check: {status.timestamp || status.last_check}</div>
          </div>
          <div className="p-4 rounded border bg-white">
            <div className="font-semibold mb-2">Database</div>
            <pre className="text-sm whitespace-pre-wrap">{JSON.stringify(status.database_info, null, 2)}</pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default SystemStatus;


