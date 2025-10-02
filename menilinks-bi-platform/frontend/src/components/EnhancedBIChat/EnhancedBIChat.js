import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import { Line, Bar, Pie, Doughnut } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement,
} from 'chart.js';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

// Replace Material-UI components with basic HTML elements
const EnhancedBIChat = () => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId] = useState(`session_anonymous_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`);
  const [activeTab, setActiveTab] = useState(0);
  const [showHelp, setShowHelp] = useState(false);
  const [examples, setExamples] = useState({});
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    inputRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Load NLQ examples
    loadExamples();
  }, []);

  const loadExamples = async () => {
    try {
      const response = await axios.get('/api/v1/chatbot/nlq/examples/');
      if (response.data.success) {
        setExamples(response.data.examples);
      }
    } catch (error) {
      console.error('Error loading examples:', error);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      sender: 'user',
      text: inputValue,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await axios.post('/api/v1/chatbot/chat/enhanced/', {
        message: inputValue,
        session_id: sessionId,
        timestamp: Date.now() // Add timestamp to prevent caching
      }, {
        headers: {
          'Content-Type': 'application/json',
          'Cache-Control': 'no-cache',
          'Pragma': 'no-cache'
        }
      });

      const botMessage = {
        id: Date.now() + 1,
        sender: 'bot',
        text: response.data.reply,
        timestamp: new Date(),
        confidence: response.data.confidence,
        queryType: response.data.query_type,
        charts: response.data.visualizations || [],
        tables: response.data.tables || [],
        reports: response.data.reports || [],
        dataAvailable: response.data.data_available,
        sources: response.data.sources || [],
        processingTime: response.data.processing_time
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        sender: 'bot',
        text: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSendMessage();
    }
  };

  const downloadReport = async (reportData, format = 'pdf') => {
    try {
      const response = await axios.post('/api/v1/chatbot/report/download/', {
        report_data: reportData,
        format: format
      }, {
        headers: {
          'Content-Type': 'application/json'
        },
        responseType: 'blob'
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `bi_report_${Date.now()}.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error downloading report:', error);
    }
  };

  const renderChart = (chartData) => {
    if (!chartData.success) {
      return <div style={{ color: 'red' }}>Chart generation failed: {chartData.error || 'Unknown error'}</div>;
    }

    // Handle different chart data structures
    let chartType, chartDataStructure;
    
    if (chartData.data && chartData.data.type) {
      // New format with nested data
      chartType = chartData.data.type;
      chartDataStructure = chartData.data.data;
    } else if (chartData.chart_type) {
      // Direct format
      chartType = chartData.chart_type;
      chartDataStructure = chartData.data || {};
    } else {
      return <div style={{ color: 'red' }}>Invalid chart data format</div>;
    }

    const commonOptions = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'top',
        },
        title: {
          display: true,
          text: chartData.title || 'Chart'
        }
      }
    };

    switch (chartType) {
      case 'line':
        return (
          <div style={{ height: '300px' }}>
            <Line
              data={{
                labels: chartDataStructure.x || chartDataStructure.labels || [],
                datasets: [{
                  label: chartData.title || 'Data',
                  data: chartDataStructure.y || chartDataStructure.values || [],
                  borderColor: 'rgb(75, 192, 192)',
                  backgroundColor: 'rgba(75, 192, 192, 0.2)',
                  tension: 0.1
                }]
              }}
              options={commonOptions}
            />
          </div>
        );
      case 'bar':
        return (
          <div style={{ height: '300px' }}>
            <Bar
              data={{
                labels: chartDataStructure.x || chartDataStructure.labels || [],
                datasets: [{
                  label: chartData.title || 'Data',
                  data: chartDataStructure.y || chartDataStructure.values || [],
                  backgroundColor: 'rgba(54, 162, 235, 0.2)',
                  borderColor: 'rgba(54, 162, 235, 1)',
                  borderWidth: 1
                }]
              }}
              options={commonOptions}
            />
          </div>
        );
      case 'pie':
        return (
          <div style={{ height: '300px' }}>
            <Pie
              data={{
                labels: chartDataStructure.labels || chartDataStructure.x || [],
                datasets: [{
                  data: chartDataStructure.values || chartDataStructure.y || [],
                  backgroundColor: [
                    'rgba(255, 99, 132, 0.2)',
                    'rgba(54, 162, 235, 0.2)',
                    'rgba(255, 205, 86, 0.2)',
                    'rgba(75, 192, 192, 0.2)',
                    'rgba(153, 102, 255, 0.2)'
                  ],
                  borderColor: [
                    'rgba(255, 99, 132, 1)',
                    'rgba(54, 162, 235, 1)',
                    'rgba(255, 205, 86, 1)',
                    'rgba(75, 192, 192, 1)',
                    'rgba(153, 102, 255, 1)'
                  ],
                  borderWidth: 1
                }]
              }}
              options={commonOptions}
            />
          </div>
        );
      default:
        return <div>Unsupported chart type: {chartType}</div>;
    }
  };

  const renderTable = (tableData) => {
    if (!tableData.success || !tableData.data) return null;

    return (
      <div style={{ overflow: 'auto', maxHeight: '400px' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ backgroundColor: '#f5f5f5' }}>
              {tableData.headers.map((header, index) => (
                <th key={index} style={{ padding: '8px', border: '1px solid #ddd', textAlign: 'left' }}>
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {tableData.data.map((row, rowIndex) => (
              <tr key={rowIndex}>
                {row.map((cell, cellIndex) => (
                  <td key={cellIndex} style={{ padding: '8px', border: '1px solid #ddd' }}>
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  const renderMessage = (message) => {
    const isUser = message.sender === 'user';
    const isError = message.isError;

    return (
      <div
        key={message.id}
        style={{
          marginBottom: '16px',
          display: 'flex',
          justifyContent: isUser ? 'flex-end' : 'flex-start'
        }}
      >
        <div style={{
          maxWidth: '70%',
          padding: '12px 16px',
          borderRadius: '18px',
          backgroundColor: isUser ? '#1976d2' : isError ? '#ffebee' : '#f5f5f5',
          color: isUser ? 'white' : 'black',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}>
          <div>{message.text}</div>
          
          {!isUser && !isError && (
            <div style={{ marginTop: '8px' }}>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '8px', flexWrap: 'wrap' }}>
                <span style={{
                  fontSize: '12px',
                  color: message.confidence > 0.8 ? 'green' : message.confidence > 0.6 ? 'orange' : 'red'
                }}>
                  Confidence: {(message.confidence * 100).toFixed(0)}%
                </span>
                <span style={{
                  fontSize: '12px',
                  color: '#666',
                  backgroundColor: '#f0f0f0',
                  padding: '4px 8px',
                  borderRadius: '4px'
                }}>
                  Query Type: {message.queryType?.replace('_', ' ').toUpperCase() || 'GENERAL'}
                </span>
                <span style={{
                  fontSize: '12px',
                  color: '#666',
                  backgroundColor: '#f0f0f0',
                  padding: '4px 8px',
                  borderRadius: '4px'
                }}>
                  Processing Time: {(message.processingTime * 1000).toFixed(0)}ms
                </span>
              </div>

              {message.dataAvailable === false && (
                <div style={{
                  padding: '12px',
                  backgroundColor: '#fff3cd',
                  border: '1px solid #ffeaa7',
                  borderRadius: '8px',
                  color: '#856404',
                  marginTop: '8px'
                }}>
                  ⚠️ Data not available. Please upload or select available datasets.
                </div>
              )}

              {message.charts && message.charts.map((viz, index) => (
                <div key={index} style={{ marginBottom: '16px' }}>
                  {renderChart(viz)}
                </div>
              ))}

              {message.tables && message.tables.map((table, index) => (
                <div key={index} style={{ marginBottom: '16px' }}>
                  {renderTable(table)}
                </div>
              ))}

              {message.reports && message.reports.map((report, index) => (
                <div key={index} style={{ marginBottom: '16px' }}>
                  <div style={{
                    padding: '12px',
                    backgroundColor: '#e3f2fd',
                    borderRadius: '8px',
                    border: '1px solid #1976d2'
                  }}>
                    <h4 style={{ margin: '0 0 8px 0', color: '#1976d2' }}>
                      📊 {report.title}
                    </h4>
                    <p style={{ margin: '0 0 8px 0' }}>{report.description}</p>
                    <button
                      onClick={() => downloadReport(report)}
                      style={{
                        backgroundColor: '#1976d2',
                        color: 'white',
                        border: 'none',
                        padding: '8px 16px',
                        borderRadius: '4px',
                        cursor: 'pointer'
                      }}
                    >
                      Download {report.format.toUpperCase()}
                    </button>
                  </div>
                </div>
              ))}

              {message.sources?.length > 0 && (
                <div style={{ marginTop: '8px' }}>
                  <span style={{ fontSize: '12px', color: '#666' }}>
                    Data sources: {message.sources.join(', ')}
                  </span>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderExamples = () => {
    return (
      <div style={{
        position: 'fixed',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        backgroundColor: 'rgba(0,0,0,0.5)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 1000
      }}>
        <div style={{
          backgroundColor: 'white',
          padding: '24px',
          borderRadius: '8px',
          maxWidth: '600px',
          maxHeight: '80vh',
          overflow: 'auto'
        }}>
          <h2 style={{ marginTop: 0, color: '#1976d2' }}>Natural Language Query Examples</h2>
          
          <div style={{ marginBottom: '16px' }}>
            <h3>KPI Queries:</h3>
            <ul>
              <li>"What is our gross profit for March 2024?"</li>
              <li>"Show total revenue this year"</li>
              <li>"What are our expenses for last quarter?"</li>
            </ul>
          </div>

          <div style={{ marginBottom: '16px' }}>
            <h3>Time Series:</h3>
            <ul>
              <li>"Show monthly revenue trend for 2024"</li>
              <li>"Display quarterly profit over time"</li>
              <li>"Revenue by month for this year"</li>
            </ul>
          </div>

          <div style={{ marginBottom: '16px' }}>
            <h3>Comparisons:</h3>
            <ul>
              <li>"Compare revenue vs expenses for this year"</li>
              <li>"Show profit by customer"</li>
              <li>"Compare monthly sales trends"</li>
            </ul>
          </div>

          <div style={{ marginBottom: '16px' }}>
            <h3>Aggregations:</h3>
            <ul>
              <li>"Top 5 customers by revenue"</li>
              <li>"Show total quantity by month"</li>
              <li>"Average sale price per kg"</li>
            </ul>
          </div>

          <div style={{ textAlign: 'center', marginTop: '24px' }}>
            <button
              onClick={() => setShowHelp(false)}
              style={{
                backgroundColor: '#1976d2',
                color: 'white',
                border: 'none',
                padding: '12px 24px',
                borderRadius: '4px',
                cursor: 'pointer',
                fontSize: '16px'
              }}
            >
              Close
            </button>
          </div>
        </div>
      </div>
    );
  };

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      height: '100vh',
      fontFamily: 'Arial, sans-serif'
    }}>
      {/* Header */}
      <div style={{
        backgroundColor: '#1976d2',
        color: 'white',
        padding: '16px',
        textAlign: 'center',
        fontSize: '24px',
        fontWeight: 'bold'
      }}>
        Enhanced BI Chat - Natural Language Query
      </div>

      {/* Chat Container */}
      <div style={{
        flex: 1,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden'
      }}>
        {/* Messages Area */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '16px',
          backgroundColor: '#f5f5f5'
        }}>
          {messages.length === 0 && (
            <div style={{ textAlign: 'center', padding: '40px 0' }}>
              <h6 style={{ color: '#666', marginBottom: '10px' }}>
                Welcome to the Enhanced BI Assistant
              </h6>
              <p style={{ color: '#666', marginBottom: '20px' }}>
                Ask questions in natural language about your business data. I can generate charts, tables, and reports.
              </p>
              <button
                onClick={() => setShowHelp(true)}
                style={{
                  backgroundColor: '#1976d2',
                  color: 'white',
                  border: 'none',
                  padding: '10px 20px',
                  borderRadius: '20px',
                  cursor: 'pointer',
                  fontSize: '16px'
                }}
              >
                View Examples
              </button>
            </div>
          )}
          
          {messages.map(renderMessage)}
          
          {isLoading && (
            <div style={{ display: 'flex', justifyContent: 'flex-start', marginBottom: '16px' }}>
              <div style={{
                padding: '12px',
                backgroundColor: '#f5f5f5',
                borderRadius: '10px',
                boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
              }}>
                <div style={{ display: 'flex', alignItems: 'center' }}>
                  <div style={{ marginRight: '8px' }}>
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" class="lucide lucide-loader-2"><path d="M12 2v4"/><path d="M12 18v4"/><path d="M20 12h-4"/><path d="M4 12H0"/></svg>
                  </div>
                  <span style={{ fontSize: '14px' }}>Processing your query...</span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={inputRef} />
        </div>

        {/* Input Area */}
        <div style={{
          padding: '16px',
          backgroundColor: 'white',
          borderTop: '1px solid #e0e0e0'
        }}>
          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about your data... (e.g., 'Show revenue for last quarter')"
              style={{
                flex: 1,
                padding: '12px',
                border: '1px solid #ddd',
                borderRadius: '24px',
                fontSize: '16px',
                outline: 'none'
              }}
            />
            <button
              onClick={handleSendMessage}
              disabled={isLoading}
              style={{
                padding: '12px 24px',
                backgroundColor: '#1976d2',
                color: 'white',
                border: 'none',
                borderRadius: '24px',
                cursor: isLoading ? 'not-allowed' : 'pointer',
                fontSize: '16px'
              }}
            >
              {isLoading ? 'Sending...' : 'Send'}
            </button>
          </div>
          
          {/* Help Button */}
          <div style={{ textAlign: 'center', marginTop: '8px' }}>
            <button
              onClick={() => setShowHelp(true)}
              style={{
                backgroundColor: 'transparent',
                border: '1px solid #1976d2',
                color: '#1976d2',
                padding: '8px 16px',
                borderRadius: '16px',
                cursor: 'pointer',
                fontSize: '14px'
              }}
            >
              Need Help? See Examples
            </button>
          </div>
        </div>
      </div>

      {/* Help Dialog */}
      {showHelp && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            backgroundColor: 'white',
            padding: '24px',
            borderRadius: '8px',
            maxWidth: '600px',
            maxHeight: '80vh',
            overflow: 'auto'
          }}>
            <h2 style={{ marginTop: 0, color: '#1976d2' }}>Natural Language Query Examples</h2>
            
            <div style={{ marginBottom: '16px' }}>
              <h3>KPI Queries:</h3>
              <ul>
                <li>"What is our gross profit for March 2024?"</li>
                <li>"Show total revenue this year"</li>
                <li>"What are our expenses for last quarter?"</li>
              </ul>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <h3>Time Series:</h3>
              <ul>
                <li>"Show monthly revenue trend for 2024"</li>
                <li>"Display quarterly profit over time"</li>
                <li>"Revenue by month for this year"</li>
              </ul>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <h3>Comparisons:</h3>
              <ul>
                <li>"Compare revenue vs expenses for this year"</li>
                <li>"Show profit by customer"</li>
                <li>"Compare monthly sales trends"</li>
              </ul>
            </div>

            <div style={{ marginBottom: '16px' }}>
              <h3>Aggregations:</h3>
              <ul>
                <li>"Top 5 customers by revenue"</li>
                <li>"Show total quantity by month"</li>
                <li>"Average sale price per kg"</li>
              </ul>
            </div>

            <div style={{ textAlign: 'center', marginTop: '24px' }}>
              <button
                onClick={() => setShowHelp(false)}
                style={{
                  backgroundColor: '#1976d2',
                  color: 'white',
                  border: 'none',
                  padding: '12px 24px',
                  borderRadius: '4px',
                  cursor: 'pointer',
                  fontSize: '16px'
                }}
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default EnhancedBIChat;
