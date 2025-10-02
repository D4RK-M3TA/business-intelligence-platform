import React, { useState } from 'react';
import { classNames } from '../../utils/helpers';
import {
  ChevronUpIcon,
  ChevronDownIcon,
  ChevronUpDownIcon,
} from '@heroicons/react/24/outline';
import Button from './Button';
import Loading from './Loading';

const Table = ({
  columns,
  data,
  loading = false,
  sortable = true,
  selectable = false,
  onRowSelect,
  selectedRows = [],
  onSort,
  sortConfig,
  pagination,
  onPageChange,
  onPageSizeChange,
  className = '',
  size = 'md',
  striped = false,
  hoverable = true,
  bordered = true,
  emptyMessage = 'No data available',
  actions,
}) => {
  const [internalSortConfig, setInternalSortConfig] = useState({
    key: null,
    direction: 'asc',
  });

  const currentSortConfig = sortConfig || internalSortConfig;

  const sizes = {
    sm: 'text-xs',
    md: 'text-sm',
    lg: 'text-base',
  };

  const paddings = {
    sm: 'px-3 py-2',
    md: 'px-4 py-3',
    lg: 'px-6 py-4',
  };

  const handleSort = (key) => {
    if (!sortable) return;

    const direction = 
      currentSortConfig.key === key && currentSortConfig.direction === 'asc'
        ? 'desc'
        : 'asc';

    const newSortConfig = { key, direction };

    if (onSort) {
      onSort(newSortConfig);
    } else {
      setInternalSortConfig(newSortConfig);
    }
  };

  const handleSelectAll = (checked) => {
    if (onRowSelect) {
      const newSelectedRows = checked ? data.map((_, index) => index) : [];
      onRowSelect(newSelectedRows);
    }
  };

  const handleRowSelect = (index, checked) => {
    if (onRowSelect) {
      const newSelectedRows = checked
        ? [...selectedRows, index]
        : selectedRows.filter(i => i !== index);
      onRowSelect(newSelectedRows);
    }
  };

  const getSortIcon = (columnKey) => {
    if (currentSortConfig.key !== columnKey) {
      return <ChevronUpDownIcon className="h-4 w-4" />;
    }
    return currentSortConfig.direction === 'asc'
      ? <ChevronUpIcon className="h-4 w-4" />
      : <ChevronDownIcon className="h-4 w-4" />;
  };

  const renderCell = (column, row, rowIndex) => {
    if (column.render) {
      return column.render(row[column.key], row, rowIndex);
    }
    return row[column.key];
  };

  if (loading) {
    return (
      <div className="relative">
        <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 md:rounded-lg">
          <table className="min-w-full divide-y divide-gray-300">
            <thead className="bg-gray-50">
              <tr>
                {columns.map((column) => (
                  <th
                    key={column.key}
                    className={classNames(
                      'text-left font-semibold text-gray-900',
                      paddings[size],
                      sizes[size]
                    )}
                  >
                    {column.title}
                  </th>
                ))}
              </tr>
            </thead>
          </table>
        </div>
        <div className="py-12">
          <Loading text="Loading data..." />
        </div>
      </div>
    );
  }

  return (
    <div className={classNames('flex flex-col', className)}>
      <div className="overflow-hidden shadow ring-1 ring-black ring-opacity-5 md:rounded-lg">
        <table className="min-w-full divide-y divide-gray-300">
          <thead className="bg-gray-50">
            <tr>
              {selectable && (
                <th className={classNames('relative', paddings[size])}>
                  <input
                    type="checkbox"
                    className="absolute left-4 top-1/2 -mt-2 h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                    checked={selectedRows.length === data.length && data.length > 0}
                    onChange={(e) => handleSelectAll(e.target.checked)}
                  />
                </th>
              )}
              {columns.map((column) => (
                <th
                  key={column.key}
                  className={classNames(
                    'text-left font-semibold text-gray-900',
                    paddings[size],
                    sizes[size],
                    column.sortable !== false && sortable && 'cursor-pointer hover:bg-gray-100'
                  )}
                  onClick={() => column.sortable !== false && handleSort(column.key)}
                >
                  <div className="flex items-center space-x-1">
                    <span>{column.title}</span>
                    {column.sortable !== false && sortable && (
                      <span className="text-gray-400">
                        {getSortIcon(column.key)}
                      </span>
                    )}
                  </div>
                </th>
              ))}
              {actions && (
                <th className={classNames('text-right', paddings[size], sizes[size])}>
                  Actions
                </th>
              )}
            </tr>
          </thead>
          <tbody className={classNames(
            'divide-y divide-gray-200 bg-white',
            striped && 'divide-y-0'
          )}>
            {data.length === 0 ? (
              <tr>
                <td
                  colSpan={columns.length + (selectable ? 1 : 0) + (actions ? 1 : 0)}
                  className="py-12 text-center text-gray-500"
                >
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              data.map((row, rowIndex) => (
                <tr
                  key={rowIndex}
                  className={classNames(
                    striped && rowIndex % 2 === 0 && 'bg-gray-50',
                    hoverable && 'hover:bg-gray-50',
                    bordered && 'border-b border-gray-200'
                  )}
                >
                  {selectable && (
                    <td className={classNames('relative', paddings[size])}>
                      <input
                        type="checkbox"
                        className="absolute left-4 top-1/2 -mt-2 h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                        checked={selectedRows.includes(rowIndex)}
                        onChange={(e) => handleRowSelect(rowIndex, e.target.checked)}
                      />
                    </td>
                  )}
                  {columns.map((column) => (
                    <td
                      key={column.key}
                      className={classNames(
                        'text-gray-900',
                        paddings[size],
                        sizes[size],
                        column.className
                      )}
                    >
                      {renderCell(column, row, rowIndex)}
                    </td>
                  ))}
                  {actions && (
                    <td className={classNames('text-right', paddings[size])}>
                      <div className="flex justify-end space-x-2">
                        {actions(row, rowIndex)}
                      </div>
                    </td>
                  )}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      {pagination && (
        <div className="flex items-center justify-between border-t border-gray-200 bg-white px-4 py-3 sm:px-6">
          <div className="flex flex-1 justify-between sm:hidden">
            <Button
              variant="outline"
              size="sm"
              disabled={pagination.currentPage === 1}
              onClick={() => onPageChange(pagination.currentPage - 1)}
            >
              Previous
            </Button>
            <Button
              variant="outline"
              size="sm"
              disabled={pagination.currentPage === pagination.totalPages}
              onClick={() => onPageChange(pagination.currentPage + 1)}
            >
              Next
            </Button>
          </div>
          <div className="hidden sm:flex sm:flex-1 sm:items-center sm:justify-between">
            <div>
              <p className="text-sm text-gray-700">
                Showing{' '}
                <span className="font-medium">
                  {(pagination.currentPage - 1) * pagination.pageSize + 1}
                </span>{' '}
                to{' '}
                <span className="font-medium">
                  {Math.min(pagination.currentPage * pagination.pageSize, pagination.totalItems)}
                </span>{' '}
                of{' '}
                <span className="font-medium">{pagination.totalItems}</span> results
              </p>
            </div>
            <div className="flex items-center space-x-2">
              <select
                value={pagination.pageSize}
                onChange={(e) => onPageSizeChange(Number(e.target.value))}
                className="rounded-md border-gray-300 text-sm focus:border-primary-500 focus:ring-primary-500"
              >
                {[10, 25, 50, 100].map(size => (
                  <option key={size} value={size}>{size} per page</option>
                ))}
              </select>
              <nav className="isolate inline-flex -space-x-px rounded-md shadow-sm">
                <Button
                  variant="outline"
                  size="sm"
                  disabled={pagination.currentPage === 1}
                  onClick={() => onPageChange(pagination.currentPage - 1)}
                  className="rounded-l-md"
                >
                  Previous
                </Button>
                {Array.from({ length: Math.min(5, pagination.totalPages) }, (_, i) => {
                  const page = i + 1;
                  return (
                    <Button
                      key={page}
                      variant={pagination.currentPage === page ? 'primary' : 'outline'}
                      size="sm"
                      onClick={() => onPageChange(page)}
                      className="rounded-none"
                    >
                      {page}
                    </Button>
                  );
                })}
                <Button
                  variant="outline"
                  size="sm"
                  disabled={pagination.currentPage === pagination.totalPages}
                  onClick={() => onPageChange(pagination.currentPage + 1)}
                  className="rounded-r-md"
                >
                  Next
                </Button>
              </nav>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Table;