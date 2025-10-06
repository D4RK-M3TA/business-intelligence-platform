import React from 'react';

const Documentation = () => {
  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Documentation</h1>
      <p className="text-gray-700 mb-4">
        Product docs for Menilinks BI. For the REST API schema, see
        <a className="text-blue-600 hover:underline ml-1" href="http://localhost:8000/api/docs/" target="_blank" rel="noreferrer">API Docs</a>.
      </p>
      <h2 className="text-xl font-semibold mt-6 mb-2">Key Topics</h2>
      <ul className="list-disc ml-6 space-y-2 text-gray-700">
        <li>Authentication and roles</li>
        <li>Dashboards and Analytics</li>
        <li>Churn & Sales Forecast modules</li>
        <li>Exporting reports</li>
      </ul>
    </div>
  );
};

export default Documentation;


