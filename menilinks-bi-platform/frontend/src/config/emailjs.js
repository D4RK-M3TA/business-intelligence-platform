// EmailJS Configuration
export const emailjsConfig = {
  // Service ID from EmailJS dashboard
  serviceId: process.env.REACT_APP_EMAILJS_SERVICE_ID || 'service_mxfg7nm',
  
  // Template ID for 2FA verification emails
  templateId: process.env.REACT_APP_EMAILJS_TEMPLATE_ID || 'template_6clrpg4',
  
  // Public Key from EmailJS dashboard
  publicKey: process.env.REACT_APP_EMAILJS_PUBLIC_KEY || 'nMUp9aNzoppox_mR7',
};

// EmailJS Template Parameters Example
export const get2FATemplateParams = (userEmail, username, verificationCode) => ({
  to_email: userEmail,
  to_name: username,
  verification_code: verificationCode,
  platform_name: 'Menilinks BI Platform',
  support_email: 'support@menilinks.com',
  expiry_minutes: 15,
  login_url: `${window.location.origin}/login`,
});

// EmailJS Template Example (for reference)
/*
Subject: Your Menilinks BI Platform Verification Code

Hello {{to_name}},

You have requested to sign in to {{platform_name}}.

Your verification code is: {{verification_code}}

This code will expire in {{expiry_minutes}} minutes.

If you did not request this code, please ignore this email or contact support at {{support_email}}.

Best regards,
The {{platform_name}} Team

---
This is an automated message, please do not reply to this email.
*/
