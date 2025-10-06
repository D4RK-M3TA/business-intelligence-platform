import React, { useState } from 'react';

const ContactSupport = () => {
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setSubmitted(true);
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Contact Support</h1>
      {!submitted ? (
        <form onSubmit={handleSubmit} className="space-y-4">
          <input className="w-full border rounded p-2" placeholder="Your email" required />
          <textarea className="w-full border rounded p-2" placeholder="Describe your issue" rows={6} required />
          <button className="px-4 py-2 bg-blue-600 text-white rounded" type="submit">Send</button>
        </form>
      ) : (
        <div className="p-4 bg-green-50 border border-green-200 rounded">
          We received your message. Our team will reach out shortly.
        </div>
      )}
      <p className="text-gray-600 mt-6">Or email us: support@menilinks.com</p>
    </div>
  );
};

export default ContactSupport;


