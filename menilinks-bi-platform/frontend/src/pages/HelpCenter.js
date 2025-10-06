import React from 'react';

const HelpCenter = () => {
  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Help Center</h1>
      <p className="text-gray-700 mb-4">
        Welcome to the Menilinks BI Help Center. Find quick answers and guides
        to get started and troubleshoot common issues.
      </p>
      <ul className="list-disc ml-6 space-y-2 text-gray-700">
        <li>Getting Started: logging in, navigation, dashboards</li>
        <li>Uploading data via Data Ingestion</li>
        <li>Generating Reports and exporting results</li>
        <li>Contact Support if you’re stuck</li>
      </ul>
    </div>
  );
};

export default HelpCenter;


