import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { useSelector } from 'react-redux';
import {
  HomeIcon,
  ChartBarIcon,
  CloudArrowUpIcon,
  DocumentTextIcon,
  ChatBubbleLeftRightIcon,
  CpuChipIcon,
  BeakerIcon,
  CalculatorIcon,
  ExclamationTriangleIcon,
  UsersIcon,
  CogIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  UserGroupIcon,
} from '@heroicons/react/24/outline';
// import { authService } from '../../services';

const Sidebar = ({ open, collapsed, onToggle, onCollapse }) => {
  const location = useLocation();
  const { user } = useSelector((state) => state.auth);

  const navigation = [
    {
      name: 'Dashboard',
      href: '/dashboard',
      icon: HomeIcon,
      roles: ['admin', 'manager', 'analyst', 'operator'],
    },
    {
      name: 'Analytics',
      href: '/analytics',
      icon: ChartBarIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Reports',
      href: '/reports',
      icon: DocumentTextIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Project Prediction',
      href: '/project-prediction',
      icon: CalculatorIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Churn Prediction',
      href: '/churn-prediction',
      icon: UserGroupIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Sales Forecast',
      href: '/sales-forecast',
      icon: ChartBarIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'What-If Scenario',
      href: '/what-if-scenario',
      icon: BeakerIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Data Ingestion',
      href: '/data-ingestion',
      icon: CloudArrowUpIcon,
      roles: ['admin', 'manager', 'operator'],
    },
    {
      name: 'ML Models',
      href: '/ml-models',
      icon: CpuChipIcon,
      roles: ['admin', 'manager', 'analyst'],
    },
    {
      name: 'Alerts',
      href: '/alerts',
      icon: ExclamationTriangleIcon,
      roles: ['admin', 'manager', 'analyst', 'operator'],
    },
    {
      name: 'Chat Assistant',
      href: '/chat',
      icon: ChatBubbleLeftRightIcon,
      roles: ['admin', 'manager', 'analyst', 'operator'],
    },
    {
      name: 'User Management',
      href: '/users',
      icon: UsersIcon,
      roles: ['admin'],
    },
    {
      name: 'Settings',
      href: '/settings',
      icon: CogIcon,
      roles: ['admin', 'manager'],
    },
  ];

  // Temporarily show all navigation items for testing
  const filteredNavigation = navigation;

  const isActive = (href) => {
    return location.pathname === href || location.pathname.startsWith(href + '/');
  };

  return (
    <>
      {/* Desktop Sidebar */}
      <div className={`hidden lg:flex lg:flex-col lg:fixed lg:inset-y-0 transition-all duration-300 ${
        collapsed ? 'lg:w-16' : 'lg:w-64'
      }`}>
        <div className="flex flex-col flex-grow bg-white border-r border-gray-200 shadow-sm">
          {/* Logo */}
          <div className="flex items-center justify-between h-16 px-4 border-b border-gray-200">
            {!collapsed && (
              <div className="flex items-center">
                <img
                  className="h-8 w-auto"
                  src="/logo.svg"
                  alt="Menilinks BI"
                />
                <span className="ml-2 text-xl font-bold text-gray-900">
                  Menilinks BI
                </span>
              </div>
            )}
            <button
              onClick={onCollapse}
              className="p-1 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100"
            >
              {collapsed ? (
                <ChevronRightIcon className="h-5 w-5" />
              ) : (
                <ChevronLeftIcon className="h-5 w-5" />
              )}
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-2 py-4 space-y-1 overflow-y-auto">
            {filteredNavigation.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={({ isActive }) =>
                    `group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                      isActive
                        ? 'bg-primary-100 text-primary-700 border-r-2 border-primary-500'
                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                    }`
                  }
                  title={collapsed ? item.name : ''}
                >
                  <Icon
                    className={`flex-shrink-0 h-5 w-5 ${
                      isActive(item.href)
                        ? 'text-primary-500'
                        : 'text-gray-400 group-hover:text-gray-500'
                    }`}
                  />
                  {!collapsed && (
                    <span className="ml-3">{item.name}</span>
                  )}
                </NavLink>
              );
            })}
          </nav>

          {/* User info */}
          {!collapsed && user && (
            <div className="flex-shrink-0 border-t border-gray-200 p-4">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <div className="h-8 w-8 rounded-full bg-primary-500 flex items-center justify-center">
                    <span className="text-sm font-medium text-white">
                      {user.firstName?.[0]}{user.lastName?.[0]}
                    </span>
                  </div>
                </div>
                <div className="ml-3">
                  <p className="text-sm font-medium text-gray-700">
                    {user.firstName} {user.lastName}
                  </p>
                  <p className="text-xs text-gray-500">
                    {user.roles?.[0] || 'User'}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Mobile Sidebar */}
      <div className={`lg:hidden fixed inset-y-0 left-0 z-50 w-64 transform transition-transform ${
        open ? 'translate-x-0' : '-translate-x-full'
      }`}>
        <div className="flex flex-col h-full bg-white border-r border-gray-200 shadow-lg">
          {/* Logo */}
          <div className="flex items-center justify-between h-16 px-4 border-b border-gray-200">
            <div className="flex items-center">
              <img
                className="h-8 w-auto"
                src="/logo.svg"
                alt="Menilinks BI"
              />
              <span className="ml-2 text-xl font-bold text-gray-900">
                Menilinks BI
              </span>
            </div>
            <button
              onClick={onToggle}
              className="p-1 rounded-md text-gray-400 hover:text-gray-500 hover:bg-gray-100"
            >
              <ChevronLeftIcon className="h-5 w-5" />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-2 py-4 space-y-1 overflow-y-auto">
            {filteredNavigation.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.name}
                  to={item.href}
                  className={({ isActive }) =>
                    `group flex items-center px-2 py-2 text-sm font-medium rounded-md transition-colors ${
                      isActive
                        ? 'bg-primary-100 text-primary-700 border-r-2 border-primary-500'
                        : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
                    }`
                  }
                  onClick={onToggle}
                >
                  <Icon
                    className={`flex-shrink-0 h-5 w-5 mr-3 ${
                      isActive(item.href)
                        ? 'text-primary-500'
                        : 'text-gray-400 group-hover:text-gray-500'
                    }`}
                  />
                  {item.name}
                </NavLink>
              );
            })}
          </nav>

          {/* User info */}
          {user && (
            <div className="flex-shrink-0 border-t border-gray-200 p-4">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <div className="h-8 w-8 rounded-full bg-primary-500 flex items-center justify-center">
                    <span className="text-sm font-medium text-white">
                      {user.firstName?.[0]}{user.lastName?.[0]}
                    </span>
                  </div>
                </div>
                <div className="ml-3">
                  <p className="text-sm font-medium text-gray-700">
                    {user.firstName} {user.lastName}
                  </p>
                  <p className="text-xs text-gray-500">
                    {user.roles?.[0] || 'User'}
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
};

export default Sidebar;