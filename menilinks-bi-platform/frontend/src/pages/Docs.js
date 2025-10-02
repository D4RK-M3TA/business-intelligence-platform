import React from 'react';

const Docs = () => {
  return (
    <div className="prose max-w-none">
      <h1>Documentation</h1>
      <p>Technical documentation for APIs and data models.</p>
      <h2>Key Endpoints</h2>
      <ul>
        <li>/api/v1/analytics/data/kpi-summary/ — KPI data for dashboards.</li>
        <li>/api/v1/ml_models/ — Manage and run ML models.</li>
        <li>/api/v1/sales/ — Sales and expense resources.</li>
      </ul>
      <h2>Data Cutoff</h2>
      <p>All analytics adhere to the cutoff date configured in the backend.</p>
    </div>
  );
};

export default Docs;



