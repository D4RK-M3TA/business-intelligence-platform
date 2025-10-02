/**
 * Browser-compatible EmailJS test for 2FA
 * Run this in the browser console to test EmailJS
 */

// EmailJS configuration
const config = {
  serviceId: 'service_mxfg7nm',
  templateId: 'template_6clrpg4',
  publicKey: 'nMUp9aNzoppox_mR7'
};

// Test parameters
const testParams = {
  to_email: 'tebellokmoloto152@gmail.com',
  to_name: 'Test User',
  verification_code: '123456',
  platform_name: 'Menilinks BI Platform',
  support_email: 'support@menilinks.com',
  expiry_minutes: 15,
  login_url: 'http://localhost:3000/login'
};

// Initialize EmailJS
emailjs.init(config.publicKey);

// Test function
async function testEmailJS() {
  console.log('🧪 Testing EmailJS configuration...');
  console.log('Config:', config);
  console.log('Parameters:', testParams);
  
  try {
    console.log('Sending test email...');
    const response = await emailjs.send(
      config.serviceId,
      config.templateId,
      testParams,
      config.publicKey
    );
    
    console.log('✅ Email sent successfully!');
    console.log('Response:', response);
    console.log('Check your email for the verification code.');
    
  } catch (error) {
    console.error('❌ EmailJS test failed:');
    console.error('Error:', error);
    
    if (error.text && error.text.includes('412')) {
      console.log('🔧 Gmail API Authentication Issue');
      console.log('Please reconfigure your Gmail service in EmailJS dashboard');
    }
  }
}

// Run the test
testEmailJS();
