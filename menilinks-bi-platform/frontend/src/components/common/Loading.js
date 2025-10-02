import React from 'react';
import { classNames } from '../../utils/helpers';

const Loading = ({
  size = 'md',
  variant = 'spinner',
  text,
  fullScreen = false,
  overlay = false,
  className = '',
}) => {
  const sizes = {
    xs: 'h-4 w-4',
    sm: 'h-6 w-6',
    md: 'h-8 w-8',
    lg: 'h-12 w-12',
    xl: 'h-16 w-16',
  };

  const Spinner = () => (
    <svg
      className={classNames(
        'animate-spin text-primary-600',
        sizes[size]
      )}
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle
        className="opacity-25"
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="4"
      />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
      />
    </svg>
  );

  const Dots = () => (
    <div className="flex space-x-1">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className={classNames(
            'bg-primary-600 rounded-full animate-pulse',
            size === 'xs' && 'h-1 w-1',
            size === 'sm' && 'h-1.5 w-1.5',
            size === 'md' && 'h-2 w-2',
            size === 'lg' && 'h-3 w-3',
            size === 'xl' && 'h-4 w-4'
          )}
          style={{
            animationDelay: `${i * 0.2}s`,
            animationDuration: '1.4s',
          }}
        />
      ))}
    </div>
  );

  const Pulse = () => (
    <div
      className={classNames(
        'bg-primary-600 rounded-full animate-pulse',
        sizes[size]
      )}
    />
  );

  const Bars = () => (
    <div className="flex items-end space-x-1">
      {[0, 1, 2, 3].map((i) => (
        <div
          key={i}
          className={classNames(
            'bg-primary-600 animate-pulse',
            size === 'xs' && 'w-1',
            size === 'sm' && 'w-1.5',
            size === 'md' && 'w-2',
            size === 'lg' && 'w-3',
            size === 'xl' && 'w-4'
          )}
          style={{
            height: `${20 + i * 10}px`,
            animationDelay: `${i * 0.1}s`,
            animationDuration: '1s',
          }}
        />
      ))}
    </div>
  );

  const renderLoader = () => {
    switch (variant) {
      case 'dots':
        return <Dots />;
      case 'pulse':
        return <Pulse />;
      case 'bars':
        return <Bars />;
      default:
        return <Spinner />;
    }
  };

  const content = (
    <div className={classNames(
      'flex flex-col items-center justify-center',
      className
    )}>
      {renderLoader()}
      {text && (
        <p className={classNames(
          'mt-2 text-gray-600',
          size === 'xs' && 'text-xs',
          size === 'sm' && 'text-sm',
          size === 'md' && 'text-sm',
          size === 'lg' && 'text-base',
          size === 'xl' && 'text-lg'
        )}>
          {text}
        </p>
      )}
    </div>
  );

  if (fullScreen) {
    return (
      <div className="fixed inset-0 z-50 flex items-center justify-center bg-white">
        {content}
      </div>
    );
  }

  if (overlay) {
    return (
      <div className="absolute inset-0 z-10 flex items-center justify-center bg-white bg-opacity-75">
        {content}
      </div>
    );
  }

  return content;
};

// Skeleton Loading Component
export const Skeleton = ({
  width = 'full',
  height = '4',
  rounded = 'md',
  className = '',
  lines = 1,
}) => {
  const widths = {
    full: 'w-full',
    '3/4': 'w-3/4',
    '1/2': 'w-1/2',
    '1/3': 'w-1/3',
    '1/4': 'w-1/4',
  };

  const heights = {
    '2': 'h-2',
    '3': 'h-3',
    '4': 'h-4',
    '5': 'h-5',
    '6': 'h-6',
    '8': 'h-8',
    '10': 'h-10',
    '12': 'h-12',
  };

  const roundeds = {
    none: '',
    sm: 'rounded-sm',
    md: 'rounded-md',
    lg: 'rounded-lg',
    full: 'rounded-full',
  };

  if (lines > 1) {
    return (
      <div className={classNames('space-y-2', className)}>
        {Array.from({ length: lines }).map((_, index) => (
          <div
            key={index}
            className={classNames(
              'bg-gray-200 animate-pulse',
              index === lines - 1 ? widths['3/4'] : widths[width],
              heights[height],
              roundeds[rounded]
            )}
          />
        ))}
      </div>
    );
  }

  return (
    <div
      className={classNames(
        'bg-gray-200 animate-pulse',
        widths[width],
        heights[height],
        roundeds[rounded],
        className
      )}
    />
  );
};

export default Loading;