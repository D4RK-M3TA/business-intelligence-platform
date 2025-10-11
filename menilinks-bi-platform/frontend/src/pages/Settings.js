import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button, Loading, Modal } from '../components/common';
import Input from '../components/common/Input';
import {
  UserIcon,
  Cog6ToothIcon,
  BellIcon,
  ShieldCheckIcon,
  CircleStackIcon,
  GlobeAltIcon,
  KeyIcon,
  EyeIcon,
  EyeSlashIcon,
  TrashIcon,
  PlusIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

const Settings = () => {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('profile');
  const [loading, setLoading] = useState(false);
  const [showPasswordModal, setShowPasswordModal] = useState(false);
  const [show2FAModal, setShow2FAModal] = useState(false);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [passwordVisible, setPasswordVisible] = useState(false);
  const [deleteConfirmation, setDeleteConfirmation] = useState('');
  const [formData, setFormData] = useState({
    firstName: user?.first_name || user?.firstName || 'Tebello',
    lastName: user?.last_name || user?.lastName || 'Mokwena',
    email: user?.email || 'tebello.mokwena@menilinks.co.za',
    phone: '+27 82 123 4567',
    department: 'Mining Operations',
    role: 'Data Analyst',
    location: 'Polokwane, Limpopo',
    timezone: 'Africa/Johannesburg',
    language: 'en',
    emailNotifications: true,
    pushNotifications: true,
    smsNotifications: false,
    weeklyReports: true,
    monthlyReports: true,
    alertsEnabled: true,
    twoFactorEnabled: false,
    mlModelNotifications: true,
    dataSourceAlerts: true,
    anomalyDetections: true,
    projectPredictions: true,
    costOptimizationAlerts: true
  });

  // Update form data when user data changes
  useEffect(() => {
    if (user) {
      setFormData(prev => ({
        ...prev,
        firstName: user.first_name || user.firstName || prev.firstName,
        lastName: user.last_name || user.lastName || prev.lastName,
        email: user.email || prev.email,
        username: user.username || prev.username
      }));
    }
  }, [user]);

  const [passwordForm, setPasswordForm] = useState({
    current: '',
    new1: '',
    new2: ''
  });
  const [passwordError, setPasswordError] = useState('');
  const [passwordStrength, setPasswordStrength] = useState({ score: 0, label: 'Weak' });

  const evaluateStrength = (pwd) => {
    let score = 0;
    if (pwd.length >= 8) score++;
    if (/[A-Z]/.test(pwd)) score++;
    if (/[a-z]/.test(pwd)) score++;
    if (/[0-9]/.test(pwd)) score++;
    if (/[^A-Za-z0-9]/.test(pwd)) score++;
    const label = score >= 4 ? 'Strong' : score >= 3 ? 'Good' : 'Weak';
    return { score, label };
  };

  const tabs = [
    { id: 'profile', label: 'Profile', icon: UserIcon },
    { id: 'preferences', label: 'Preferences', icon: Cog6ToothIcon },
    { id: 'notifications', label: 'Notifications', icon: BellIcon },
    { id: 'security', label: 'Security', icon: ShieldCheckIcon },
    { id: 'integrations', label: 'Integrations', icon: CircleStackIcon }
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSaveProfile = async () => {
    setLoading(true);
    try {
      const resp = await fetch('/api/v1/auth/profile/update/', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          first_name: formData.firstName,
          last_name: formData.lastName,
          email: formData.email,
          phone: formData.phone,
          department: formData.department,
          role: formData.role,
        }),
        credentials: 'include',
      });
      if (!resp.ok) throw new Error('Failed to update profile');
      await resp.json();
      toast.success('Profile updated successfully');
    } catch (e) {
      toast.error(e.message || 'Profile update failed');
    } finally {
      setLoading(false);
    }
  };

  const handleSavePreferences = async () => {
    setLoading(true);
    try {
      const resp = await fetch('/api/v1/auth/profile/preferences/', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          timezone: formData.timezone,
          language: formData.language,
          weekly_reports: formData.weeklyReports,
          monthly_reports: formData.monthlyReports,
        }),
        credentials: 'include',
      });
      if (!resp.ok) throw new Error('Failed to save preferences');
      await resp.json();
      toast.success('Preferences saved successfully');
    } catch (e) {
      toast.error(e.message || 'Failed to save preferences');
    } finally {
      setLoading(false);
    }
  };

  const handleSaveNotifications = async () => {
    setLoading(true);
    try {
      const resp = await fetch('/api/v1/alerts/preferences/', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: formData.emailNotifications,
          push: formData.pushNotifications,
          sms: formData.smsNotifications,
          alerts_enabled: formData.alertsEnabled,
        }),
        credentials: 'include',
      });
      if (!resp.ok) throw new Error('Failed to update notifications');
      await resp.json();
      toast.success('Notification settings updated');
    } catch (e) {
      toast.error(e.message || 'Failed to update notifications');
    } finally {
      setLoading(false);
    }
  };

  const handleChangePassword = async () => {
    setLoading(true);
    setPasswordError('');
    try {
      const old_password = passwordForm.current;
      const new_password = passwordForm.new1;
      const confirm_password = passwordForm.new2;
      if (new_password !== confirm_password) {
        throw new Error('New passwords do not match');
      }
      const strength = evaluateStrength(new_password);
      if (strength.score < 3) {
        throw new Error('Password too weak. Use upper, lower, number and symbol.');
      }
      const resp = await fetch('/api/v1/auth/auth/password/change/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ old_password, new_password }),
        credentials: 'include',
      });
      if (!resp.ok) {
        const body = await resp.json().catch(() => ({}));
        throw new Error(body.detail || body.error || 'Failed to change password');
      }
      await resp.json();
      setShowPasswordModal(false);
      setPasswordForm({ current: '', new1: '', new2: '' });
      setPasswordStrength({ score: 0, label: 'Weak' });
      toast.success('Password changed successfully');
    } catch (e) {
      setPasswordError(e.message || 'Password change failed');
      toast.error(e.message || 'Password change failed');
    } finally {
      setLoading(false);
    }
  };

  const handleEnable2FA = async () => {
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setLoading(false);
      setShow2FAModal(false);
      setFormData(prev => ({ ...prev, twoFactorEnabled: true }));
      toast.success('Two-factor authentication enabled');
    }, 1000);
  };

  const handleDisable2FA = async () => {
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setLoading(false);
      setFormData(prev => ({ ...prev, twoFactorEnabled: false }));
      toast.success('Two-factor authentication disabled');
    }, 1000);
  };

  const handleDeleteAccount = async () => {
    if (deleteConfirmation !== 'DELETE') {
      toast.error('Please type "DELETE" to confirm account deletion');
      return;
    }

    setLoading(true);
    try {
      const resp = await fetch('/api/v1/auth/profile/delete/', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ confirmation: deleteConfirmation }),
        credentials: 'include',
      });
      
      if (!resp.ok) {
        const errorData = await resp.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to delete account');
      }
      
      const result = await resp.json();
      setShowDeleteModal(false);
      setDeleteConfirmation('');
      toast.success(result.detail || 'Account deleted successfully');
      
      // Redirect to login page after successful deletion
      setTimeout(() => {
        window.location.href = '/login';
      }, 2000);
      
    } catch (e) {
      toast.error(e.message || 'Failed to delete account');
    } finally {
      setLoading(false);
    }
  };

  const handleTestConnection = async (integration) => {
    try {
      if (integration === 'SQLite') {
        const resp = await fetch('/api/v1/database/api/status/');
        if (!resp.ok) throw new Error('Status endpoint error');
        const data = await resp.json();
        const info = data.database_info || data.database || {};
        toast.success(`DB OK: ${info.name || 'database'} • ${Math.round((info.size_mb || 0)*100)/100} MB`);
      } else {
        toast('Test not implemented for this integration', { icon: 'ℹ️' });
      }
    } catch (e) {
      toast.error(`Connection failed: ${e.message || 'Unknown error'}`);
    }
  };

  const handleConnectIntegration = (integration) => {
    toast.success(`Connecting to ${integration}...`);
  };

  const handleDisconnectIntegration = (integration) => {
    toast.success(`Disconnected from ${integration}`);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your Menilinks Mining BI Platform account and mining operations preferences
          </p>
        </div>
      </div>

      <div className="flex flex-col lg:flex-row gap-6">
        {/* Sidebar */}
        <div className="lg:w-64">
          <Card className="p-4">
            <nav className="space-y-1">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center px-3 py-2 text-sm font-medium rounded-md ${
                    activeTab === tab.id
                      ? 'bg-blue-100 text-blue-700'
                      : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                  }`}
                >
                  <tab.icon className="h-5 w-5 mr-3" />
                  {tab.label}
                </button>
              ))}
            </nav>
          </Card>
        </div>

        {/* Main Content */}
        <div className="flex-1">
          {activeTab === 'profile' && (
            <Card className="p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900">Profile Information</h3>
                <p className="text-sm text-gray-500">Update your mining operations profile and contact details</p>
              </div>

              <div className="space-y-6">
                {/* Profile Picture */}
                <div className="flex items-center space-x-6">
                  <div className="h-20 w-20 rounded-full bg-gray-300 flex items-center justify-center">
                    <UserIcon className="h-10 w-10 text-gray-600" />
                  </div>
                  <div>
                    <Button variant="outline" size="sm">
                      Change Photo
                    </Button>
                    <p className="text-xs text-gray-500 mt-1">JPG, GIF or PNG. 1MB max.</p>
                  </div>
                </div>

                {/* Personal Information */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      First Name
                    </label>
                    <Input
                      value={formData.firstName}
                      onChange={(e) => handleInputChange('firstName', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Last Name
                    </label>
                    <Input
                      value={formData.lastName}
                      onChange={(e) => handleInputChange('lastName', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Email Address
                    </label>
                    <Input
                      type="email"
                      value={formData.email}
                      onChange={(e) => handleInputChange('email', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Phone Number
                    </label>
                    <Input
                      value={formData.phone}
                      onChange={(e) => handleInputChange('phone', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Department
                    </label>
                    <select
                      value={formData.department}
                      onChange={(e) => handleInputChange('department', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option>Mining Operations</option>
                      <option>Data Analytics</option>
                      <option>Quality Control</option>
                      <option>Project Management</option>
                      <option>Maintenance</option>
                      <option>Safety & Compliance</option>
                      <option>Finance & Accounting</option>
                      <option>Human Resources</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Role
                    </label>
                    <Input
                      value={formData.role}
                      onChange={(e) => handleInputChange('role', e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Location
                    </label>
                    <select
                      value={formData.location}
                      onChange={(e) => handleInputChange('location', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option>Polokwane, Limpopo</option>
                      <option>Johannesburg, Gauteng</option>
                      <option>Cape Town, Western Cape</option>
                      <option>Durban, KwaZulu-Natal</option>
                      <option>Pretoria, Gauteng</option>
                      <option>Port Elizabeth, Eastern Cape</option>
                      <option>Bloemfontein, Free State</option>
                      <option>Nelspruit, Mpumalanga</option>
                      <option>Kimberley, Northern Cape</option>
                    </select>
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button
                    variant="primary"
                    onClick={handleSaveProfile}
                    loading={loading}
                  >
                    Save Changes
                  </Button>
                </div>
              </div>
            </Card>
          )}

          {activeTab === 'preferences' && (
            <Card className="p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900">Preferences</h3>
                <p className="text-sm text-gray-500">Customize your application experience</p>
              </div>

              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Timezone
                    </label>
                    <select
                      value={formData.timezone}
                      onChange={(e) => handleInputChange('timezone', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="Africa/Johannesburg">South Africa Standard Time (SAST)</option>
                      <option value="Africa/Cape_Town">Cape Town Time</option>
                      <option value="Africa/Durban">Durban Time</option>
                      <option value="UTC">UTC</option>
                      <option value="Europe/London">London Time (GMT)</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Language
                    </label>
                    <select
                      value={formData.language}
                      onChange={(e) => handleInputChange('language', e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="en">English</option>
                      <option value="es">Spanish</option>
                      <option value="fr">French</option>
                      <option value="de">German</option>
                      <option value="zh">Chinese</option>
                    </select>
                  </div>
                </div>

                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Mining Operations Reports</h4>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Weekly Mining Reports</p>
                        <p className="text-sm text-gray-500">Receive weekly chrome processing and production summaries</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.weeklyReports}
                        onChange={(e) => handleInputChange('weeklyReports', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Monthly Analytics Reports</p>
                        <p className="text-sm text-gray-500">Receive monthly BI analytics and performance reports</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.monthlyReports}
                        onChange={(e) => handleInputChange('monthlyReports', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button
                    variant="primary"
                    onClick={handleSavePreferences}
                    loading={loading}
                  >
                    Save Preferences
                  </Button>
                </div>
              </div>
            </Card>
          )}

          {activeTab === 'notifications' && (
            <Card className="p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900">Notification Settings</h3>
                <p className="text-sm text-gray-500">Choose how you want to be notified</p>
              </div>

              <div className="space-y-6">
                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Notification Channels</h4>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Email Notifications</p>
                        <p className="text-sm text-gray-500">Receive notifications via email</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.emailNotifications}
                        onChange={(e) => handleInputChange('emailNotifications', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Push Notifications</p>
                        <p className="text-sm text-gray-500">Receive browser push notifications</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.pushNotifications}
                        onChange={(e) => handleInputChange('pushNotifications', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">SMS Notifications</p>
                        <p className="text-sm text-gray-500">Receive critical alerts via SMS</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.smsNotifications}
                        onChange={(e) => handleInputChange('smsNotifications', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                  </div>
                </div>

                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Mining Operations Alerts</h4>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">ML Model Notifications</p>
                        <p className="text-sm text-gray-500">Alerts for ML model predictions and updates</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.mlModelNotifications}
                        onChange={(e) => handleInputChange('mlModelNotifications', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Data Source Alerts</p>
                        <p className="text-sm text-gray-500">Notifications for data ingestion and quality issues</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.dataSourceAlerts}
                        onChange={(e) => handleInputChange('dataSourceAlerts', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Anomaly Detection</p>
                        <p className="text-sm text-gray-500">Alerts for unusual patterns in mining operations</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.anomalyDetections}
                        onChange={(e) => handleInputChange('anomalyDetections', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Project Predictions</p>
                        <p className="text-sm text-gray-500">Notifications for project timeline and cost predictions</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.projectPredictions}
                        onChange={(e) => handleInputChange('projectPredictions', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Cost Optimization</p>
                        <p className="text-sm text-gray-500">Alerts for cost reduction opportunities</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.costOptimizationAlerts}
                        onChange={(e) => handleInputChange('costOptimizationAlerts', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-gray-900">System Alerts</p>
                        <p className="text-sm text-gray-500">Server and system status alerts</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={formData.alertsEnabled}
                        onChange={(e) => handleInputChange('alertsEnabled', e.target.checked)}
                        className="h-4 w-4 text-blue-600"
                      />
                    </div>
                  </div>
                </div>

                <div className="flex justify-end">
                  <Button
                    variant="primary"
                    onClick={handleSaveNotifications}
                    loading={loading}
                  >
                    Save Settings
                  </Button>
                </div>
              </div>
            </Card>
          )}

          {activeTab === 'security' && (
            <Card className="p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900">Security Settings</h3>
                <p className="text-sm text-gray-500">Manage your account security and authentication</p>
              </div>

              <div className="space-y-6">
                {/* Password */}
                <div className="border-b border-gray-200 pb-6">
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Password</h4>
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm text-gray-900">Change your password</p>
                      <p className="text-sm text-gray-500">Last changed 30 days ago</p>
                    </div>
                    <Button
                      variant="outline"
                      onClick={() => setShowPasswordModal(true)}
                    >
                      Change Password
                    </Button>
                  </div>
                </div>

                {/* Two-Factor Authentication: hidden for end users; managed by admins */}

                {/* Active Sessions */}
                <div className="border-b border-gray-200 pb-6">
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Active Sessions</h4>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Current Session</p>
                        <p className="text-sm text-gray-500">Chrome on Linux • Polokwane, Limpopo</p>
                      </div>
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        Active
                      </span>
                    </div>
                    <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Mining Operations Dashboard</p>
                        <p className="text-sm text-gray-500">Firefox • Last active 45 minutes ago</p>
                      </div>
                      <Button variant="ghost" size="sm">
                        Revoke
                      </Button>
                    </div>
                    <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <p className="text-sm font-medium text-gray-900">Mobile Analytics App</p>
                        <p className="text-sm text-gray-500">Android • Last active 1 day ago</p>
                      </div>
                      <Button variant="ghost" size="sm">
                        Revoke
                      </Button>
                    </div>
                  </div>
                </div>

                {/* Danger Zone */}
                <div>
                  <h4 className="text-sm font-medium text-red-900 mb-4">Danger Zone</h4>
                  <div className="border border-red-200 rounded-lg p-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm font-medium text-red-900">Delete Account</p>
                        <p className="text-sm text-red-600">Permanently delete your account and all data</p>
                      </div>
                      <Button
                        variant="outline"
                        onClick={() => setShowDeleteModal(true)}
                        className="border-red-300 text-red-700 hover:bg-red-50"
                      >
                        Delete Account
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          )}

          {activeTab === 'integrations' && (
            <Card className="p-6">
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900">Integrations</h3>
                <p className="text-sm text-gray-500">Connect with external services and tools</p>
              </div>

              <div className="space-y-6">
                {/* Connected Integrations */}
                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Connected Services</h4>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <div className="h-10 w-10 bg-blue-100 rounded-lg flex items-center justify-center">
                          <CircleStackIcon className="h-6 w-6 text-blue-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">SQLite Database</p>
                          <p className="text-sm text-gray-500">Connected • Last sync: 5 minutes ago</p>
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button variant="ghost" size="sm" onClick={() => handleTestConnection('SQLite')}>
                          Test
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDisconnectIntegration('SQLite')}>
                          Disconnect
                        </Button>
                      </div>
                    </div>

                    <div className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <div className="h-10 w-10 bg-green-100 rounded-lg flex items-center justify-center">
                          <GlobeAltIcon className="h-6 w-6 text-green-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Slack Workspace</p>
                          <p className="text-sm text-gray-500">Connected • Notifications enabled</p>
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button variant="ghost" size="sm" onClick={() => handleTestConnection('Slack')}>
                          Test
                        </Button>
                        <Button variant="ghost" size="sm" onClick={() => handleDisconnectIntegration('Slack')}>
                          Disconnect
                        </Button>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Available Integrations */}
                <div>
                  <h4 className="text-sm font-medium text-gray-900 mb-4">Available Integrations</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 border border-gray-200 rounded-lg">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="h-10 w-10 bg-purple-100 rounded-lg flex items-center justify-center">
                          <CircleStackIcon className="h-6 w-6 text-purple-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Microsoft Teams</p>
                          <p className="text-sm text-gray-500">Team collaboration</p>
                        </div>
                      </div>
                      <Button variant="outline" size="sm" onClick={() => handleConnectIntegration('Microsoft Teams')}>
                        Connect
                      </Button>
                    </div>

                    <div className="p-4 border border-gray-200 rounded-lg">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="h-10 w-10 bg-orange-100 rounded-lg flex items-center justify-center">
                          <CircleStackIcon className="h-6 w-6 text-orange-600" />
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">Google Analytics</p>
                          <p className="text-sm text-gray-500">Web analytics</p>
                        </div>
                      </div>
                      <Button variant="outline" size="sm" onClick={() => handleConnectIntegration('Google Analytics')}>
                        Connect
                      </Button>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          )}

        </div>
      </div>

      {/* Change Password Modal */}
      <Modal
        isOpen={showPasswordModal}
        onClose={() => setShowPasswordModal(false)}
        title="Change Password"
        size="md"
      >
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Current Password
            </label>
            <Input type="password" placeholder="Enter current password" value={passwordForm.current} onChange={(e)=>setPasswordForm(p=>({...p,current:e.target.value}))} />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              New Password
            </label>
            <Input type="password" placeholder="Enter new password" value={passwordForm.new1} onChange={(e)=>{ const v=e.target.value; setPasswordForm(p=>({...p,new1:v})); setPasswordStrength(evaluateStrength(v)); }} />
            <div className="mt-2 flex items-center space-x-2">
              <div className="h-2 w-24 bg-gray-200 rounded">
                <div className={`h-2 rounded ${passwordStrength.score>=4?'bg-green-500':passwordStrength.score>=3?'bg-yellow-500':'bg-red-500'}`} style={{ width: `${Math.min(passwordStrength.score,5)/5*100}%` }}></div>
              </div>
              <span className={`text-xs ${passwordStrength.score>=4?'text-green-700':passwordStrength.score>=3?'text-yellow-700':'text-red-700'}`}>{passwordStrength.label}</span>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Confirm New Password
            </label>
            <Input type="password" placeholder="Confirm new password" value={passwordForm.new2} onChange={(e)=>setPasswordForm(p=>({...p,new2:e.target.value}))} />
            {passwordError && (
              <p className="mt-2 text-sm text-red-600">{passwordError}</p>
            )}
          </div>
          <div className="flex justify-end space-x-3">
            <Button variant="outline" onClick={() => setShowPasswordModal(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={handleChangePassword} loading={loading}>
              Change Password
            </Button>
          </div>
        </div>
      </Modal>

      {/* Enable 2FA Modal */}
      <Modal
        isOpen={show2FAModal}
        onClose={() => setShow2FAModal(false)}
        title="Enable Two-Factor Authentication"
        size="md"
      >
        <div className="space-y-4">
          <div className="text-center">
            <div className="h-32 w-32 bg-gray-200 mx-auto mb-4 rounded-lg flex items-center justify-center">
              <p className="text-sm text-gray-500">QR Code</p>
            </div>
            <p className="text-sm text-gray-600">
              Scan this QR code with your authenticator app
            </p>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Verification Code
            </label>
            <Input placeholder="Enter 6-digit code" />
          </div>
          <div className="flex justify-end space-x-3">
            <Button variant="outline" onClick={() => setShow2FAModal(false)}>
              Cancel
            </Button>
            <Button variant="primary" onClick={handleEnable2FA} loading={loading}>
              Enable 2FA
            </Button>
          </div>
        </div>
      </Modal>

      {/* Delete Account Modal */}
      <Modal
        isOpen={showDeleteModal}
        onClose={() => setShowDeleteModal(false)}
        title="Delete Account"
        size="md"
      >
        <div className="space-y-4">
          <div className="flex items-center space-x-3 p-4 bg-red-50 rounded-lg">
            <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
            <div>
              <p className="text-sm font-medium text-red-800">This action cannot be undone</p>
              <p className="text-sm text-red-600">All your data will be permanently deleted</p>
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Type "DELETE" to confirm
            </label>
            <Input 
              placeholder="DELETE" 
              value={deleteConfirmation}
              onChange={(e) => setDeleteConfirmation(e.target.value)}
            />
          </div>
          <div className="flex justify-end space-x-3">
            <Button variant="outline" onClick={() => setShowDeleteModal(false)}>
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={handleDeleteAccount}
              loading={loading}
              className="bg-red-600 hover:bg-red-700"
            >
              Delete Account
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default Settings;