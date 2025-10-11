import React, { useState, useRef, useEffect } from 'react';
import { Card, Button, Modal, Loading } from '../common';
import Input from '../common/Input';
import './BIChat.css';

const BIChat = ({ user }) => {
    const [messages, setMessages] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const [showScenarioModal, setShowScenarioModal] = useState(false);
    const [showDrillModal, setShowDrillModal] = useState(false);
    const [selectedData, setSelectedData] = useState(null);
    const [scenarioForm, setScenarioForm] = useState({
        laborCostChange: 0,
        materialCostChange: 0,
        salePriceChange: 0,
        target: 'Net_Profit'
    });
    
    const messagesEndRef = useRef(null);
    const inputRef = useRef(null);

    // Initialize session
    useEffect(() => {
        const newSessionId = `session_${user?.id || 'anonymous'}_${Date.now()}`;
        setSessionId(newSessionId);
        
        // Add welcome message
        setMessages([{
            id: 1,
            type: 'bot',
            content: `Hello! I'm your BI assistant. I can help you with:
• KPI queries: "What is our net profit for March 2024?"
• Sales forecasts: "What is the 3-month sales forecast?"
• What-if scenarios: "What if we increase labor cost by 10%?"
• Anomaly explanations: "Explain the recent cost anomalies"

I only use actual data from your system and never make up information.`,
            timestamp: new Date(),
            sources: [],
            modelVersion: '1.0',
            confidence: 1.0
        }]);
    }, [user]);

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    // Focus input on mount
    useEffect(() => {
        inputRef.current?.focus();
    }, []);

    const sendMessage = async () => {
        const messageText = inputRef.current?.value?.trim();
        if (!messageText || isLoading) return;

        const userMessage = {
            id: Date.now(),
            type: 'user',
            content: messageText,
            timestamp: new Date()
        };

        setMessages(prev => [...prev, userMessage]);
        
        // Clear input immediately
        if (inputRef.current) {
            inputRef.current.value = '';
        }
        
        setIsLoading(true);

        try {
            const response = await fetch('/api/v1/chatbot/chat/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`,
                },
                body: JSON.stringify({
                    user_id: user?.id || 'anonymous',
                    session_id: sessionId,
                    message: messageText
                })
            });

            if (!response.ok) {
                throw new Error('Failed to get response');
            }

            const data = await response.json();

            // Extract optional visualization/table content
            const visual = Array.isArray(data.visualizations) && data.visualizations.length > 0 ? data.visualizations[0] : null;
            const table = Array.isArray(data.tables) && data.tables.length > 0 ? data.tables[0] : null;

            const botMessage = {
                id: Date.now() + 1,
                type: 'bot',
                content: data.reply,
                timestamp: new Date(),
                sources: data.sources || [],
                modelVersion: data.model_version || '1.0',
                confidence: data.confidence || 0.0,
                intent: data.intent || 'general',
                processingTime: data.processing_time || 0,
                visualization: visual,
                table: table
            };

            setMessages(prev => [...prev, botMessage]);

        } catch (error) {
            console.error('Error sending message:', error);
            const errorMessage = {
                id: Date.now() + 1,
                type: 'bot',
                content: 'Sorry, I encountered an error. Please try again.',
                timestamp: new Date(),
                sources: [],
                modelVersion: '1.0',
                confidence: 0.0,
                isError: true
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    };

    const runScenario = async () => {
        setIsLoading(true);
        try {
            const changes = {};
            if (scenarioForm.laborCostChange !== 0) {
                changes['Labor_Expense_pct'] = scenarioForm.laborCostChange;
            }
            if (scenarioForm.materialCostChange !== 0) {
                changes['Material_Cost_pct'] = scenarioForm.materialCostChange;
            }
            if (scenarioForm.salePriceChange !== 0) {
                changes['Sale_Price_pct'] = scenarioForm.salePriceChange;
            }

            const response = await fetch('/api/v1/ml/whatif/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`,
                },
                body: JSON.stringify({
                    changes: changes,
                    target: scenarioForm.target
                })
            });

            if (!response.ok) {
                throw new Error('Failed to run scenario');
            }

            const data = await response.json();
            
            const scenarioMessage = {
                id: Date.now(),
                type: 'bot',
                content: `Scenario Analysis Results:
• Baseline: ZAR ${data.baseline?.value?.toLocaleString() || 'N/A'}
• Scenario: ZAR ${data.scenario?.value?.toLocaleString() || 'N/A'}
• Change: ${data.delta?.percentage?.toFixed(1) || 'N/A'}%
• Model: v${data.model_version || '1.0'}
• Confidence: ${(data.confidence * 100).toFixed(0)}%`,
                timestamp: new Date(),
                sources: [`/api/whatif:target=${scenarioForm.target}`],
                modelVersion: data.model_version || '1.0',
                confidence: data.confidence || 0.0,
                isScenario: true
            };

            setMessages(prev => [...prev, scenarioMessage]);
            setShowScenarioModal(false);
            setScenarioForm({
                laborCostChange: 0,
                materialCostChange: 0,
                salePriceChange: 0,
                target: 'Net_Profit'
            });

        } catch (error) {
            console.error('Error running scenario:', error);
            const errorMessage = {
                id: Date.now(),
                type: 'bot',
                content: 'Sorry, I encountered an error running the scenario. Please try again.',
                timestamp: new Date(),
                sources: [],
                modelVersion: '1.0',
                confidence: 0.0,
                isError: true
            };
            setMessages(prev => [...prev, errorMessage]);
        } finally {
            setIsLoading(false);
        }
    };

    const drillIntoData = (data) => {
        setSelectedData(data);
        setShowDrillModal(true);
    };

    const formatConfidence = (confidence) => {
        const percentage = Math.round(confidence * 100);
        if (percentage >= 80) return { text: `${percentage}%`, color: 'green' };
        if (percentage >= 60) return { text: `${percentage}%`, color: 'orange' };
        return { text: `${percentage}%`, color: 'red' };
    };

    const renderMessage = (message) => {
        const confidence = formatConfidence(message.confidence);
        
        return (
            <div key={message.id} className={`chat-message ${message.type}`}>
                <div className="message-content">
                    <div className="message-text">{message.content}</div>
                    
                    <div className="message-metadata">
                        <span className="model-version">Model v{message.modelVersion}</span>
                        <span className="confidence" style={{ color: confidence.color }}>
                            Confidence: {confidence.text}
                        </span>
                        {message.processingTime && (
                            <span className="processing-time">
                                {message.processingTime.toFixed(2)}s
                            </span>
                        )}
                    </div>
                    
                    {message.sources && message.sources.length > 0 && (
                        <div className="message-sources">
                            <strong>Data Sources:</strong>
                            <ul>
                                {message.sources.map((source, index) => (
                                    <li key={index}>
                                        <span className="source-item">{source}</span>
                                    </li>
                                ))}
                            </ul>
                        </div>
                    )}
                    
                    {message.type === 'bot' && !message.isError && (
                        <div className="message-actions">
                            {message.isScenario && (
                                <Button size="sm" variant="outline" onClick={() => drillIntoData(message)}>
                                    Drill
                                </Button>
                            )}
                            {message.intent === 'whatif' && (
                                <Button size="sm" variant="outline" onClick={() => setShowScenarioModal(true)}>
                                    Run Scenario
                                </Button>
                            )}
                        </div>
                    )}
                    
                    {/* Inline visualization if provided */}
                    {message.visualization?.success && message.visualization?.data?.image && (
                        <div className="message-chart">
                            <img
                                src={`data:image/png;base64,${message.visualization.data.image}`}
                                alt={message.visualization.title || 'Chart'}
                                style={{maxWidth: '100%', height: 'auto'}}
                            />
                        </div>
                    )}

                    <div className="message-timestamp">
                        {message.timestamp.toLocaleTimeString()}
                    </div>
                </div>
            </div>
        );
    };

    return (
        <div className="bi-chat-container">
            <Card className="chat-card">
                <div className="chat-header">
                    <h3>BI Assistant</h3>
                </div>
                
                <div className="chat-messages">
                    {messages.map(renderMessage)}
                    {isLoading && (
                        <div className="chat-message bot">
                            <div className="message-content">
                                <Loading size="small" />
                                <span>Thinking...</span>
                            </div>
                        </div>
                    )}
                    <div ref={messagesEndRef} />
                </div>
                
                <div className="chat-input">
                    <input
                        ref={inputRef}
                        type="text"
                        placeholder="Ask me about KPIs, forecasts, scenarios, or anomalies..."
                        disabled={isLoading}
                        className="chat-input-field"
                        onKeyPress={handleKeyPress}
                    />
                    <Button
                        onClick={sendMessage}
                        disabled={isLoading}
                        loading={isLoading}
                    >
                        Send
                    </Button>
                </div>
            </Card>

            {/* Scenario Modal */}
            <Modal
                isOpen={showScenarioModal}
                onClose={() => setShowScenarioModal(false)}
                title="Run What-If Scenario"
            >
                <div className="scenario-form">
                    <div className="form-group">
                        <label>Labor Cost Change (%)</label>
                        <Input
                            type="number"
                            value={scenarioForm.laborCostChange}
                            onChange={(e) => setScenarioForm(prev => ({
                                ...prev,
                                laborCostChange: parseFloat(e.target.value) || 0
                            }))}
                            placeholder="e.g., 10 for +10%"
                        />
                    </div>
                    
                    <div className="form-group">
                        <label>Material Cost Change (%)</label>
                        <Input
                            type="number"
                            value={scenarioForm.materialCostChange}
                            onChange={(e) => setScenarioForm(prev => ({
                                ...prev,
                                materialCostChange: parseFloat(e.target.value) || 0
                            }))}
                            placeholder="e.g., -5 for -5%"
                        />
                    </div>
                    
                    <div className="form-group">
                        <label>Sale Price Change (%)</label>
                        <Input
                            type="number"
                            value={scenarioForm.salePriceChange}
                            onChange={(e) => setScenarioForm(prev => ({
                                ...prev,
                                salePriceChange: parseFloat(e.target.value) || 0
                            }))}
                            placeholder="e.g., 5 for +5%"
                        />
                    </div>
                    
                    <div className="form-group">
                        <label>Target Metric</label>
                        <select
                            value={scenarioForm.target}
                            onChange={(e) => setScenarioForm(prev => ({
                                ...prev,
                                target: e.target.value
                            }))}
                        >
                            <option value="Net_Profit">Net Profit</option>
                            <option value="Revenue">Revenue</option>
                            <option value="Cost">Cost</option>
                            <option value="Sales">Sales</option>
                        </select>
                    </div>
                    
                    <div className="form-actions">
                        <Button onClick={runScenario} loading={isLoading}>
                            Run Scenario
                        </Button>
                        <Button variant="outline" onClick={() => setShowScenarioModal(false)}>
                            Cancel
                        </Button>
                    </div>
                </div>
            </Modal>

            {/* Drill Modal */}
            <Modal
                isOpen={showDrillModal}
                onClose={() => setShowDrillModal(false)}
                title="Data Drill-Down"
            >
                <div className="drill-content">
                    {selectedData && (
                        <>
                            <div className="drill-section">
                                <strong>Scenario Results</strong>
                                <p>{selectedData.content}</p>
                            </div>
                            
                            <div className="drill-section">
                                <strong>Model Information</strong>
                                <p>Version: {selectedData.modelVersion}</p>
                                <p>Confidence: {formatConfidence(selectedData.confidence).text}</p>
                                <p>Processing Time: {selectedData.processingTime?.toFixed(2)}s</p>
                            </div>
                            
                            <div className="drill-section">
                                <strong>Data Sources</strong>
                                <ul>
                                    {selectedData.sources?.map((source, index) => (
                                        <li key={index}>{source}</li>
                                    ))}
                                </ul>
                            </div>
                        </>
                    )}
                </div>
            </Modal>
        </div>
    );
};

export default BIChat;
