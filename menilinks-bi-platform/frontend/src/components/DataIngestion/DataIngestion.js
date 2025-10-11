import React, { useState } from 'react';
import { Card, Button } from '../common';
import { CloudArrowUpIcon, DocumentTextIcon, TableCellsIcon } from '@heroicons/react/24/outline';

const DataIngestion = () => {
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [processing, setProcessing] = useState(false);
  const [previewData, setPreviewData] = useState(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [anomalyResults, setAnomalyResults] = useState(null);
  const [detailedAnomalies, setDetailedAnomalies] = useState(null);

  const handleFileUpload = async (event) => {
    const files = Array.from(event.target.files);
    setProcessing(true);
    
    for (const file of files) {
      const formData = new FormData();
      formData.append('file', file);
      
      try {
        const response = await fetch('http://localhost:8000/api/v1/ml/data-ingestion/upload/', {
          method: 'POST',
          body: formData
        });
        
        if (response.ok) {
          const result = await response.json();
          
          // Store anomaly detection results
          if (result.anomaly_detection) {
            setAnomalyResults(result.anomaly_detection);
          }
          
          // Store detailed anomalies for display
          if (result.anomaly_summary && result.anomaly_summary.detailed_anomalies) {
            setDetailedAnomalies(result.anomaly_summary.detailed_anomalies);
          }
          
          setUploadedFiles(prev => [...prev, {
            id: result.id,
            name: file.name,
            type: file.type,
            size: file.size,
            status: result.processing_status || 'uploaded',
            preview: result.preview,
            processed: result.processed,
            categorization: result.categorization,
            anomaly_detection: result.anomaly_detection,
            anomaly_summary: result.anomaly_summary,
            backend_save_result: result.backend_save_result,
            upload_blocked: result.upload_blocked,
            block_reason: result.block_reason
          }]);
        }
      } catch (error) {
        console.error('Upload error:', error);
        setUploadedFiles(prev => [...prev, {
          id: Date.now(),
          name: file.name,
          type: file.type,
          size: file.size,
          status: 'error',
          error: 'Upload failed'
        }]);
      }
    }
    
    setProcessing(false);
  };

  const processFile = async (fileId) => {
    setProcessing(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/data-ingestion/process/${fileId}/`, {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        setUploadedFiles(prev => prev.map(file => 
          file.id === fileId 
            ? { ...file, status: 'processed', processed: result.processed }
            : file
        ));
      }
    } catch (error) {
      console.error('Processing error:', error);
    } finally {
      setProcessing(false);
    }
  };

  const scanPDFInvoice = async (fileId) => {
    setProcessing(true);
    try {
      const response = await fetch(`http://localhost:8000/api/v1/data-ingestion/scan-invoice/${fileId}/`, {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        setUploadedFiles(prev => prev.map(file => 
          file.id === fileId 
            ? { ...file, status: 'scanned', scanned: result.scanned }
            : file
        ));
      }
    } catch (error) {
      console.error('Scanning error:', error);
    } finally {
      setProcessing(false);
    }
  };

  const previewFile = async (fileId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/ml/data-ingestion/preview/${fileId}/`);
      if (response.ok) {
        const data = await response.json();
        setPreviewData(data);
        setSelectedFile(uploadedFiles.find(f => f.id === fileId));
      }
    } catch (error) {
      console.error('Preview error:', error);
    }
  };

  const getFileIcon = (fileType) => {
    if (fileType.includes('csv') || fileType.includes('excel')) {
      return <TableCellsIcon className="h-8 w-8 text-blue-500" />;
    } else if (fileType.includes('pdf')) {
      return <DocumentTextIcon className="h-8 w-8 text-red-500" />;
    }
    return <DocumentTextIcon className="h-8 w-8 text-gray-500" />;
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'uploaded': return 'text-green-600 bg-green-100';
      case 'completed': return 'text-green-600 bg-green-100';
      case 'completed_with_anomalies': return 'text-orange-600 bg-orange-100';
      case 'blocked_critical_anomalies': return 'text-red-600 bg-red-100';
      case 'rejected_due_to_anomalies': return 'text-red-600 bg-red-100';
      case 'processed': return 'text-blue-600 bg-blue-100';
      case 'scanned': return 'text-purple-600 bg-purple-100';
      case 'error': return 'text-red-600 bg-red-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  const renderDetailedAnomalies = (anomalies) => {
    if (!anomalies || Object.keys(anomalies).length === 0) {
      return <p className="text-sm text-gray-500">No specific anomalies to display</p>;
    }

    return Object.entries(anomalies).map(([category, categoryAnomalies]) => (
      <div key={category} className="mb-4">
        <h4 className="text-sm font-medium text-gray-700 mb-2 capitalize">
          {category.replace('_', ' ')} Anomalies:
        </h4>
        <div className="space-y-2">
          {categoryAnomalies.map((anomaly, index) => (
            <div key={index} className="p-3 bg-red-50 border border-red-200 rounded-lg">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <p className="text-sm font-medium text-red-800">
                    {anomaly.description}
                  </p>
                  {anomaly.details && (
                    <p className="text-xs text-red-600 mt-1">
                      Details: {anomaly.details}
                    </p>
                  )}
                  {anomaly.value && (
                    <p className="text-xs text-red-600">
                      Value: {anomaly.value}
                    </p>
                  )}
                  {anomaly.row && (
                    <p className="text-xs text-red-600">
                      Row: {anomaly.row}
                    </p>
                  )}
                </div>
                <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                  anomaly.severity === 'critical' ? 'bg-red-100 text-red-800' :
                  anomaly.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                  'bg-yellow-100 text-yellow-800'
                }`}>
                  {anomaly.severity}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    ));
  };

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Data Ingestion</h1>
        <p className="text-gray-600">Upload CSV files and scan PDF invoices with real-time anomaly detection</p>
      </div>

      {/* Real-Time Anomaly Detection Results */}
      {anomalyResults && (
        <Card title="🚨 Real-Time Anomaly Detection Results" className="mb-6">
          <div className="space-y-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-red-50 p-3 rounded-lg">
                <p className="text-sm text-gray-600">Total Anomalies</p>
                <p className="text-2xl font-bold text-red-600">{anomalyResults.anomalies_detected || 0}</p>
              </div>
              <div className="bg-orange-50 p-3 rounded-lg">
                <p className="text-sm text-gray-600">Critical Anomalies</p>
                <p className="text-2xl font-bold text-orange-600">{anomalyResults.critical_anomalies || 0}</p>
              </div>
              <div className="bg-yellow-50 p-3 rounded-lg">
                <p className="text-sm text-gray-600">Risk Score</p>
                <p className="text-2xl font-bold text-yellow-600">{(anomalyResults.risk_score || 0).toFixed(1)}%</p>
              </div>
              <div className="bg-blue-50 p-3 rounded-lg">
                <p className="text-sm text-gray-600">Processing Time</p>
                <p className="text-2xl font-bold text-blue-600">{(anomalyResults.processing_time || 0).toFixed(2)}s</p>
              </div>
            </div>
            
            {/* Detection Methods */}
            {anomalyResults.detection_methods_used && (
              <div>
                <p className="text-sm font-medium text-gray-700 mb-2">Detection Methods Used:</p>
                <div className="flex flex-wrap gap-2">
                  {anomalyResults.detection_methods_used.map((method, index) => (
                    <span key={index} className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                      {method}
                    </span>
                  ))}
                </div>
              </div>
            )}
            
            {/* Detailed Anomalies */}
            {detailedAnomalies && (
              <div className="mt-4">
                <p className="text-sm font-medium text-gray-700 mb-3">Specific Anomalies Detected:</p>
                {renderDetailedAnomalies(detailedAnomalies)}
              </div>
            )}
          </div>
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* File Upload Area */}
        <Card title="Upload Files" className="lg:col-span-1">
          <div className="space-y-4">
            <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center">
              <CloudArrowUpIcon className="mx-auto h-12 w-12 text-gray-400" />
              <div className="mt-4">
                <label htmlFor="file-upload" className="cursor-pointer">
                  <span className="text-primary-600 hover:text-primary-500 font-medium">
                    Click to upload
                  </span>
                  <span className="text-gray-500"> or drag and drop</span>
                </label>
                <input
                  id="file-upload"
                  type="file"
                  multiple
                  accept=".csv,.xlsx,.xls,.pdf"
                  onChange={handleFileUpload}
                  className="hidden"
                />
                <p className="text-xs text-gray-500 mt-2">
                  CSV, Excel, or PDF files up to 10MB
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="text-sm font-medium text-gray-700">Supported Formats:</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• CSV files - Sales data, production metrics, cost analysis</li>
                <li>• Excel files - Financial reports, project data, inventory</li>
                <li>• PDF invoices - Automatic OCR scanning and data extraction</li>
              </ul>
            </div>
          </div>
        </Card>

        {/* Uploaded Files List */}
        <Card title="Uploaded Files" className="lg:col-span-1">
          <div className="space-y-3">
            {uploadedFiles.length > 0 ? (
              uploadedFiles.map((file) => (
                <div key={file.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-3">
                      {getFileIcon(file.type)}
                      <div>
                        <h4 className="font-medium text-gray-900">{file.name}</h4>
                        <p className="text-sm text-gray-500">
                          {(file.size / 1024 / 1024).toFixed(2)} MB
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(file.status)}`}>
                        {file.status}
                      </span>
                      <Button
                        size="sm"
                        onClick={() => previewFile(file.id)}
                        disabled={processing}
                      >
                        Preview
                      </Button>
                      {file.type.includes('pdf') && file.status === 'uploaded' && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => scanPDFInvoice(file.id)}
                          disabled={processing}
                        >
                          Scan Invoice
                        </Button>
                      )}
                      {file.type.includes('csv') && file.status === 'uploaded' && (
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => processFile(file.id)}
                          disabled={processing}
                        >
                          Process
                        </Button>
                      )}
                    </div>
                  </div>
                  
                  {file.error && (
                    <p className="text-sm text-red-600 mt-2">{file.error}</p>
                  )}
                  
                  {/* File Categorization */}
                  {file.categorization && (
                    <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                      <h5 className="text-sm font-medium text-blue-800">File Categorization:</h5>
                      <p className="text-sm text-blue-700">
                        Category: <span className="font-medium">{file.categorization.predicted_category}</span> 
                        (Confidence: {(file.categorization.confidence * 100).toFixed(1)}%)
                      </p>
                    </div>
                  )}
                  
                  {file.processed && (
                    <div className="mt-3 p-3 bg-green-50 rounded-lg">
                      <h5 className="text-sm font-medium text-green-800">Processing Results:</h5>
                      <p className="text-sm text-green-700">
                        {file.processed.rows} rows processed, {file.processed.columns} columns detected
                      </p>
                      {file.processed.schema && (
                        <p className="text-sm text-green-700">Schema: {file.processed.schema}</p>
                      )}
                    </div>
                  )}
                  
                                  {/* Upload Blocking Status */}
                {file.upload_blocked && (
                  <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded-lg">
                    <h5 className="text-sm font-medium text-red-800 flex items-center">
                      <span className="mr-2">🚫</span>
                      Upload Blocked - File Rejected
                    </h5>
                    <p className="text-sm text-red-700 mt-1">
                      {file.block_reason || 'Critical anomalies detected'}
                    </p>
                    <p className="text-xs text-red-600 mt-1">
                      File was not saved to backend due to data quality issues.
                    </p>
                    
                    {/* Detailed Anomaly Information */}
                    {file.anomaly_detection && file.anomaly_detection.anomaly_details && file.anomaly_detection.anomaly_details.length > 0 && (
                      <div className="mt-3 pt-3 border-t border-red-300">
                        <h6 className="text-xs font-semibold text-red-900 mb-2">
                          ⚠️ Anomaly Details ({file.anomaly_detection.anomaly_details.length} issue{file.anomaly_detection.anomaly_details.length !== 1 ? 's' : ''} found):
                        </h6>
                        <ul className="space-y-2">
                          {file.anomaly_detection.anomaly_details.map((detail, index) => (
                            <li key={index} className="text-xs text-red-800 bg-red-100 p-2 rounded border border-red-300">
                              <span className="font-medium">• {detail}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    
                    {/* Risk Score Display */}
                    {file.anomaly_detection && file.anomaly_detection.risk_score !== undefined && (
                      <div className="mt-3 pt-3 border-t border-red-300">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-medium text-red-900">Risk Score:</span>
                          <span className="text-xs font-bold text-red-900">{file.anomaly_detection.risk_score.toFixed(1)}%</span>
                        </div>
                        <div className="mt-1 w-full bg-red-200 rounded-full h-2">
                          <div 
                            className="bg-red-600 h-2 rounded-full" 
                            style={{ width: `${Math.min(file.anomaly_detection.risk_score, 100)}%` }}
                          ></div>
                        </div>
                      </div>
                    )}
                  </div>
                )}
                
                {/* Backend Save Status */}
                {file.backend_save_result && !file.upload_blocked && (
                  <div className="mt-3 p-3 bg-green-50 border border-green-200 rounded-lg">
                    <h5 className="text-sm font-medium text-green-800 flex items-center">
                      <span className="mr-2">✅</span>
                      Backend Save Status
                    </h5>
                    {file.backend_save_result.error ? (
                      <p className="text-sm text-red-700 mt-1">
                        Error: {file.backend_save_result.error}
                      </p>
                    ) : (
                      <p className="text-sm text-green-700 mt-1">
                        Successfully saved to backend database
                      </p>
                    )}
                  </div>
                )}
                
                {/* Anomaly Summary */}
                {file.anomaly_summary && file.anomaly_summary.recommendations && (
                  <div className="mt-3 p-3 bg-orange-50 rounded-lg">
                    <h5 className="text-sm font-medium text-orange-800">Anomaly Detection Recommendations:</h5>
                    <ul className="text-sm text-orange-700 space-y-1 mt-2">
                      {file.anomaly_summary.recommendations.map((rec, index) => (
                        <li key={index} className="flex items-start">
                          <span className="mr-2">•</span>
                          <span>{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                  
                  {file.scanned && (
                    <div className="mt-3 p-3 bg-purple-50 rounded-lg">
                      <h5 className="text-sm font-medium text-purple-800">Invoice Scan Results:</h5>
                      <div className="text-sm text-purple-700 space-y-1">
                        <p>Invoice Number: {file.scanned.invoiceNumber}</p>
                        <p>Amount: R{file.scanned.amount}</p>
                        <p>Date: {file.scanned.date}</p>
                        <p>Vendor: {file.scanned.vendor}</p>
                      </div>
                    </div>
                  )}
                </div>
              ))
            ) : (
              <div className="text-center py-8">
                <CloudArrowUpIcon className="mx-auto h-12 w-12 text-gray-400" />
                <p className="text-gray-500 mt-2">No files uploaded yet</p>
              </div>
            )}
          </div>
        </Card>
      </div>

      {/* Data Preview */}
      {previewData && selectedFile && (
        <div className="mt-6">
          <Card title={`Data Preview: ${selectedFile.name}`}>
            <div className="space-y-4">
              {previewData.columns && (
                <div>
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Columns Detected:</h4>
                  <div className="flex flex-wrap gap-2">
                    {previewData.columns.map((column, index) => (
                      <span key={index} className="px-2 py-1 bg-gray-100 text-gray-700 text-sm rounded">
                        {column}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              
              {previewData.preview && (
                <div>
                  <h4 className="text-sm font-medium text-gray-700 mb-2">Preview (First 5 rows):</h4>
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          {previewData.columns?.map((column, index) => (
                            <th key={index} className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              {column}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {previewData.preview.map((row, rowIndex) => (
                          <tr key={rowIndex}>
                            {previewData.columns?.map((column, colIndex) => (
                              <td key={colIndex} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                                {row[column] || ''}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
              
              {previewData.summary && (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <h4 className="text-sm font-medium text-gray-600">Total Rows</h4>
                    <p className="text-2xl font-bold text-gray-900">{previewData.summary.totalRows}</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <h4 className="text-sm font-medium text-gray-600">Total Columns</h4>
                    <p className="text-2xl font-bold text-gray-900">{previewData.summary.totalColumns}</p>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <h4 className="text-sm font-medium text-gray-600">Data Quality</h4>
                    <p className="text-2xl font-bold text-gray-900">{previewData.summary.dataQuality}%</p>
                  </div>
                </div>
              )}
            </div>
          </Card>
        </div>
      )}

      {/* Processing Status */}
      {processing && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 text-center">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
            <p className="text-gray-600">Processing files...</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default DataIngestion; 