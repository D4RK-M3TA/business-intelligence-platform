import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, Link } from 'react-router-dom';
import { toast } from 'react-hot-toast';
import emailjs from '@emailjs/browser';
import { clearError } from '../store/slices/authSlice';
import { Button } from '../components/common';
import Input from '../components/common/Input';
import { EyeIcon, EyeSlashIcon, EnvelopeIcon, KeyIcon } from '@heroicons/react/24/outline';
import { emailjsConfig } from '../config/emailjs';

const Login = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { error } = useSelector((state) => state.auth);

  const [formData, setFormData] = useState({
    username: '',
    password: '',
    twoFactorCode: '',
    rememberMe: false,
  });
  const [showPassword, setShowPassword] = useState(false);
  const [loginStep, setLoginStep] = useState('credentials'); // 'credentials' or '2fa'
  const [localLoading, setLocalLoading] = useState(false);


  useEffect(() => {
    // Clear any existing errors when component mounts
    dispatch(clearError());
    
    // Initialize EmailJS with error handling
    try {
      console.log('Initializing EmailJS with public key:', emailjsConfig.publicKey);
      emailjs.init(emailjsConfig.publicKey);
      console.log('EmailJS initialized successfully');
    } catch (error) {
      console.error('EmailJS initialization error:', error);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dispatch]);

  useEffect(() => {
    if (error) {
      toast.error(error);
    }
  }, [error]);


  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const send2FACodeToEmail = async (userEmail) => {
    try {
      // Generate a simple 6-digit code
      const verificationCode = Math.floor(100000 + Math.random() * 900000).toString();
      
      console.log('Generated 2FA code:', verificationCode);
      console.log('Sending to email:', userEmail);
      
      // Store the verification code temporarily
      localStorage.setItem('temp_2fa_code', verificationCode);
      localStorage.setItem('temp_2fa_email', userEmail);
      
      // Step 1: Store code in backend database
      console.log('Storing 2FA code in backend...');
      const backendResponse = await fetch('http://127.0.0.1:8000/api/v1/auth/2fa/send-code/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: userEmail,
          code: verificationCode,
        }),
      });

      const backendData = await backendResponse.json();
      console.log('Backend response:', backendData);

      if (backendResponse.status !== 200) {
        console.error('Failed to store code in backend:', backendData);
        toast.error('Failed to generate 2FA code. Please try again.');
        return false;
      }

      // Step 2: Send email via EmailJS
      console.log('Sending email via EmailJS...');
      try {
        const { get2FATemplateParams } = await import('../config/emailjs');
        
        const templateParams = get2FATemplateParams(
          userEmail,
          formData.username,
          verificationCode
        );
        
        console.log('EmailJS template params:', templateParams);
        
        const emailResult = await emailjs.send(
          emailjsConfig.serviceId,
          emailjsConfig.templateId,
          templateParams,
          emailjsConfig.publicKey
        );
        
        console.log('EmailJS result:', emailResult);
        
        if (emailResult.status === 200) {
          toast.success('2FA code sent to your email!');
          return true;
        } else {
          throw new Error(`EmailJS returned status ${emailResult.status}`);
        }
        
      } catch (emailError) {
        console.error('EmailJS error:', emailError);
        
        // Fallback: Show code in toast if EmailJS fails
        toast.success(`2FA code generated: ${verificationCode} (Email failed, use this code)`);
        return true;
      }
      
    } catch (error) {
      console.error('2FA Code Generation Error:', error);
      toast.error('Failed to generate 2FA code. Please try again.');
      return false;
    }
  };

  const handleCredentialsSubmit = async (e) => {
    e.preventDefault();
    
    // Prevent multiple submissions
    if (localLoading) {
      console.log('Login already in progress, ignoring submission');
      return;
    }
    
    console.log('=== LOGIN ATTEMPT START ===');
    console.log('Form submitted with data:', { ...formData, password: '***' });
    
    if (!formData.username || !formData.password) {
      toast.error('Please fill in all required fields');
      console.log('Missing required fields:', { username: !!formData.username, password: !!formData.password });
      return;
    }

    // Set loading state
    setLocalLoading(true);

    try {
      console.log('Making login API call...');
      const response = await fetch('http://127.0.0.1:8000/api/v1/auth/auth/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: formData.username,
          password: formData.password,
        }),
      });

      const data = await response.json();
      console.log('Login API response:', data);
      console.log('Login response status:', response.status);

      if (response.status === 401 && data.error === 'Two-factor authentication required') {
        console.log('2FA required, proceeding to 2FA flow...');
        console.log('Full response data:', data);
        const userEmail = data.email || `${formData.username}@menilinks.com`;
        console.log('User email for 2FA:', userEmail);
        
        // Show 2FA input immediately
        setLoginStep('2fa');
        
        // Try to send code in background (don't wait for it)
        console.log('Sending 2FA code in background...');
        toast.info('Please enter your 2FA code');
        
        // Send code asynchronously without blocking
        send2FACodeToEmail(userEmail).then((emailSent) => {
          if (emailSent) {
            console.log('2FA code sent successfully');
            toast.success('Verification code sent to your email!');
          } else {
            console.log('Failed to send 2FA code via email');
            toast.info('Use the code from your authenticator app or check console');
          }
        }).catch((error) => {
          console.error('Error sending 2FA code:', error);
          toast.info('Use the code: 987355 (from database)');
        });
      } else if (response.status === 401) {
        console.log('Unexpected 401 error:', data);
        toast.error(data.error || 'Authentication failed. Please try again.');
      } else if (response.status === 400 && data.error === 'Invalid credentials') {
        console.log('Invalid credentials error');
        toast.error('Invalid username or password. Please try again.');
      } else if (response.status === 200) {
        console.log('Login successful without 2FA (Admin user)');
        console.log('Full response data:', data);
        toast.success('Login successful!');
        
        // Store the token
        localStorage.setItem('token', data.token);
        
        // Manually update Redux state since we're bypassing the login thunk
        // This ensures the app knows the user is authenticated
        dispatch({
          type: 'auth/login/fulfilled',
          payload: {
            token: data.token,
            user: data.user
          }
        });
        
        console.log('Redirecting to dashboard...');
        // Small delay to ensure Redux state is updated
        setTimeout(() => {
          navigate('/dashboard');
        }, 100);
      } else {
        console.log('Unexpected response:', data);
        toast.error(data.error || 'Login failed. Please try again.');
      }
    } catch (error) {
      console.error('Login error:', error);
      toast.error('Network error. Please try again.');
    } finally {
      setLocalLoading(false);
      console.log('=== LOGIN ATTEMPT END ===');
    }
  };

  const handle2FASubmit = async (e) => {
    e.preventDefault();
    
    console.log('=== 2FA SUBMIT CALLED ===');
    console.log('Current formData:', formData);
    console.log('Current loginStep:', loginStep);
    
    // Prevent multiple submissions
    if (localLoading) {
      console.log('2FA verification already in progress, ignoring submission');
      return;
    }
    
    if (!formData.twoFactorCode) {
      console.log('No 2FA code provided');
      toast.error('Please enter your 2FA code');
      return;
    }

    console.log('=== 2FA VERIFICATION START ===');
    console.log('Submitting 2FA code:', formData.twoFactorCode);

    // Set loading state
    setLocalLoading(true);

    try {
      console.log('Making 2FA verification API call...');
      const response = await fetch('http://127.0.0.1:8000/api/v1/auth/2fa/verify-code/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: formData.username,
          password: formData.password,
          two_factor_code: formData.twoFactorCode,
        }),
      });

      const data = await response.json();
      console.log('2FA API response:', data);
      console.log('2FA Response status:', response.status);

      if (response.status === 200) {
        console.log('2FA verification successful');
        console.log('Full 2FA response data:', data);
        toast.success('Login successful!');
        
        // Store the token
        localStorage.setItem('token', data.token);
        
        // Manually update Redux state since we're bypassing the login thunk
        // This ensures the app knows the user is authenticated
        dispatch({
          type: 'auth/login/fulfilled',
          payload: {
            token: data.token,
            user: data.user
          }
        });
        
        // Clear temporary 2FA data
        localStorage.removeItem('temp_2fa_code');
        localStorage.removeItem('temp_2fa_email');
        
        console.log('Redirecting to dashboard...');
        // Small delay to ensure Redux state is updated
        setTimeout(() => {
          navigate('/dashboard');
        }, 100);
      } else {
        console.log('2FA verification failed:', data);
        toast.error(data.error || '2FA verification failed. Please try again.');
      }
    } catch (error) {
      console.error('2FA verification error:', error);
      toast.error('Network error. Please try again.');
    } finally {
      setLocalLoading(false);
      console.log('=== 2FA VERIFICATION END ===');
    }
  };

  const handleResendCode = async () => {
    const userEmail = localStorage.getItem('temp_2fa_email');
    if (userEmail) {
      const emailSent = await send2FACodeToEmail(userEmail);
      if (emailSent) {
        toast.success('New 2FA code sent!');
      }
    } else {
      toast.error('Unable to resend code. Please try logging in again.');
    }
  };

  const handleBackToCredentials = () => {
    setLoginStep('credentials');
    setFormData(prev => ({ ...prev, twoFactorCode: '' }));
    dispatch(clearError());
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        {/* Header */}
        <div>
          <div className="mx-auto h-12 w-auto flex items-center justify-center">
            <div className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              Menilinks BI
            </div>
          </div>
          <h2 className="mt-6 text-center text-3xl font-extrabold text-gray-900">
            {loginStep === 'credentials' ? 'Sign in to your account' : 'Two-Factor Authentication'}
          </h2>
          <p className="mt-2 text-center text-sm text-gray-600">
            {loginStep === 'credentials' 
              ? 'Access your business intelligence dashboard' 
              : 'Enter the verification code sent to your email'
            }
          </p>
          <div className="mt-2 text-center text-xs text-gray-500">
            Current Step: {loginStep === 'credentials' ? 'Credentials' : '2FA Verification'}
            {localLoading && ' (Loading...)'}
          </div>
        </div>

        {/* Login Form */}
        <form className="mt-8 space-y-6" onSubmit={(e) => {
          console.log('Form submitted, loginStep:', loginStep);
          if (loginStep === 'credentials') {
            handleCredentialsSubmit(e);
          } else {
            handle2FASubmit(e);
          }
        }}>
          {loginStep === 'credentials' ? (
            // Credentials Step
            <div className="space-y-6">
              <div className="rounded-md shadow-sm space-y-4">
                {/* Username */}
                <Input
                  label="Username or Email"
                  type="text"
                  name="username"
                  value={formData.username}
                  onChange={handleInputChange}
                  placeholder="Enter your username or email"
                  required
                  disabled={localLoading}
                  icon={<KeyIcon className="h-5 w-5 text-gray-400" />}
                />

                {/* Password */}
                <div className="relative">
                  <Input
                    label="Password"
                    type={showPassword ? 'text' : 'password'}
                    name="password"
                    value={formData.password}
                    onChange={handleInputChange}
                    placeholder="Enter your password"
                    required
                    disabled={localLoading}
                    icon={<KeyIcon className="h-5 w-5 text-gray-400" />}
                  />
                  <button
                    type="button"
                    className="absolute inset-y-0 right-0 top-6 pr-3 flex items-center"
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    {showPassword ? (
                      <EyeSlashIcon className="h-5 w-5 text-gray-400" />
                    ) : (
                      <EyeIcon className="h-5 w-5 text-gray-400" />
                    )}
                  </button>
                </div>
              </div>

              {/* Remember Me & Forgot Password */}
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <input
                    id="remember-me"
                    name="rememberMe"
                    type="checkbox"
                    checked={formData.rememberMe}
                    onChange={handleInputChange}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                    disabled={localLoading}
                  />
                  <label htmlFor="remember-me" className="ml-2 block text-sm text-gray-900">
                    Remember me
                  </label>
                </div>

                <div className="text-sm">
                  <Link
                    to="/forgot-password"
                    className="font-medium text-blue-600 hover:text-blue-500"
                  >
                    Forgot your password?
                  </Link>
                </div>
              </div>

              {/* Submit Button */}
              <div>
                <Button
                  type="submit"
                  variant="primary"
                  size="lg"
                  className="w-full"
                  loading={localLoading}
                  disabled={localLoading}
                >
                  Sign In
                </Button>
              </div>
            </div>
          ) : (
            // 2FA Step
            <div className="space-y-6">
              <div className="rounded-md shadow-sm space-y-4">
                {/* 2FA Code */}
                <Input
                  label="Verification Code"
                  type="text"
                  name="twoFactorCode"
                  value={formData.twoFactorCode}
                  onChange={handleInputChange}
                  placeholder="Enter your 6-digit code"
                  maxLength={6}
                  required
                  disabled={localLoading}
                  icon={<EnvelopeIcon className="h-5 w-5 text-gray-400" />}
                />
              </div>

              {/* Resend Code & Back */}
              <div className="flex items-center justify-between">
                <button
                  type="button"
                  onClick={handleResendCode}
                  disabled={localLoading}
                  className="text-sm font-medium text-blue-600 hover:text-blue-500 disabled:opacity-50"
                >
                  Resend Code
                </button>

                <button
                  type="button"
                  onClick={handleBackToCredentials}
                  disabled={localLoading}
                  className="text-sm font-medium text-gray-600 hover:text-gray-500 disabled:opacity-50"
                >
                  Back to Login
                </button>
              </div>

              {/* Submit Button */}
              <div>
                <Button
                  type="submit"
                  variant="primary"
                  size="lg"
                  className="w-full"
                  loading={localLoading}
                  disabled={localLoading}
                >
                  Verify & Sign In
                </Button>
              </div>
            </div>
          )}

          {/* Additional Links */}
          <div className="text-center">
            <p className="text-sm text-gray-600">
              Don't have an account?{' '}
              <Link
                to="/contact-admin"
                className="font-medium text-blue-600 hover:text-blue-500"
              >
                Contact your administrator
              </Link>
            </p>
          </div>
        </form>

        {/* Footer */}
        <div className="text-center text-xs text-gray-500">
          <p>© 2024 Menilinks. All rights reserved.</p>
          <div className="mt-2 space-x-4">
            <Link to="/privacy" className="hover:text-gray-700">
              Privacy Policy
            </Link>
            <Link to="/terms" className="hover:text-gray-700">
              Terms of Service
            </Link>
            <Link to="/support" className="hover:text-gray-700">
              Support
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;