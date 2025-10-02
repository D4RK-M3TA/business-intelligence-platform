#!/usr/bin/env node
/**
 * EmailJS Test Script for Menilinks BI Platform
 * 
 * This script helps test and diagnose EmailJS configuration issues.
 */

const emailjs = require('@emailjs/browser');

// Configuration
const config = {
  serviceId: 'service_mxfg7nm',
  templateId: 'template_6clrpg4',
  publicKey: 'nMUp9aNzoppox_mR7'
};

// Test email parameters
const testParams = {
  to_email: 'test@example.com', // Replace with your email
  to_name: 'Test User',
  verification_code: '123456',
  platform_name: 'Menilinks BI Platform',
  support_email: 'support@menilinks.com',
  expiry_minutes: 15,
  login_url: 'http://localhost:3000/login'
};

async function testEmailJS() {
  console.log('='.repeat(60));
  console.log('EmailJS Configuration Test');
  console.log('='.repeat(60));
  console.log();

  console.log('Configuration:');
  console.log(`Service ID: ${config.serviceId}`);
  console.log(`Template ID: ${config.templateId}`);
  console.log(`Public Key: ${config.publicKey}`);
  console.log();

  console.log('Test Parameters:');
  console.log(JSON.stringify(testParams, null, 2));
  console.log();

  try {
    console.log('Initializing EmailJS...');
    emailjs.init(config.publicKey);

    console.log('Sending test email...');
    const response = await emailjs.send(
      config.serviceId,
      config.templateId,
      testParams,
      config.publicKey
    );

    console.log('✅ Email sent successfully!');
    console.log('Response:', response);
    
  } catch (error) {
    console.error('❌ Email sending failed:');
    console.error('Error:', error);
    console.error();
    
    // Provide specific guidance based on error
    if (error.text && error.text.includes('412')) {
      console.log('🔧 This is a Gmail API authentication issue.');
      console.log('Solutions:');
      console.log('1. Reconfigure your Gmail service in EmailJS dashboard');
      console.log('2. Make sure to grant "Send email" permissions during OAuth');
      console.log('3. Try using SMTP instead of Gmail API');
      console.log('4. Check if your Gmail account has 2FA enabled');
    } else if (error.text && error.text.includes('400')) {
      console.log('🔧 This might be a template or parameter issue.');
      console.log('Solutions:');
      console.log('1. Check your template ID is correct');
      console.log('2. Verify all template variables are properly set');
      console.log('3. Make sure your email service is properly configured');
    } else if (error.text && error.text.includes('401')) {
      console.log('🔧 This is an authentication issue.');
      console.log('Solutions:');
      console.log('1. Check your public key is correct');
      console.log('2. Verify your EmailJS account is active');
      console.log('3. Make sure your service is properly configured');
    }
  }
}

function showSetupInstructions() {
  console.log('='.repeat(60));
  console.log('EmailJS Setup Instructions');
  console.log('='.repeat(60));
  console.log();

  console.log('Step 1: Fix Gmail API Issue');
  console.log('1. Go to https://dashboard.emailjs.com/');
  console.log('2. Click "Email Services"');
  console.log('3. Find your Gmail service and click "Reconnect"');
  console.log('4. During OAuth, grant these permissions:');
  console.log('   - Send email');
  console.log('   - Compose email');
  console.log();

  console.log('Step 2: Alternative - Use SMTP');
  console.log('1. Go to EmailJS Dashboard → Email Services');
  console.log('2. Click "Add New Service" → "SMTP"');
  console.log('3. Configure with your email provider:');
  console.log('   - Host: smtp.gmail.com (for Gmail)');
  console.log('   - Port: 587');
  console.log('   - Username: your-email@gmail.com');
  console.log('   - Password: your-app-password (not regular password)');
  console.log('   - From Email: your-email@gmail.com');
  console.log();

  console.log('Step 3: Create Email Template');
  console.log('1. Go to "Email Templates"');
  console.log('2. Create new template with these variables:');
  console.log('   - {{to_email}}, {{to_name}}, {{verification_code}}');
  console.log('   - {{platform_name}}, {{support_email}}, {{expiry_minutes}}');
  console.log('   - {{login_url}}');
  console.log();

  console.log('Step 4: Update Configuration');
  console.log('1. Get your new Service ID and Template ID');
  console.log('2. Update the config object in this script');
  console.log('3. Run the test again');
  console.log();
}

// Check if template ID is set
if (config.templateId === 'your_template_id') {
  console.log('⚠️  Please update the template ID in the config object first!');
  console.log();
  showSetupInstructions();
} else {
  testEmailJS();
}
