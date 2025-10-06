import React from 'react';

const Security = () => (
  <div className="max-w-3xl mx-auto">
    <h1 className="text-2xl font-bold mb-4">Security</h1>
    <p className="text-gray-700 mb-4">
      We follow security best practices including authentication, role-based
      access control, HTTPS support, and auditing.
    </p>
    <ul className="list-disc ml-6 space-y-2 text-gray-700">
      <li>Role-based access control and MFA support</li>
      <li>Audit logging of key actions</li>
      <li>Encryption in transit; backups for disaster recovery</li>
    </ul>
  </div>
);

export default Security;


