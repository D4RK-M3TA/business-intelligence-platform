#!/usr/bin/env node
/**
 * Complete Setup Script for Menilinks BI Platform 2FA
 * 
 * This script sets up the complete EmailJS configuration and tests it.
 */

const fs = require('fs');
const path = require('path');
const readline = require('readline');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

// Your EmailJS configuration
const emailjsConfig = {
  serviceId: 'service_mxfg7nm',
  templateId: 'template_6clrpg4',
  publicKey: 'nMUp9aNzoppox_mR7'
};

function question(prompt) {
  return new Promise((resolve) => {
    rl.question(prompt, resolve);
  });
}

async function createEnvFile() {
  console.log('📝 Creating .env file...');
  
  const envContent = `# API Configuration
REACT_APP_API_URL=http://localhost:8000/api/v1

# EmailJS Configuration
REACT_APP_EMAILJS_SERVICE_ID=${emailjsConfig.serviceId}
REACT_APP_EMAILJS_TEMPLATE_ID=${emailjsConfig.templateId}
REACT_APP_EMAILJS_PUBLIC_KEY=${emailjsConfig.publicKey}

# Other Configuration
REACT_APP_ENVIRONMENT=development
REACT_APP_VERSION=1.0.0
`;

  const envPath = path.join(__dirname, '.env');
  
  try {
    fs.writeFileSync(envPath, envContent);
    console.log(`✅ .env file created: ${envPath}`);
    return true;
  } catch (error) {
    console.error(`❌ Failed to create .env file: ${error.message}`);
    return false;
  }
}

async function testEmailJS() {
  console.log('\n🧪 Testing EmailJS configuration...');
  
  try {
    // Dynamically import emailjs for testing
    const emailjs = require('@emailjs/browser');
    
    // Get test email from user
    const testEmail = await question('Enter your email address for testing: ');
    
    const testParams = {
      to_email: testEmail,
      to_name: 'Test User',
      verification_code: '123456',
      platform_name: 'Menilinks BI Platform',
      support_email: 'support@menilinks.com',
      expiry_minutes: 15,
      login_url: 'http://localhost:3000/login'
    };

    console.log('Sending test email...');
    
    emailjs.init(emailjsConfig.publicKey);
    
    const response = await emailjs.send(
      emailjsConfig.serviceId,
      emailjsConfig.templateId,
      testParams,
      emailjsConfig.publicKey
    );

    console.log('✅ Test email sent successfully!');
    console.log('Check your email for the verification code.');
    return true;
    
  } catch (error) {
    console.error('❌ EmailJS test failed:');
    console.error('Error:', error.text || error.message);
    
    if (error.text && error.text.includes('412')) {
      console.log('\n🔧 Gmail API Authentication Issue Detected');
      console.log('Solutions:');
      console.log('1. Go to https://dashboard.emailjs.com/');
      console.log('2. Click "Email Services"');
      console.log('3. Find your Gmail service and click "Reconnect"');
      console.log('4. During OAuth, grant these permissions:');
      console.log('   - Send email on your behalf');
      console.log('   - Compose and send new email messages');
      console.log('   - Read and manage your email');
      console.log('\n5. Try the test again after reconnecting');
    }
    
    return false;
  }
}

async function createTestUser() {
  console.log('\n👤 Creating test user...');
  
  const shouldCreate = await question('Do you want to create a test user with 2FA enabled? (y/n): ');
  
  if (shouldCreate.toLowerCase() !== 'y') {
    console.log('Skipping test user creation.');
    return;
  }
  
  console.log('\nTo create a test user, run this command in your backend directory:');
  console.log('cd ../backend');
  console.log('python manage.py create_user_with_2fa \\');
  console.log('  --username testuser \\');
  console.log('  --email your-email@example.com \\');
  console.log('  --full-name "Test User" \\');
  console.log('  --department "IT" \\');
  console.log('  --enable-2fa');
  console.log('\nReplace "your-email@example.com" with your actual email address.');
}

function showNextSteps() {
  console.log('\n🎯 Next Steps:');
  console.log('1. Fix any EmailJS issues if the test failed');
  console.log('2. Create a test user using the command above');
  console.log('3. Start your React development server: npm start');
  console.log('4. Go to http://localhost:3000/login');
  console.log('5. Test the login with 2FA functionality');
  console.log('\n📚 For detailed instructions, see: 2FA_SETUP_README.md');
}

async function main() {
  console.log('='.repeat(60));
  console.log('Menilinks BI Platform - Complete 2FA Setup');
  console.log('='.repeat(60));
  console.log();
  
  console.log('Your EmailJS Configuration:');
  console.log(`Service ID: ${emailjsConfig.serviceId}`);
  console.log(`Template ID: ${emailjsConfig.templateId}`);
  console.log(`Public Key: ${emailjsConfig.publicKey}`);
  console.log();

  // Step 1: Create .env file
  const envCreated = await createEnvFile();
  if (!envCreated) {
    console.log('Setup failed. Please check file permissions.');
    rl.close();
    return;
  }

  // Step 2: Test EmailJS
  const emailTestPassed = await testEmailJS();
  
  // Step 3: Create test user
  await createTestUser();
  
  // Step 4: Show next steps
  showNextSteps();
  
  console.log('\n✅ Setup completed!');
  rl.close();
}

// Run the setup
main().catch(error => {
  console.error('Setup failed:', error);
  rl.close();
});
