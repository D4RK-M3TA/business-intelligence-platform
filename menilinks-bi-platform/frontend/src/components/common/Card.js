import React from 'react';
import { classNames } from '../../utils/helpers';

const Card = ({
  children,
  title,
  subtitle,
  headerActions,
  footer,
  padding = 'md',
  shadow = 'md',
  border = true,
  rounded = 'md',
  className = '',
  headerClassName = '',
  bodyClassName = '',
  footerClassName = '',
  onClick,
  hoverable = false,
}) => {
  const paddings = {
    none: '',
    sm: 'p-3',
    md: 'p-4',
    lg: 'p-6',
    xl: 'p-8',
  };

  const shadows = {
    none: '',
    sm: 'shadow-sm',
    md: 'shadow',
    lg: 'shadow-lg',
    xl: 'shadow-xl',
  };

  const roundeds = {
    none: '',
    sm: 'rounded-sm',
    md: 'rounded-md',
    lg: 'rounded-lg',
    xl: 'rounded-xl',
  };

  const cardClasses = classNames(
    'bg-white',
    border && 'border border-gray-200',
    shadows[shadow],
    roundeds[rounded],
    hoverable && 'hover:shadow-lg transition-shadow duration-200',
    onClick && 'cursor-pointer',
    className
  );

  const CardContent = () => (
    <>
      {/* Header */}
      {(title || subtitle || headerActions) && (
        <div className={classNames(
          'border-b border-gray-200 pb-4 mb-4',
          paddings[padding],
          'pb-4',
          headerClassName
        )}>
          <div className="flex items-center justify-between">
            <div>
              {title && (
                <h3 className="text-lg font-medium text-gray-900">
                  {title}
                </h3>
              )}
              {subtitle && (
                <p className="mt-1 text-sm text-gray-500">
                  {subtitle}
                </p>
              )}
            </div>
            {headerActions && (
              <div className="flex items-center space-x-2">
                {headerActions}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Body */}
      <div className={classNames(
        !title && !subtitle && !headerActions && paddings[padding],
        title || subtitle || headerActions ? 'px-4 md:px-6' : '',
        bodyClassName
      )}>
        {children}
      </div>

      {/* Footer */}
      {footer && (
        <div className={classNames(
          'border-t border-gray-200 pt-4 mt-4',
          paddings[padding],
          'pt-4',
          footerClassName
        )}>
          {footer}
        </div>
      )}
    </>
  );

  if (onClick) {
    return (
      <div className={cardClasses} onClick={onClick}>
        <CardContent />
      </div>
    );
  }

  return (
    <div className={cardClasses}>
      <CardContent />
    </div>
  );
};

// Stat Card Component
export const StatCard = ({
  title,
  value,
  change,
  changeType = 'neutral',
  icon,
  trend,
  className = '',
}) => {
  const changeColors = {
    positive: 'text-green-600',
    negative: 'text-red-600',
    neutral: 'text-gray-600',
  };

  const IconComponent = icon;

  return (
    <Card className={classNames('p-6', className)}>
      <div className="flex items-center">
        <div className="flex-1">
          <p className="text-sm font-medium text-gray-600 truncate">
            {title}
          </p>
          <p className="text-2xl font-semibold text-gray-900">
            {value}
          </p>
          {change && (
            <p className={classNames(
              'text-sm font-medium',
              changeColors[changeType]
            )}>
              {change}
            </p>
          )}
        </div>
        {icon && (
          <div className="flex-shrink-0">
            <IconComponent className="h-8 w-8 text-gray-400" />
          </div>
        )}
      </div>
      {trend && (
        <div className="mt-4">
          {trend}
        </div>
      )}
    </Card>
  );
};

export default Card;