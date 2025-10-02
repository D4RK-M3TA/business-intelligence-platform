import React from 'react';
import { Card } from '../common';
import {
  ArrowTrendingUpIcon,
  ArrowTrendingDownIcon,
  MinusIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  InformationCircleIcon,
} from '@heroicons/react/24/outline';
import { classNames } from '../../utils/helpers';

const KPICard = ({ kpi }) => {
  const {
    title,
    value,
    target,
    unit,
    change,
    changeType,
    trend,
    status,
    description,
    lastUpdated,
    threshold,
  } = kpi;

  const getStatusIcon = () => {
    switch (status) {
      case 'good':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />;
      case 'warning':
        return <ExclamationTriangleIcon className="h-5 w-5 text-yellow-500" />;
      case 'critical':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />;
      default:
        return <InformationCircleIcon className="h-5 w-5 text-blue-500" />;
    }
  };

  const getChangeIcon = () => {
    switch (changeType) {
      case 'positive':
        return <ArrowTrendingUpIcon className="h-4 w-4 text-green-500" />;
      case 'negative':
        return <ArrowTrendingDownIcon className="h-4 w-4 text-red-500" />;
      default:
        return <MinusIcon className="h-4 w-4 text-gray-500" />;
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'good':
        return 'bg-green-50 border-green-200';
      case 'warning':
        return 'bg-yellow-50 border-yellow-200';
      case 'critical':
        return 'bg-red-50 border-red-200';
      default:
        return 'bg-blue-50 border-blue-200';
    }
  };

  const formatValue = (val) => {
    if (typeof val === 'number') {
      return val.toLocaleString();
    }
    return val;
  };

  const calculateProgress = () => {
    if (!target || !value) return 0;
    const numValue = typeof value === 'number' ? value : parseFloat(value);
    const numTarget = typeof target === 'number' ? target : parseFloat(target);
    return Math.min((numValue / numTarget) * 100, 100);
  };

  const progress = calculateProgress();

  return (
    <Card className={classNames('border-l-4', getStatusColor())}>
      <div className="space-y-4">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            {getStatusIcon()}
            <h3 className="text-sm font-medium text-gray-900">{title}</h3>
          </div>
          {lastUpdated && (
            <span className="text-xs text-gray-500">
              Updated {lastUpdated}
            </span>
          )}
        </div>

        {/* Value and Change */}
        <div className="flex items-baseline justify-between">
          <div>
            <p className="text-2xl font-semibold text-gray-900">
              {formatValue(value)}
              {unit && <span className="text-sm text-gray-500 ml-1">{unit}</span>}
            </p>
            {target && (
              <p className="text-sm text-gray-500">
                Target: {formatValue(target)}{unit}
              </p>
            )}
          </div>
          {change && (
            <div className="flex items-center space-x-1">
              {getChangeIcon()}
              <span className={classNames(
                'text-sm font-medium',
                changeType === 'positive' && 'text-green-600',
                changeType === 'negative' && 'text-red-600',
                changeType === 'neutral' && 'text-gray-600'
              )}>
                {change}
              </span>
            </div>
          )}
        </div>

        {/* Progress Bar */}
        {target && (
          <div className="space-y-1">
            <div className="flex justify-between text-xs text-gray-500">
              <span>Progress</span>
              <span>{progress.toFixed(1)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div
                className={classNames(
                  'h-2 rounded-full transition-all duration-300',
                  progress >= 100 ? 'bg-green-500' :
                  progress >= 80 ? 'bg-blue-500' :
                  progress >= 60 ? 'bg-yellow-500' : 'bg-red-500'
                )}
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Trend Indicator */}
        {trend && trend.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs text-gray-500">7-day trend</p>
            <div className="flex items-end space-x-1 h-8">
              {trend.map((point, index) => (
                <div
                  key={index}
                  className="bg-primary-200 rounded-sm flex-1"
                  style={{
                    height: `${(point / Math.max(...trend)) * 100}%`,
                    minHeight: '2px',
                  }}
                />
              ))}
            </div>
          </div>
        )}

        {/* Description */}
        {description && (
          <p className="text-xs text-gray-600">{description}</p>
        )}

        {/* Threshold Warning */}
        {threshold && (
          <div className={classNames(
            'p-2 rounded-md text-xs',
            status === 'critical' && 'bg-red-100 text-red-800',
            status === 'warning' && 'bg-yellow-100 text-yellow-800',
            status === 'good' && 'bg-green-100 text-green-800'
          )}>
            {status === 'critical' && `Critical: Below ${threshold.critical}`}
            {status === 'warning' && `Warning: Below ${threshold.warning}`}
            {status === 'good' && 'Performance within acceptable range'}
          </div>
        )}
      </div>
    </Card>
  );
};

export default KPICard;