import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button, Loading, Table, Modal } from '../components/common';
import {
  CloudArrowUpIcon,
  DocumentIcon,
  TableCellsIcon,
  ServerIcon,
  PlayIcon,
  PauseIcon,
  StopIcon,
  EyeIcon,
  TrashIcon,
  ArrowPathIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon
} from '@heroicons/react/24/outline';

const DataIngestion = () => {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('upload');
  const [loading, setLoading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [showPreviewModal, setShowPreviewModal] = useState(false);
  const [previewData, setPreviewData] = useState(null);

  const tabs = [
    { id: 'upload', label: 'File Upload', icon: CloudArrowUpIcon },
    { id: 'database', label: 'Database Connection', icon: ServerIcon },
    { id: 'api', label: 'API Integration', icon: TableCellsIcon },
    { id: 'history', label: 'Import History', icon: DocumentIcon }
  ];

  // Sample data sources
  const dataSources = [
    {
      id: 1,
      name: 'Project Database',
      type: 'PostgreSQL',
      status: 'connected',
      lastSync: '2024-01-15 10:30:00',
      records: 15420
    },
    {
      id: 2,
      name: 'Financial API',
      type: 'REST API',
      status: 'connected',
      lastSync: '2024-01-15 09:15:00',
      records: 8750
    },
    {
      id: 3,
      name: 'HR System',
      type: 'MySQL',
      status: 'error',
      lastSync: '2024-01-14 16:45:00',
      records: 0
    }
  ];

  // Sample import history
  const importHistory = [
    {
      id: 1,
      filename: 'project_data_2024.csv',
      type: 'CSV',
      size: '2.5 MB',
      status: 'completed',
      records: 1250,
      importedAt: '2024-01-15 14:30:00',
      importedBy: 'John Doe'
    },
    {
      id: 2,
      filename: 'financial_report.xlsx',
      type: 'Excel',
      size: '5.8 MB',
      status: 'completed',
      records: 3420,
      importedAt: '2024-01-15 11:20:00',
      importedBy: 'Jane Smith'
    },
    {
      id: 3,
      filename: 'employee_data.json',
      type: 'JSON',
      size: '1.2 MB',
      status: 'failed',
      records: 0,
      importedAt: '2024-01-15 09:45:00',
      importedBy: 'Mike Johnson',
      error: 'Invalid JSON format'
    },
    {
      id: 4,
      filename: 'sales_data.csv',
      type: 'CSV',
      size: '8.3 MB',
      status: 'processing',
      records: 0,
      importedAt: '2024-01-15 15:10:00',
      importedBy: 'Sarah Wilson'
    }
  ];

  const historyColumns = [
    { key: 'filename', label: 'File Name', sortable: true },
    { key: 'type', label: 'Type', sortable: true },
    { key: 'size', label: 'Size', sortable: true },
    { 
      key: 'status', 
      label: 'Status', 
      sortable: true,
      render: (value) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value === 'completed' ? 'bg-green-100 text-green-800' :
          value === 'failed' ? 'bg-red-100 text-red-800' :
          value === 'processing' ? 'bg-yellow-100 text-yellow-800' :
          'bg-gray-100 text-gray-800'
        }`}>
          {value === 'completed' && <CheckCircleIcon className="w-3 h-3 mr-1" />}
          {value === 'failed' && <ExclamationTriangleIcon className="w-3 h-3 mr-1" />}
          {value === 'processing' && <ClockIcon className="w-3 h-3 mr-1" />}
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      )
    },
    { key: 'records', label: 'Records', sortable: true },
    { key: 'importedAt', label: 'Imported At', sortable: true },
    { key: 'importedBy', label: 'Imported By', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handlePreview(row)}
          >
            Preview
          </Button>
          {row.status === 'failed' && (
            <Button
              variant="ghost"
              size="sm"
              icon={ArrowPathIcon}
              onClick={() => handleRetry(row)}
            >
              Retry
            </Button>
          )}
          <Button
            variant="ghost"
            size="sm"
            icon={TrashIcon}
            onClick={() => handleDelete(row)}
            className="text-red-600 hover:text-red-700"
          >
            Delete
          </Button>
        </div>
      )
    }
  ];

  const handleFileSelect = (event) => {
    const files = Array.from(event.target.files);
    setSelectedFiles(files);
  };

  const handleUpload = async () => {
    if (selectedFiles.length === 0) {
      toast.error('Please select files to upload');
      return;
    }

    setLoading(true);
    setUploadProgress(0);

    // Simulate upload progress
    const interval = setInterval(() => {
      setUploadProgress(prev => {
        if (prev >= 100) {
          clearInterval(interval);
          setLoading(false);
          toast.success('Files uploaded successfully');
          setSelectedFiles([]);
          return 100;
        }
        return prev + 10;
      });
    }, 200);
  };

  const handlePreview = (row) => {
    // Simulate preview data
    setPreviewData({
      filename: row.filename,
      columns: ['ID', 'Name', 'Date', 'Amount', 'Status'],
      rows: [
        ['1', 'Project Alpha', '2024-01-15', '$50,000', 'Active'],
        ['2', 'Project Beta', '2024-01-14', '$75,000', 'Completed'],
        ['3', 'Project Gamma', '2024-01-13', '$30,000', 'Pending']
      ]
    });
    setShowPreviewModal(true);
  };

  const handleRetry = (row) => {
    toast.success(`Retrying import for ${row.filename}`);
  };

  const handleDelete = (row) => {
    toast.success(`Deleted ${row.filename}`);
  };

  const handleDatabaseSync = (source) => {
    toast.success(`Syncing ${source.name}...`);
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'connected':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />;
      case 'error':
        return <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />;
      default:
        return <ClockIcon className="h-5 w-5 text-yellow-500" />;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Data Ingestion</h1>
          <p className="mt-1 text-sm text-gray-500">
            Import and manage your data sources
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <tab.icon className="h-5 w-5 mr-2" />
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'upload' && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Upload Files</h3>
          
          {/* File Upload Area */}
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
            <CloudArrowUpIcon className="mx-auto h-12 w-12 text-gray-400" />
            <div className="mt-4">
              <label htmlFor="file-upload" className="cursor-pointer">
                <span className="mt-2 block text-sm font-medium text-gray-900">
                  Drop files here or click to upload
                </span>
                <span className="mt-1 block text-xs text-gray-500">
                  Supports CSV, Excel, JSON files up to 50MB
                </span>
                <input
                  id="file-upload"
                  name="file-upload"
                  type="file"
                  multiple
                  accept=".csv,.xlsx,.xls,.json"
                  className="sr-only"
                  onChange={handleFileSelect}
                />
              </label>
            </div>
          </div>

          {/* Selected Files */}
          {selectedFiles.length > 0 && (
            <div className="mt-6">
              <h4 className="text-sm font-medium text-gray-900 mb-3">Selected Files</h4>
              <div className="space-y-2">
                {selectedFiles.map((file, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center">
                      <DocumentIcon className="h-5 w-5 text-gray-400 mr-3" />
                      <div>
                        <p className="text-sm font-medium text-gray-900">{file.name}</p>
                        <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      icon={TrashIcon}
                      onClick={() => setSelectedFiles(files => files.filter((_, i) => i !== index))}
                    />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Upload Progress */}
          {loading && (
            <div className="mt-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-700">Uploading...</span>
                <span className="text-sm text-gray-500">{uploadProgress}%</span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
            </div>
          )}

          {/* Upload Button */}
          <div className="mt-6 flex justify-end">
            <Button
              variant="primary"
              onClick={handleUpload}
              loading={loading}
              disabled={selectedFiles.length === 0 || loading}
            >
              Upload Files
            </Button>
          </div>
        </Card>
      )}

      {activeTab === 'database' && (
        <Card className="p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Database Connections</h3>
          
          <div className="space-y-4">
            {dataSources.map((source) => (
              <div key={source.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center space-x-4">
                  {getStatusIcon(source.status)}
                  <div>
                    <h4 className="text-sm font-medium text-gray-900">{source.name}</h4>
                    <p className="text-xs text-gray-500">{source.type}</p>
                  </div>
                </div>
                
                <div className="flex items-center space-x-4">
                  <div className="text-right">
                    <p className="text-sm text-gray-900">{source.records.toLocaleString()} records</p>
                    <p className="text-xs text-gray-500">Last sync: {source.lastSync}</p>
                  </div>
                  
                  <div className="flex space-x-2">
                    <Button
                      variant="outline"
                      size="sm"
                      icon={ArrowPathIcon}
                      onClick={() => handleDatabaseSync(source)}
                      disabled={source.status === 'error'}
                    >
                      Sync
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      icon={EyeIcon}
                    >
                      View
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-6 flex justify-end">
            <Button variant="primary" icon={ServerIcon}>
              Add Connection
            </Button>
          </div>
        </Card>
      )}

      {activeTab === 'api' && (
        <Card className="p-6">
          <div className="text-center py-12">
            <TableCellsIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">API Integration</h3>
            <p className="mt-1 text-sm text-gray-500">
              API integration features coming soon
            </p>
            <div className="mt-6">
              <Button variant="primary">
                Configure API
              </Button>
            </div>
          </div>
        </Card>
      )}

      {activeTab === 'history' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Import History</h3>
            <p className="text-sm text-gray-500">View and manage your data import history</p>
          </div>
          
          <Table
            columns={historyColumns}
            data={importHistory}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {/* Preview Modal */}
      <Modal
        isOpen={showPreviewModal}
        onClose={() => setShowPreviewModal(false)}
        title={`Preview: ${previewData?.filename}`}
        size="lg"
      >
        {previewData && (
          <div className="space-y-4">
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    {previewData.columns.map((column, index) => (
                      <th
                        key={index}
                        className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {previewData.rows.map((row, rowIndex) => (
                    <tr key={rowIndex}>
                      {row.map((cell, cellIndex) => (
                        <td
                          key={cellIndex}
                          className="px-6 py-4 whitespace-nowrap text-sm text-gray-900"
                        >
                          {cell}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-sm text-gray-500">
              Showing first 3 rows of data. Full import will process all records.
            </p>
          </div>
        )}
      </Modal>
    </div>
  );
};

export default DataIngestion;