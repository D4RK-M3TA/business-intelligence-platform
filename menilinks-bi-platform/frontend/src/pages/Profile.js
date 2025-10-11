import React, { useState, useEffect } from 'react';
import { useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button } from '../components/common';
import Input from '../components/common/Input';
import {
  UserIcon,
  CameraIcon,
  PencilIcon,
  CalendarIcon,
  ClockIcon,
  ChartBarIcon,
  DocumentTextIcon,
  BellIcon,
  CogIcon,
  EyeIcon,
  StarIcon,
  TrophyIcon,
  FireIcon
} from '@heroicons/react/24/outline';

const Profile = () => {
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('overview');
  const [loading, setLoading] = useState(false);
  const [editing, setEditing] = useState(false);
  const [formData, setFormData] = useState({
    firstName: user?.first_name || user?.firstName || 'User',
    lastName: user?.last_name || user?.lastName || 'Name',
    email: user?.email || 'user@menilinks.co.za',
    phone: '+27 82 123 4567',
    department: 'Mining Operations',
    role: 'Data Analyst',
    bio: 'Specialist in ML-powered business intelligence with expertise in project prediction, sales forecasting, customer churn analysis, and anomaly detection for mining operations.',
    location: 'Polokwane, Limpopo',
    website: 'https://menilinks.co.za',
    linkedin: 'https://linkedin.com/in/user'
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

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'activity', label: 'Activity' },
    { id: 'achievements', label: 'Achievements' },
    { id: 'preferences', label: 'Preferences' }
  ];

  const stats = [
    { label: 'ML Models Deployed', value: '5', icon: ChartBarIcon, color: 'blue' },
    { label: 'Data Sources', value: '3', icon: DocumentTextIcon, color: 'green' },
    { label: 'Active Alerts', value: '8', icon: BellIcon, color: 'yellow' },
    { label: 'Predictions Made', value: '156', icon: CalendarIcon, color: 'purple' }
  ];

  const recentActivity = [
    {
      id: 1,
      type: 'dashboard',
      action: 'Ran project prediction',
      target: 'Loading Task Duration & Cost',
      timestamp: '2 hours ago',
      icon: ChartBarIcon
    },
    {
      id: 2,
      type: 'report',
      action: 'Generated sales forecast',
      target: 'Chrome Ore Revenue Projection',
      timestamp: '5 hours ago',
      icon: DocumentTextIcon
    },
    {
      id: 3,
      type: 'alert',
      action: 'Configured anomaly detection',
      target: 'Cost Pattern Monitoring',
      timestamp: '1 day ago',
      icon: BellIcon
    },
    {
      id: 4,
      type: 'settings',
      action: 'Uploaded sales data',
      target: '252 Records Processed',
      timestamp: '2 days ago',
      icon: CogIcon
    },
    {
      id: 5,
      type: 'view',
      action: 'Analyzed customer churn',
      target: 'RFM Analysis Results',
      timestamp: '3 days ago',
      icon: EyeIcon
    }
  ];

  const achievements = [
    {
      id: 1,
      title: 'ML Model Deployer',
      description: 'Successfully deployed 5 ML models',
      icon: TrophyIcon,
      earned: true,
      date: '2024-01-15'
    },
    {
      id: 2,
      title: 'Data Analyst Expert',
      description: 'Processed 252+ sales records',
      icon: StarIcon,
      earned: true,
      date: '2024-01-10'
    },
    {
      id: 3,
      title: 'Prediction Master',
      description: 'Generated 100+ predictions',
      icon: DocumentTextIcon,
      earned: false,
      progress: 156
    },
    {
      id: 4,
      title: 'Churn Prediction Specialist',
      description: 'Built customer retention models',
      icon: FireIcon,
      earned: false,
      progress: 85
    }
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleSaveProfile = async () => {
    setLoading(true);
    // Simulate API call
    setTimeout(() => {
      setLoading(false);
      setEditing(false);
      toast.success('Profile updated successfully');
    }, 1000);
  };

  const handleCancelEdit = () => {
    setEditing(false);
    // Reset form data to original user values
    setFormData({
      firstName: user?.first_name || user?.firstName || 'User',
      lastName: user?.last_name || user?.lastName || 'Name',
      email: user?.email || 'user@menilinks.co.za',
      phone: '+27 82 123 4567',
      department: 'Mining Operations',
      role: 'Data Analyst',
      bio: 'Specialist in ML-powered business intelligence with expertise in project prediction, sales forecasting, customer churn analysis, and anomaly detection for mining operations.',
      location: 'Polokwane, Limpopo',
      website: 'https://menilinks.co.za',
      linkedin: 'https://linkedin.com/in/user'
    });
  };

  const getActivityIcon = (type) => {
    switch (type) {
      case 'dashboard': return ChartBarIcon;
      case 'report': return DocumentTextIcon;
      case 'alert': return BellIcon;
      case 'settings': return CogIcon;
      case 'view': return EyeIcon;
      default: return UserIcon;
    }
  };

  const getActivityColor = (type) => {
    switch (type) {
      case 'dashboard': return 'text-blue-600 bg-blue-100';
      case 'report': return 'text-green-600 bg-green-100';
      case 'alert': return 'text-yellow-600 bg-yellow-100';
      case 'settings': return 'text-purple-600 bg-purple-100';
      case 'view': return 'text-gray-600 bg-gray-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Profile</h1>
          <p className="mt-1 text-sm text-gray-500">
            Manage your profile information and view your activity
          </p>
        </div>
      </div>

      {/* Profile Header */}
      <Card className="p-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:space-x-6">
          {/* Profile Picture */}
          <div className="relative mb-4 sm:mb-0">
            <div className="h-24 w-24 rounded-full bg-gray-300 flex items-center justify-center">
              <UserIcon className="h-12 w-12 text-gray-600" />
            </div>
            <button className="absolute bottom-0 right-0 h-8 w-8 bg-blue-600 rounded-full flex items-center justify-center text-white hover:bg-blue-700">
              <CameraIcon className="h-4 w-4" />
            </button>
          </div>

          {/* Profile Info */}
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <h2 className="text-xl font-bold text-gray-900">
                {formData.firstName} {formData.lastName}
              </h2>
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                Active
              </span>
            </div>
            <p className="text-gray-600 mb-1">{formData.role} • {formData.department}</p>
            <p className="text-gray-500 text-sm">{formData.location}</p>
            <p className="text-gray-700 mt-2">{formData.bio}</p>
          </div>

          {/* Action Button */}
          <div className="mt-4 sm:mt-0">
            {editing ? (
              <div className="flex space-x-2">
                <Button
                  variant="outline"
                  onClick={handleCancelEdit}
                  disabled={loading}
                >
                  Cancel
                </Button>
                <Button
                  variant="primary"
                  onClick={handleSaveProfile}
                  loading={loading}
                >
                  Save Changes
                </Button>
              </div>
            ) : (
              <Button
                variant="outline"
                onClick={() => setEditing(true)}
                className="flex items-center space-x-2"
              >
                <PencilIcon className="h-4 w-4" />
                <span>Edit Profile</span>
              </Button>
            )}
          </div>
        </div>
      </Card>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Stats */}
          <div className="lg:col-span-2 space-y-6">
            {/* Statistics Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {stats.map((stat, index) => (
                <Card key={index} className="p-4">
                  <div className="flex items-center">
                    <div className={`p-2 rounded-lg bg-${stat.color}-100`}>
                      <stat.icon className={`h-6 w-6 text-${stat.color}-600`} />
                    </div>
                    <div className="ml-3">
                      <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
                      <p className="text-sm text-gray-500">{stat.label}</p>
                    </div>
                  </div>
                </Card>
              ))}
            </div>

            {/* Profile Details */}
            {editing ? (
              <Card className="p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Edit Profile</h3>
                <div className="space-y-4">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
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
                        Email
                      </label>
                      <Input
                        type="email"
                        value={formData.email}
                        onChange={(e) => handleInputChange('email', e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Phone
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
                        <option>Plant Engineering</option>
                        <option>Quality Control</option>
                        <option>Environmental</option>
                        <option>Maintenance</option>
                        <option>Safety</option>
                        <option>Finance</option>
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
                      <Input
                        value={formData.location}
                        onChange={(e) => handleInputChange('location', e.target.value)}
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Website
                      </label>
                      <Input
                        value={formData.website}
                        onChange={(e) => handleInputChange('website', e.target.value)}
                      />
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Bio
                    </label>
                    <textarea
                      value={formData.bio}
                      onChange={(e) => handleInputChange('bio', e.target.value)}
                      rows={3}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                  </div>
                </div>
              </Card>
            ) : (
              <Card className="p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Contact Information</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Email</span>
                    <span className="text-sm text-gray-900">{formData.email}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Phone</span>
                    <span className="text-sm text-gray-900">{formData.phone}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Department</span>
                    <span className="text-sm text-gray-900">{formData.department}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Location</span>
                    <span className="text-sm text-gray-900">{formData.location}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Website</span>
                    <a href={formData.website} className="text-sm text-blue-600 hover:text-blue-800">
                      {formData.website}
                    </a>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">Data Sources</span>
                    <span className="text-sm text-gray-900">3 Active</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-sm font-medium text-gray-500">ML Models</span>
                    <span className="text-sm text-gray-900">5 Deployed</span>
                  </div>
                </div>
              </Card>
            )}
          </div>

          {/* Recent Activity */}
          <div>
            <Card className="p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
              <div className="space-y-4">
                {recentActivity.slice(0, 5).map((activity) => {
                  const IconComponent = getActivityIcon(activity.type);
                  return (
                    <div key={activity.id} className="flex items-start space-x-3">
                      <div className={`p-2 rounded-lg ${getActivityColor(activity.type)}`}>
                        <IconComponent className="h-4 w-4" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-gray-900">
                          {activity.action} <span className="font-medium">{activity.target}</span>
                        </p>
                        <p className="text-xs text-gray-500 flex items-center mt-1">
                          <ClockIcon className="h-3 w-3 mr-1" />
                          {activity.timestamp}
                        </p>
                      </div>
                    </div>
                  );
                })}
              </div>
            </Card>
          </div>
        </div>
      )}

      {activeTab === 'activity' && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Activity History</h3>
          <div className="space-y-4">
            {recentActivity.map((activity) => {
              const IconComponent = getActivityIcon(activity.type);
              return (
                <div key={activity.id} className="flex items-start space-x-4 p-4 border border-gray-200 rounded-lg">
                  <div className={`p-3 rounded-lg ${getActivityColor(activity.type)}`}>
                    <IconComponent className="h-5 w-5" />
                  </div>
                  <div className="flex-1">
                    <p className="text-sm font-medium text-gray-900">
                      {activity.action}
                    </p>
                    <p className="text-sm text-gray-600 mt-1">
                      {activity.target}
                    </p>
                    <p className="text-xs text-gray-500 flex items-center mt-2">
                      <ClockIcon className="h-3 w-3 mr-1" />
                      {activity.timestamp}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      )}

      {activeTab === 'achievements' && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Achievements</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {achievements.map((achievement) => (
              <div
                key={achievement.id}
                className={`p-4 border-2 rounded-lg ${
                  achievement.earned
                    ? 'border-yellow-200 bg-yellow-50'
                    : 'border-gray-200 bg-gray-50'
                }`}
              >
                <div className="flex items-start space-x-3">
                  <div className={`p-2 rounded-lg ${
                    achievement.earned ? 'bg-yellow-100' : 'bg-gray-100'
                  }`}>
                    <achievement.icon className={`h-6 w-6 ${
                      achievement.earned ? 'text-yellow-600' : 'text-gray-400'
                    }`} />
                  </div>
                  <div className="flex-1">
                    <h4 className={`font-medium ${
                      achievement.earned ? 'text-gray-900' : 'text-gray-500'
                    }`}>
                      {achievement.title}
                    </h4>
                    <p className={`text-sm mt-1 ${
                      achievement.earned ? 'text-gray-600' : 'text-gray-400'
                    }`}>
                      {achievement.description}
                    </p>
                    {achievement.earned ? (
                      <p className="text-xs text-yellow-600 mt-2">
                        Earned on {achievement.date}
                      </p>
                    ) : (
                      <div className="mt-2">
                        <div className="flex justify-between text-xs text-gray-500 mb-1">
                          <span>Progress</span>
                          <span>{achievement.progress}/100</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div
                            className="bg-blue-600 h-2 rounded-full"
                            style={{ width: `${achievement.progress}%` }}
                          ></div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}

      {activeTab === 'preferences' && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">User Preferences</h3>
          <div className="space-y-6">
            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">ML Model Preferences</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Auto-retrain models</p>
                    <p className="text-sm text-gray-500">Automatically retrain ML models weekly</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Show prediction confidence</p>
                    <p className="text-sm text-gray-500">Display confidence scores for predictions</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
              </div>
            </div>

            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">Alert Preferences</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Anomaly alerts</p>
                    <p className="text-sm text-gray-500">Get notified of unusual cost patterns</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Model performance alerts</p>
                    <p className="text-sm text-gray-500">Alert when prediction accuracy drops</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
              </div>
            </div>

            <div>
              <h4 className="text-sm font-medium text-gray-900 mb-3">Data Preferences</h4>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Auto-sync data sources</p>
                    <p className="text-sm text-gray-500">Automatically sync weighbridge and sales data</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Export predictions</p>
                    <p className="text-sm text-gray-500">Allow exporting ML prediction results</p>
                  </div>
                  <input type="checkbox" defaultChecked className="h-4 w-4 text-blue-600" />
                </div>
              </div>
            </div>

            <div className="flex justify-end">
              <Button variant="primary">
                Save Preferences
              </Button>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};

export default Profile;