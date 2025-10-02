import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { toast } from 'react-hot-toast';
import { Card, Button, Loading, Table, Modal } from '../components/common';
import Input from '../components/common/Input';
import {
  DocumentTextIcon,
  DocumentArrowDownIcon,
  CalendarIcon,
  ChartBarIcon,
  TableCellsIcon,
  EyeIcon,
  TrashIcon,
  ShareIcon,
  PlusIcon,
  FunnelIcon,
  MagnifyingGlassIcon,
  ClockIcon,
  CheckCircleIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

const Reports = () => {
  const dispatch = useDispatch();
  const { user } = useSelector((state) => state.auth);
  
  const [activeTab, setActiveTab] = useState('reports');
  const [loading, setLoading] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showScheduleModal, setShowScheduleModal] = useState(false);
  const [selectedReport, setSelectedReport] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterStatus, setFilterStatus] = useState('all');
  const [filterType, setFilterType] = useState('all');
  const [reportsData, setReportsData] = useState(null);
  const [summaryData, setSummaryData] = useState({
    totalReports: 0,
    completed: 0,
    scheduled: 0,
    downloads: 0
  });

  // Fetch ML reports data
  useEffect(() => {
    fetchReportsData();
  }, []);

  const fetchReportsData = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/reports/reports/', {
        headers: {
          'Authorization': `Token ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });
      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          setReportsData(data.data.reports);
          setSummaryData(data.data.summary);
          console.log('Real ML Reports data received:', data.data);
        } else {
          console.error('API returned error:', data.error);
          toast.error('Failed to load reports data');
        }
      } else {
        console.error('Failed to fetch reports data:', response.status);
        toast.error('Failed to load reports data');
      }
    } catch (error) {
      console.error('Error fetching reports data:', error);
      toast.error('Error loading reports data');
    } finally {
      setLoading(false);
    }
  };

  const generateReport = async (reportType) => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/v1/reports/reports/generate/', {
        method: 'POST',
        headers: {
          'Authorization': `Token ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ type: reportType })
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.success) {
          toast.success('Report generated successfully!');
          // Refresh the reports list
          fetchReportsData();
        } else {
          toast.error(data.error || 'Failed to generate report');
        }
      } else {
        toast.error('Failed to generate report');
      }
    } catch (error) {
      console.error('Error generating report:', error);
      toast.error('Error generating report');
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: 'reports', label: 'Reports', icon: DocumentTextIcon },
    { id: 'templates', label: 'Templates', icon: TableCellsIcon },
    { id: 'scheduled', label: 'Scheduled', icon: CalendarIcon },
    { id: 'analytics', label: 'Analytics', icon: ChartBarIcon }
  ];

  // Real reports data from API
  const reports = reportsData || [];

  // Mining/BI focused report templates
  const templates = [
    {
      id: 1,
      name: 'Chrome Ore Production Template',
      description: 'Standard template for chrome ore production and processing reports',
      category: 'Production',
      sections: ['Production Volume', 'Quality Metrics', 'Processing Efficiency', 'Cost Analysis'],
      usageCount: 25,
      lastUsed: '2024-01-15 14:30:00'
    },
    {
      id: 2,
      name: 'Sales Performance Template',
      description: 'Template for sales performance and revenue analysis',
      category: 'Sales',
      sections: ['Revenue Analysis', 'Customer Segments', 'Market Trends', 'Forecasting'],
      usageCount: 18,
      lastUsed: '2024-01-14 16:45:00'
    },
    {
      id: 3,
      name: 'Project Management Template',
      description: 'Mining project progress and resource allocation template',
      category: 'Operations',
      sections: ['Project Timeline', 'Resource Utilization', 'Budget Tracking', 'Risk Assessment'],
      usageCount: 32,
      lastUsed: '2024-01-13 10:20:00'
    },
    {
      id: 4,
      name: 'Equipment Maintenance Template',
      description: 'Equipment performance and maintenance scheduling template',
      category: 'Maintenance',
      sections: ['Equipment Status', 'Maintenance Schedule', 'Downtime Analysis', 'Cost Optimization'],
      usageCount: 15,
      lastUsed: '2024-01-12 09:15:00'
    }
  ];

  // Mining/BI focused scheduled reports
  const scheduledReports = [
    {
      id: 1,
      name: 'Daily Production Report',
      template: 'Chrome Ore Production Template',
      frequency: 'Daily',
      nextRun: '2024-01-22 06:00:00',
      recipients: ['production@menilinks.com', 'operations@menilinks.com'],
      status: 'active',
      lastRun: '2024-01-21 06:00:00'
    },
    {
      id: 2,
      name: 'Weekly Sales Analysis',
      template: 'Sales Performance Template',
      frequency: 'Weekly',
      nextRun: '2024-01-29 08:00:00',
      recipients: ['sales@menilinks.com', 'management@menilinks.com'],
      status: 'active',
      lastRun: '2024-01-22 08:00:00'
    },
    {
      id: 3,
      name: 'Monthly Equipment Maintenance',
      template: 'Equipment Maintenance Template',
      frequency: 'Monthly',
      nextRun: '2024-02-01 07:00:00',
      recipients: ['maintenance@menilinks.com'],
      status: 'active',
      lastRun: '2024-01-01 07:00:00'
    },
    {
      id: 4,
      name: 'Quarterly Project Review',
      template: 'Project Management Template',
      frequency: 'Quarterly',
      nextRun: '2024-04-01 09:00:00',
      recipients: ['projects@menilinks.com', 'executives@menilinks.com'],
      status: 'paused',
      lastRun: '2024-01-01 09:00:00'
    }
  ];

  const reportColumns = [
    { key: 'name', label: 'Report Name', sortable: true },
    { key: 'type', label: 'Type', sortable: true },
    { key: 'format', label: 'Format', sortable: true },
    { 
      key: 'status', 
      label: 'Status', 
      sortable: true,
      render: (value, row) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value === 'completed' ? 'bg-green-100 text-green-800' :
          value === 'generating' ? 'bg-yellow-100 text-yellow-800' :
          value === 'failed' ? 'bg-red-100 text-red-800' :
          'bg-gray-100 text-gray-800'
        }`}>
          {value === 'completed' && <CheckCircleIcon className="w-3 h-3 mr-1" />}
          {value === 'generating' && <ClockIcon className="w-3 h-3 mr-1" />}
          {value === 'failed' && <ExclamationTriangleIcon className="w-3 h-3 mr-1" />}
          {value.charAt(0).toUpperCase() + value.slice(1)}
          {value === 'failed' && row.error && (
            <span className="ml-1 text-xs">({row.error})</span>
          )}
        </span>
      )
    },
    { key: 'size', label: 'Size', sortable: true },
    { key: 'downloads', label: 'Downloads', sortable: true },
    { key: 'createdAt', label: 'Created', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewReport(row)}
          >
            View
          </Button>
          {row.status === 'completed' && (
            <div className="relative group">
              <Button
                variant="ghost"
                size="sm"
                icon={DocumentArrowDownIcon}
                className="relative"
              >
                Download
              </Button>
              <div className="absolute right-0 mt-2 w-32 bg-white rounded-md shadow-lg border border-gray-200 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-10">
                <div className="py-1">
                  <button
                    onClick={() => handleDownloadReport(row, 'csv')}
                    className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    Download CSV
                  </button>
                  <button
                    onClick={() => handleDownloadReport(row, 'pdf')}
                    className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    Download PDF
                  </button>
                </div>
              </div>
            </div>
          )}
          <Button
            variant="ghost"
            size="sm"
            icon={ShareIcon}
            onClick={() => handleShareReport(row)}
          >
            Share
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={TrashIcon}
            onClick={() => handleDeleteReport(row)}
            className="text-red-600 hover:text-red-700"
          >
            Delete
          </Button>
        </div>
      )
    }
  ];

  const templateColumns = [
    { key: 'name', label: 'Template Name', sortable: true },
    { key: 'category', label: 'Category', sortable: true },
    { 
      key: 'sections', 
      label: 'Sections', 
      sortable: false,
      render: (value) => (
        <div className="flex flex-wrap gap-1">
          {value.slice(0, 2).map((section, index) => (
            <span key={index} className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-blue-100 text-blue-800">
              {section}
            </span>
          ))}
          {value.length > 2 && (
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-gray-100 text-gray-800">
              +{value.length - 2} more
            </span>
          )}
        </div>
      )
    },
    { key: 'usageCount', label: 'Usage Count', sortable: true },
    { key: 'lastUsed', label: 'Last Used', sortable: true },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            icon={DocumentTextIcon}
            onClick={() => handleUseTemplate(row)}
          >
            Use Template
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewTemplate(row)}
          >
            View
          </Button>
        </div>
      )
    }
  ];

  const scheduledColumns = [
    { key: 'name', label: 'Report Name', sortable: true },
    { key: 'frequency', label: 'Frequency', sortable: true },
    { key: 'nextRun', label: 'Next Run', sortable: true },
    { 
      key: 'recipients', 
      label: 'Recipients', 
      sortable: false,
      render: (value) => (
        <div className="text-sm">
          {value.slice(0, 2).join(', ')}
          {value.length > 2 && ` +${value.length - 2} more`}
        </div>
      )
    },
    { 
      key: 'status', 
      label: 'Status', 
      sortable: true,
      render: (value) => (
        <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
          value === 'active' ? 'bg-green-100 text-green-800' :
          value === 'paused' ? 'bg-yellow-100 text-yellow-800' :
          'bg-gray-100 text-gray-800'
        }`}>
          {value.charAt(0).toUpperCase() + value.slice(1)}
        </span>
      )
    },
    {
      key: 'actions',
      label: 'Actions',
      render: (_, row) => (
        <div className="flex space-x-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => handleToggleSchedule(row)}
          >
            {row.status === 'active' ? 'Pause' : 'Resume'}
          </Button>
          <Button
            variant="ghost"
            size="sm"
            icon={EyeIcon}
            onClick={() => handleViewScheduled(row)}
          >
            View
          </Button>
        </div>
      )
    }
  ];

  const filteredReports = reports.filter(report => {
    const matchesSearch = report.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         (report.description && report.description.toLowerCase().includes(searchTerm.toLowerCase()));
    const matchesStatus = filterStatus === 'all' || report.status === filterStatus;
    const matchesType = filterType === 'all' || report.type === filterType;
    return matchesSearch && matchesStatus && matchesType;
  });

  const handleCreateReport = () => {
    setShowCreateModal(true);
  };

  const handleViewReport = (report) => {
    toast(`Viewing report: ${report.name}`);
  };

  const handleDownloadReport = async (report, format = 'csv') => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/reports/reports/${report.id}/download/${format}/`, {
        headers: {
          'Authorization': `Token ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        // Create blob and download
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ml_report_${report.id}_${new Date().toISOString().split('T')[0]}.${format}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        toast.success(`${format.toUpperCase()} report downloaded successfully`);
      } else {
        toast.error('Failed to download report');
      }
    } catch (error) {
      console.error('Error downloading report:', error);
      toast.error('Error downloading report');
    }
  };

  const handleDownloadAllReports = async (format = 'csv') => {
    try {
      // Get only completed reports
      const completedReports = reports.filter(report => report.status === 'completed');
      
      if (completedReports.length === 0) {
        toast.error('No completed reports available for download');
        return;
      }

      toast(`Downloading ${completedReports.length} reports...`);
      
      // Download each report sequentially
      for (const report of completedReports) {
        try {
          const response = await fetch(`http://localhost:8000/api/v1/reports/reports/${report.id}/download/${format}/`, {
            headers: {
              'Authorization': `Token ${localStorage.getItem('token')}`,
              'Content-Type': 'application/json'
            }
          });
          
          if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${report.name.replace(/\s+/g, '_')}_${new Date().toISOString().split('T')[0]}.${format}`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            // Small delay between downloads
            await new Promise(resolve => setTimeout(resolve, 500));
          }
        } catch (error) {
          console.error(`Error downloading report ${report.name}:`, error);
        }
      }
      
      toast.success(`Downloaded ${completedReports.length} ${format.toUpperCase()} reports`);
    } catch (error) {
      console.error('Error downloading all reports:', error);
      toast.error('Error downloading reports');
    }
  };

  const handleShareReport = (report) => {
    toast.success(`Sharing report: ${report.name}`);
  };

  const handleDeleteReport = (report) => {
    toast.success(`Deleted report: ${report.name}`);
  };

  const handleUseTemplate = (template) => {
    setSelectedReport(template);
    setShowCreateModal(true);
  };

  const handleViewTemplate = (template) => {
    toast(`Viewing template: ${template.name}`);
  };

  const handleToggleSchedule = (scheduled) => {
    const action = scheduled.status === 'active' ? 'paused' : 'resumed';
    toast.success(`Schedule ${action}: ${scheduled.name}`);
  };

  const handleViewScheduled = (scheduled) => {
    toast(`Viewing scheduled report: ${scheduled.name}`);
  };

  const handleScheduleReport = () => {
    setShowScheduleModal(true);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
          <p className="mt-1 text-sm text-gray-500">
            Generate, manage, and schedule ML-powered mining and business intelligence reports
          </p>
        </div>
        <div className="mt-4 sm:mt-0 flex space-x-3">
          <Button variant="outline" icon={CalendarIcon} onClick={handleScheduleReport}>
            Schedule Report
          </Button>
          <Button variant="primary" icon={PlusIcon} onClick={handleCreateReport}>
            Create Report
          </Button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <DocumentTextIcon className="h-8 w-8 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Reports</p>
              <p className="text-2xl font-semibold text-gray-900">{summaryData.totalReports}</p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CheckCircleIcon className="h-8 w-8 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Completed</p>
              <p className="text-2xl font-semibold text-gray-900">{summaryData.completed}</p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <CalendarIcon className="h-8 w-8 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Scheduled</p>
              <p className="text-2xl font-semibold text-gray-900">{summaryData.scheduled}</p>
            </div>
          </div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0">
              <DocumentArrowDownIcon className="h-8 w-8 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Downloads</p>
              <p className="text-2xl font-semibold text-gray-900">{summaryData.downloads}</p>
            </div>
          </div>
        </Card>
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
      {activeTab === 'reports' && (
        <Card className="p-6">
          {/* Filters */}
          <div className="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
            <div className="flex space-x-4">
              <div className="relative">
                <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search reports..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10 pr-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <select
                value={filterStatus}
                onChange={(e) => setFilterStatus(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Status</option>
                <option value="completed">Completed</option>
                <option value="generating">Generating</option>
                <option value="failed">Failed</option>
              </select>
              <select
                value={filterType}
                onChange={(e) => setFilterType(e.target.value)}
                className="px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="all">All Types</option>
                <option value="Financial">Financial</option>
                <option value="Operational">Operational</option>
                <option value="Marketing">Marketing</option>
              </select>
            </div>
          </div>

          <Table
            columns={reportColumns}
            data={filteredReports}
            loading={loading}
            sortable
            pagination={{
              currentPage: 1,
              pageSize: 10,
              totalItems: filteredReports.length,
              totalPages: Math.ceil(filteredReports.length / 10)
            }}
            onPageChange={(page) => {
              // For now, just show all data (no server-side pagination)
              console.log('Page changed to:', page);
            }}
            onPageSizeChange={(size) => {
              // For now, just show all data (no server-side pagination)
              console.log('Page size changed to:', size);
            }}
          />
        </Card>
      )}

      {activeTab === 'templates' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Report Templates</h3>
            <p className="text-sm text-gray-500">Pre-built templates for common report types</p>
          </div>
          
          <Table
            columns={templateColumns}
            data={templates}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'scheduled' && (
        <Card className="p-6">
          <div className="mb-4">
            <h3 className="text-lg font-semibold text-gray-900">Scheduled Reports</h3>
            <p className="text-sm text-gray-500">Automated report generation and delivery</p>
          </div>
          
          <Table
            columns={scheduledColumns}
            data={scheduledReports}
            loading={loading}
            sortable
            pagination
            pageSize={10}
          />
        </Card>
      )}

      {activeTab === 'analytics' && (
        <div className="space-y-6">
          {/* Analytics Header with Download All Button */}
          <div className="flex justify-between items-center">
            <h2 className="text-xl font-semibold text-gray-900">Report Analytics</h2>
            <div className="flex space-x-2">
              <button
                onClick={() => handleDownloadAllReports('csv')}
                className="inline-flex items-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                title="Download All Reports as CSV"
              >
                <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
                Download All (CSV)
              </button>
              <button
                onClick={() => handleDownloadAllReports('pdf')}
                className="inline-flex items-center px-4 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                title="Download All Reports as PDF"
              >
                <DocumentArrowDownIcon className="h-4 w-4 mr-2" />
                Download All (PDF)
              </button>
            </div>
          </div>

          {/* Analytics Overview Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <Card className="p-6">
              <div className="flex items-center">
                <div className="p-2 bg-blue-100 rounded-lg">
                  <DocumentTextIcon className="h-6 w-6 text-blue-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Total Reports</p>
                  <p className="text-2xl font-bold text-gray-900">{summaryData.totalReports}</p>
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center">
                <div className="p-2 bg-green-100 rounded-lg">
                  <CheckCircleIcon className="h-6 w-6 text-green-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Completed</p>
                  <p className="text-2xl font-bold text-gray-900">{summaryData.completed}</p>
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center">
                <div className="p-2 bg-purple-100 rounded-lg">
                  <CalendarIcon className="h-6 w-6 text-purple-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Scheduled</p>
                  <p className="text-2xl font-bold text-gray-900">{summaryData.scheduled}</p>
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <div className="flex items-center">
                <div className="p-2 bg-orange-100 rounded-lg">
                  <DocumentArrowDownIcon className="h-6 w-6 text-orange-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-600">Total Downloads</p>
                  <p className="text-2xl font-bold text-gray-900">{summaryData.downloads}</p>
                </div>
              </div>
            </Card>
          </div>

          {/* Report Performance Chart */}
          <Card className="p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Report Performance</h3>
            <div className="space-y-4">
              {reports.map((report) => (
                <div key={report.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                  <div className="flex items-center space-x-4">
                    <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                      <DocumentTextIcon className="h-6 w-6 text-blue-600" />
                    </div>
                    <div>
                      <h4 className="font-medium text-gray-900">{report.name}</h4>
                      <p className="text-sm text-gray-500">{report.description}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-6">
                    <div className="text-center">
                      <p className="text-sm font-medium text-gray-900">{report.downloads}</p>
                      <p className="text-xs text-gray-500">Downloads</p>
                    </div>
                    <div className="text-center">
                      <p className="text-sm font-medium text-gray-900">{report.data_points}</p>
                      <p className="text-xs text-gray-500">Data Points</p>
                    </div>
                    <div className="text-center">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        report.status === 'completed' 
                          ? 'bg-green-100 text-green-800' 
                          : 'bg-yellow-100 text-yellow-800'
                      }`}>
                        {report.status === 'completed' ? (
                          <CheckCircleIcon className="h-3 w-3 mr-1" />
                        ) : (
                          <ClockIcon className="h-3 w-3 mr-1" />
                        )}
                        {report.status}
                      </span>
                    </div>
                    {/* Download Buttons */}
                    {report.status === 'completed' && (
                      <div className="flex items-center space-x-2">
                        <button
                          onClick={() => handleDownloadReport(report, 'csv')}
                          className="inline-flex items-center px-3 py-1.5 border border-gray-300 shadow-sm text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                          title="Download CSV"
                        >
                          <DocumentArrowDownIcon className="h-3 w-3 mr-1" />
                          CSV
                        </button>
                        <button
                          onClick={() => handleDownloadReport(report, 'pdf')}
                          className="inline-flex items-center px-3 py-1.5 border border-gray-300 shadow-sm text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                          title="Download PDF"
                        >
                          <DocumentArrowDownIcon className="h-3 w-3 mr-1" />
                          PDF
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Report Usage Trends */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card className="p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Report Types Distribution</h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-600">ML Analytics</span>
                  <span className="text-sm font-medium text-gray-900">
                    {reports.filter(r => r.type === 'ML Analytics').length} reports
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-blue-600 h-2 rounded-full" 
                    style={{ width: `${(reports.filter(r => r.type === 'ML Analytics').length / reports.length) * 100}%` }}
                  ></div>
                </div>
              </div>
            </Card>

            <Card className="p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h3>
              <div className="space-y-3">
                {reports.slice(0, 3).map((report) => (
                  <div key={report.id} className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-900">{report.name}</p>
                      <p className="text-xs text-gray-500">Last run: {report.lastRun}</p>
                    </div>
                    <span className="text-xs text-gray-500">{report.size}</span>
                  </div>
                ))}
              </div>
            </Card>
          </div>

          {/* Model Performance Metrics */}
          <Card className="p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Model Performance</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {reports.map((report) => (
                <div key={report.id} className="p-4 border border-gray-200 rounded-lg">
                  <h4 className="font-medium text-gray-900 mb-2">{report.model_type}</h4>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Data Points:</span>
                      <span className="font-medium">{report.data_points}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Downloads:</span>
                      <span className="font-medium">{report.downloads}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Status:</span>
                      <span className={`font-medium ${
                        report.status === 'completed' ? 'text-green-600' : 'text-yellow-600'
                      }`}>
                        {report.status}
                      </span>
                    </div>
                    {/* Download Buttons for Model Performance */}
                    {report.status === 'completed' && (
                      <div className="flex items-center space-x-2 mt-3 pt-3 border-t border-gray-100">
                        <button
                          onClick={() => handleDownloadReport(report, 'csv')}
                          className="flex-1 inline-flex items-center justify-center px-2 py-1 border border-gray-300 shadow-sm text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                          title="Download CSV"
                        >
                          <DocumentArrowDownIcon className="h-3 w-3 mr-1" />
                          CSV
                        </button>
                        <button
                          onClick={() => handleDownloadReport(report, 'pdf')}
                          className="flex-1 inline-flex items-center justify-center px-2 py-1 border border-gray-300 shadow-sm text-xs font-medium rounded text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
                          title="Download PDF"
                        >
                          <DocumentArrowDownIcon className="h-3 w-3 mr-1" />
                          PDF
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </div>
      )}

      {/* Create Report Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Generate ML Report"
        size="lg"
      >
        <div className="space-y-6">
          <div className="text-sm text-gray-600 mb-4">
            Select an ML-powered report to generate with real data and visualizations:
          </div>

          <div className="grid grid-cols-1 gap-4">
            <div 
              className="border border-gray-200 rounded-lg p-4 cursor-pointer hover:border-blue-300 hover:bg-blue-50 transition-colors"
              onClick={() => generateReport('sales_forecast')}
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">Sales Forecasting Report</h3>
                  <p className="text-sm text-gray-600">ML-powered sales predictions and trend analysis</p>
                </div>
                <ChartBarIcon className="h-6 w-6 text-blue-600" />
              </div>
            </div>

            <div 
              className="border border-gray-200 rounded-lg p-4 cursor-pointer hover:border-blue-300 hover:bg-blue-50 transition-colors"
              onClick={() => generateReport('project_cost')}
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">Project Cost Prediction Report</h3>
                  <p className="text-sm text-gray-600">Machine learning cost estimation and optimization insights</p>
                </div>
                <ChartBarIcon className="h-6 w-6 text-green-600" />
              </div>
            </div>

            <div 
              className="border border-gray-200 rounded-lg p-4 cursor-pointer hover:border-blue-300 hover:bg-blue-50 transition-colors"
              onClick={() => generateReport('chrome_price')}
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">Chrome Ore Price Analysis</h3>
                  <p className="text-sm text-gray-600">Price trend analysis and market predictions</p>
                </div>
                <ChartBarIcon className="h-6 w-6 text-yellow-600" />
              </div>
            </div>

            <div 
              className="border border-gray-200 rounded-lg p-4 cursor-pointer hover:border-blue-300 hover:bg-blue-50 transition-colors"
              onClick={() => generateReport('churn_analysis')}
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">Customer Churn Analysis Report</h3>
                  <p className="text-sm text-gray-600">ML-powered churn prediction and customer retention insights</p>
                </div>
                <ChartBarIcon className="h-6 w-6 text-purple-600" />
              </div>
            </div>
          </div>

          <div className="flex justify-end space-x-3">
            <Button
              variant="outline"
              onClick={() => setShowCreateModal(false)}
            >
              Cancel
            </Button>
          </div>
        </div>
      </Modal>

      {/* Schedule Report Modal */}
      <Modal
        isOpen={showScheduleModal}
        onClose={() => setShowScheduleModal(false)}
        title="Schedule Report"
        size="lg"
      >
        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Select Template
            </label>
            <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
              <option>Financial Performance Template</option>
              <option>Project Status Template</option>
              <option>Marketing Analytics Template</option>
            </select>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Frequency
              </label>
              <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option>Daily</option>
                <option>Weekly</option>
                <option>Monthly</option>
                <option>Quarterly</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Start Time
              </label>
              <Input type="time" defaultValue="09:00" />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Recipients (comma-separated emails)
            </label>
            <Input placeholder="john@company.com, jane@company.com" />
          </div>

          <div className="flex justify-end space-x-3">
            <Button
              variant="outline"
              onClick={() => setShowScheduleModal(false)}
            >
              Cancel
            </Button>
            <Button
              variant="primary"
              onClick={() => {
                toast.success('Report scheduled successfully');
                setShowScheduleModal(false);
              }}
            >
              Schedule Report
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};

export default Reports;