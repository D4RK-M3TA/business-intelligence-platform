import React, { useState, useEffect } from 'react';

const SimpleTest = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        console.log('SimpleTest: Fetching data...');
        
        // Test multiple URLs
        const urls = [
          'http://localhost:8000/api/v1/dashboard/kpis/',
          'http://127.0.0.1:8000/api/v1/dashboard/kpis/',
          'http://0.0.0.0:8000/api/v1/dashboard/kpis/'
        ];
        
        for (const url of urls) {
          try {
            console.log(`SimpleTest: Trying ${url}`);
            const response = await fetch(url, { 
              method: 'GET',
              mode: 'cors',
              headers: {
                'Content-Type': 'application/json',
              }
            });
            console.log(`SimpleTest: Response status for ${url}:`, response.status);
            
            if (response.ok) {
              const result = await response.json();
              console.log('SimpleTest: Data received:', result);
              setData(result);
              setError(null);
              return; // Success, exit the loop
            } else {
              console.log(`SimpleTest: HTTP error for ${url}:`, response.status);
            }
          } catch (err) {
            console.error(`SimpleTest: Error for ${url}:`, err);
          }
        }
        
        // If we get here, all URLs failed
        setError('All API endpoints failed');
      } catch (err) {
        console.error('SimpleTest: General error:', err);
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="p-6">
        <h1 className="text-2xl font-bold mb-4">Simple Test</h1>
        <div className="bg-white p-4 rounded-lg shadow">
          <p>Loading...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6">
        <h1 className="text-2xl font-bold mb-4">Simple Test</h1>
        <div className="bg-white p-4 rounded-lg shadow">
          <p className="text-red-600">Error: {error}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-4">Simple Test</h1>
      <div className="bg-white p-4 rounded-lg shadow">
        <h2 className="text-lg font-semibold mb-2">Data Received:</h2>
        <pre className="text-xs overflow-auto max-h-96">
          {JSON.stringify(data, null, 2)}
        </pre>
      </div>
    </div>
  );
};

export default SimpleTest; 