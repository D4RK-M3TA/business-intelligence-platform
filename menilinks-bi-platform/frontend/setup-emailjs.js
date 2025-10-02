#!/usr/bin/env node
/**
 * EmailJS Setup Script for Menilinks BI Platform 2FA
 * 
 * This script helps you configure EmailJS for the 2FA system.
 * Run this script to get your EmailJS configuration details.
 */

const readline = require('readline');
const fs = require('fs');
const path = require('path');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

console.log('='.repeat(60));
console.log('Menilinks BI Platform - EmailJS Setup');
console.log('='.repeat(60));
console.log();

console.log('This script will help you configure EmailJS for 2FA.');
console.log('You will need to have an EmailJS account and create:');
console.log('1. An Email Service (Gmail, Outlook, etc.)');
console.log('2. An Email Template for 2FA codes');
console.log('3. Your API Public Key');
console.log();

function question(prompt) {
  return new Promise((resolve) => {
    rl.question(prompt, resolve);
  });
}

async function setupEmailJS() {
  try {
    console.log('Step 1: EmailJS Service Configuration');
    console.log('- Go to https://www.emailjs.com/');
    console.log('- Sign up or log in to your account');
    console.log('- Go to "Email Services" and add a new service');
    console.log('- Configure your email service (Gmail, Outlook, etc.)');
    console.log('- Note down your Service ID');
    console.log();

    const serviceId = await question('Enter your EmailJS Service ID: ');
    
    console.log();
    console.log('Step 2: Email Template Configuration');
    console.log('- Go to "Email Templates" in EmailJS dashboard');
    console.log('- Create a new template with the following variables:');
    console.log('  * {{to_email}} - Recipient email');
    console.log('  * {{to_name}} - Recipient name');
    console.log('  * {{verification_code}} - 6-digit verification code');
    console.log('  * {{platform_name}} - Platform name');
    console.log('  * {{support_email}} - Support email');
    console.log('  * {{expiry_minutes}} - Code expiry time');
    console.log('  * {{login_url}} - Login page URL');
    console.log();

    const templateId = await question('Enter your EmailJS Template ID: ');
    
    console.log();
    console.log('Step 3: API Key Configuration');
    console.log('- Go to "Account" → "API Keys" in EmailJS dashboard');
    console.log('- Copy your Public Key');
    console.log();

    const publicKey = await question('Enter your EmailJS Public Key: ');

    console.log();
    console.log('Step 4: Generate Environment File');
    
    const envContent = `# API Configuration
REACT_APP_API_URL=http://localhost:8000/api/v1

# EmailJS Configuration
REACT_APP_EMAILJS_SERVICE_ID=${serviceId}
REACT_APP_EMAILJS_TEMPLATE_ID=${templateId}
REACT_APP_EMAILJS_PUBLIC_KEY=${publicKey}

# Other Configuration
REACT_APP_ENVIRONMENT=development
REACT_APP_VERSION=1.0.0
`;

    const envPath = path.join(__dirname, '.env');
    fs.writeFileSync(envPath, envContent);
    
    console.log(`✅ Environment file created: ${envPath}`);
    console.log();

    console.log('Step 5: Email Template Example');
    console.log('Here is an example email template you can use:');
    console.log();
    console.log('Subject: Your Menilinks BI Platform Verification Code');
    console.log();
    console.log('Hello {{to_name}},');
    console.log();
    console.log('You have requested to sign in to {{platform_name}}.');
    console.log();
    console.log('Your verification code is: {{verification_code}}');
    console.log();
    console.log('This code will expire in {{expiry_minutes}} minutes.');
    console.log();
    console.log('If you did not request this code, please ignore this email or contact support at {{support_email}}.');
    console.log();
    console.log('Best regards,');
    console.log('The {{platform_name}} Team');
    console.log();
    console.log('---');
    console.log('This is an automated message, please do not reply to this email.');
    console.log();

    console.log('Step 6: Testing');
    console.log('To test your EmailJS configuration:');
    console.log('1. Start your React development server: npm start');
    console.log('2. Go to the login page');
    console.log('3. Try logging in with a user that has 2FA enabled');
    console.log('4. Check if the verification email is sent');
    console.log();

    console.log('✅ EmailJS setup completed!');
    console.log();
    console.log('Next steps:');
    console.log('1. Restart your React development server');
    console.log('2. Test the 2FA functionality');
    console.log('3. Check the 2FA_SETUP_README.md for more details');
    console.log();

  } catch (error) {
    console.error('❌ Setup failed:', error.message);
  } finally {
    rl.close();
  }
}

// Check if .env file already exists
const envPath = path.join(__dirname, '.env');
if (fs.existsSync(envPath)) {
  console.log('⚠️  .env file already exists!');
  question('Do you want to overwrite it? (y/n): ').then((answer) => {
    if (answer.toLowerCase() === 'y') {
      setupEmailJS();
    } else {
      console.log('Setup cancelled.');
      rl.close();
    }
  });
} else {
  setupEmailJS();
}
