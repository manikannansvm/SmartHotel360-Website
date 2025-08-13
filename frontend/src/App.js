import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import axios from 'axios';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Dashboard Component
const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [recentExecutions, setRecentExecutions] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, executionsRes] = await Promise.all([
          axios.get(`${API}/dashboard/stats`),
          axios.get(`${API}/test-executions`)
        ]);
        setStats(statsRes.data);
        setRecentExecutions(executionsRes.data.slice(0, 5));
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      }
    };
    fetchData();
  }, []);

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 rounded-lg p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Test Automation Dashboard</h1>
        <p className="text-blue-100">Industrial Testing & Protocol Simulation Platform</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Test Suites</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.total_suites}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border p-6">
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Test Cases</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.total_cases}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border p-6">
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Devices</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.total_devices}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border p-6">
          <div className="flex items-center">
            <div className="p-2 bg-orange-100 rounded-lg">
              <svg className="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Executions</p>
              <p className="text-2xl font-semibold text-gray-900">{stats.execution_stats.total}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Execution Status */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Execution Status</h3>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Completed</span>
              <span className="text-sm font-medium text-green-600">{stats.execution_stats.completed}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Failed</span>
              <span className="text-sm font-medium text-red-600">{stats.execution_stats.failed}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-sm text-gray-600">Running</span>
              <span className="text-sm font-medium text-blue-600">{stats.execution_stats.running}</span>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Executions</h3>
          <div className="space-y-3">
            {recentExecutions.length > 0 ? (
              recentExecutions.map((execution) => (
                <div key={execution.id} className="flex justify-between items-center py-2 border-b border-gray-100 last:border-b-0">
                  <div>
                    <p className="text-sm font-medium text-gray-900">Test Execution</p>
                    <p className="text-xs text-gray-500">{new Date(execution.started_at).toLocaleString()}</p>
                  </div>
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    execution.status === 'completed' ? 'bg-green-100 text-green-800' :
                    execution.status === 'failed' ? 'bg-red-100 text-red-800' :
                    execution.status === 'running' ? 'bg-blue-100 text-blue-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {execution.status}
                  </span>
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-500">No recent executions</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// Test Suite Manager Component
const TestSuiteManager = () => {
  const [suites, setSuites] = useState([]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newSuite, setNewSuite] = useState({ name: '', description: '', tags: {} });

  useEffect(() => {
    fetchSuites();
  }, []);

  const fetchSuites = async () => {
    try {
      const response = await axios.get(`${API}/test-suites`);
      setSuites(response.data);
    } catch (error) {
      console.error('Error fetching test suites:', error);
    }
  };

  const createSuite = async () => {
    try {
      await axios.post(`${API}/test-suites`, newSuite);
      setNewSuite({ name: '', description: '', tags: {} });
      setShowCreateForm(false);
      fetchSuites();
    } catch (error) {
      console.error('Error creating test suite:', error);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-900">Test Suite Manager</h2>
        <button
          onClick={() => setShowCreateForm(true)}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
        >
          Create New Suite
        </button>
      </div>

      {showCreateForm && (
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold mb-4">Create New Test Suite</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
              <input
                type="text"
                value={newSuite.name}
                onChange={(e) => setNewSuite({ ...newSuite, name: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="SCADA System Tests"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
              <input
                type="text"
                value={newSuite.description}
                onChange={(e) => setNewSuite({ ...newSuite, description: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Test suite for SCADA system validation"
              />
            </div>
          </div>
          <div className="flex justify-end space-x-3 mt-4">
            <button
              onClick={() => setShowCreateForm(false)}
              className="px-4 py-2 text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              onClick={createSuite}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Create Suite
            </button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {suites.map((suite) => (
          <div key={suite.id} className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start mb-3">
              <h3 className="text-lg font-semibold text-gray-900">{suite.name}</h3>
              <span className="px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded-full">Active</span>
            </div>
            <p className="text-sm text-gray-600 mb-4">{suite.description || 'No description'}</p>
            <div className="flex justify-between items-center text-sm text-gray-500">
              <span>Created: {new Date(suite.created_at).toLocaleDateString()}</span>
              <Link
                to={`/test-cases?suite_id=${suite.id}`}
                className="text-blue-600 hover:text-blue-800"
              >
                View Tests →
              </Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// Test Case Builder Component
const TestCaseBuilder = () => {
  const [testCases, setTestCases] = useState([]);
  const [suites, setSuites] = useState([]);
  const [devices, setDevices] = useState([]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newTestCase, setNewTestCase] = useState({
    name: '',
    description: '',
    suite_id: '',
    test_steps: [],
    tags: {}
  });

  const location = useLocation();
  const params = new URLSearchParams(location.search);
  const suiteId = params.get('suite_id');

  useEffect(() => {
    fetchData();
  }, [suiteId]);

  const fetchData = async () => {
    try {
      const [casesRes, suitesRes, devicesRes] = await Promise.all([
        axios.get(`${API}/test-cases${suiteId ? `?suite_id=${suiteId}` : ''}`),
        axios.get(`${API}/test-suites`),
        axios.get(`${API}/devices`)
      ]);
      setTestCases(casesRes.data);
      setSuites(suitesRes.data);
      setDevices(devicesRes.data);
      
      if (suiteId) {
        setNewTestCase(prev => ({ ...prev, suite_id: suiteId }));
      }
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  };

  const addTestStep = () => {
    const newStep = {
      step_id: Date.now().toString(),
      step_type: 'api_call',
      parameters: {},
      timeout: 30,
      order: newTestCase.test_steps.length
    };
    setNewTestCase({
      ...newTestCase,
      test_steps: [...newTestCase.test_steps, newStep]
    });
  };

  const updateTestStep = (index, field, value) => {
    const updatedSteps = [...newTestCase.test_steps];
    updatedSteps[index] = { ...updatedSteps[index], [field]: value };
    setNewTestCase({ ...newTestCase, test_steps: updatedSteps });
  };

  const removeTestStep = (index) => {
    const updatedSteps = newTestCase.test_steps.filter((_, i) => i !== index);
    setNewTestCase({ ...newTestCase, test_steps: updatedSteps });
  };

  const createTestCase = async () => {
    try {
      await axios.post(`${API}/test-cases`, newTestCase);
      setNewTestCase({
        name: '',
        description: '',
        suite_id: suiteId || '',
        test_steps: [],
        tags: {}
      });
      setShowCreateForm(false);
      fetchData();
    } catch (error) {
      console.error('Error creating test case:', error);
    }
  };

  const executeTestCase = async (caseId) => {
    try {
      await axios.post(`${API}/test-executions`, {
        test_case_ids: [caseId],
        parallel_execution: false
      });
      alert('Test execution started!');
    } catch (error) {
      console.error('Error executing test case:', error);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Test Case Builder</h2>
          {suiteId && (
            <p className="text-sm text-gray-600 mt-1">
              Suite: {suites.find(s => s.id === suiteId)?.name || 'Unknown'}
            </p>
          )}
        </div>
        <button
          onClick={() => setShowCreateForm(true)}
          className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
        >
          Create Test Case
        </button>
      </div>

      {showCreateForm && (
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold mb-4">Create New Test Case</h3>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Name</label>
              <input
                type="text"
                value={newTestCase.name}
                onChange={(e) => setNewTestCase({ ...newTestCase, name: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
                placeholder="Energy Meter Response Test"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Test Suite</label>
              <select
                value={newTestCase.suite_id}
                onChange={(e) => setNewTestCase({ ...newTestCase, suite_id: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
              >
                <option value="">Select a test suite</option>
                {suites.map((suite) => (
                  <option key={suite.id} value={suite.id}>{suite.name}</option>
                ))}
              </select>
            </div>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea
              value={newTestCase.description}
              onChange={(e) => setNewTestCase({ ...newTestCase, description: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
              rows={3}
              placeholder="Test case description..."
            />
          </div>

          {/* Test Steps Builder */}
          <div className="mb-6">
            <div className="flex justify-between items-center mb-3">
              <h4 className="text-md font-medium text-gray-900">Test Steps</h4>
              <button
                onClick={addTestStep}
                className="px-3 py-1 text-sm bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                Add Step
              </button>
            </div>
            
            <div className="space-y-3">
              {newTestCase.test_steps.map((step, index) => (
                <div key={step.step_id} className="border border-gray-200 rounded-lg p-4 bg-gray-50">
                  <div className="flex justify-between items-center mb-3">
                    <span className="text-sm font-medium text-gray-700">Step {index + 1}</span>
                    <button
                      onClick={() => removeTestStep(index)}
                      className="text-red-600 hover:text-red-800 text-sm"
                    >
                      Remove
                    </button>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">Step Type</label>
                      <select
                        value={step.step_type}
                        onChange={(e) => updateTestStep(index, 'step_type', e.target.value)}
                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded"
                      >
                        <option value="api_call">API Call</option>
                        <option value="device_read">Device Read</option>
                        <option value="device_write">Device Write</option>
                        <option value="assertion">Assertion</option>
                        <option value="delay">Delay</option>
                      </select>
                    </div>
                    
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">Device</label>
                      <select
                        value={step.device_id || ''}
                        onChange={(e) => updateTestStep(index, 'device_id', e.target.value)}
                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded"
                      >
                        <option value="">Select device</option>
                        {devices.map((device) => (
                          <option key={device.id} value={device.id}>{device.name}</option>
                        ))}
                      </select>
                    </div>
                    
                    <div>
                      <label className="block text-xs font-medium text-gray-600 mb-1">Timeout (s)</label>
                      <input
                        type="number"
                        value={step.timeout}
                        onChange={(e) => updateTestStep(index, 'timeout', parseInt(e.target.value))}
                        className="w-full px-2 py-1 text-sm border border-gray-300 rounded"
                        min="1"
                        max="300"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end space-x-3">
            <button
              onClick={() => setShowCreateForm(false)}
              className="px-4 py-2 text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              onClick={createTestCase}
              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              disabled={!newTestCase.name || !newTestCase.suite_id}
            >
              Create Test Case
            </button>
          </div>
        </div>
      )}

      {/* Test Cases List */}
      <div className="space-y-4">
        {testCases.map((testCase) => (
          <div key={testCase.id} className="bg-white rounded-lg shadow-sm border p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{testCase.name}</h3>
                <p className="text-sm text-gray-600 mb-3">{testCase.description || 'No description'}</p>
                <div className="flex items-center space-x-4 text-sm text-gray-500">
                  <span>{testCase.test_steps.length} steps</span>
                  <span>Created: {new Date(testCase.created_at).toLocaleDateString()}</span>
                  {testCase.dependencies.length > 0 && (
                    <span>{testCase.dependencies.length} dependencies</span>
                  )}
                </div>
              </div>
              <div className="flex space-x-2">
                <button
                  onClick={() => executeTestCase(testCase.id)}
                  className="px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700"
                >
                  Execute
                </button>
                <button className="px-3 py-1 text-gray-600 border border-gray-300 text-sm rounded hover:bg-gray-50">
                  Edit
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

// Device Manager Component
const DeviceManager = () => {
  const [devices, setDevices] = useState([]);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newDevice, setNewDevice] = useState({
    name: '',
    protocol_type: 'rest_api',
    connection_params: {},
    description: ''
  });

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      const response = await axios.get(`${API}/devices`);
      setDevices(response.data);
    } catch (error) {
      console.error('Error fetching devices:', error);
    }
  };

  const createDevice = async () => {
    try {
      await axios.post(`${API}/devices`, newDevice);
      setNewDevice({
        name: '',
        protocol_type: 'rest_api',
        connection_params: {},
        description: ''
      });
      setShowCreateForm(false);
      fetchDevices();
    } catch (error) {
      console.error('Error creating device:', error);
    }
  };

  const protocolOptions = [
    { value: 'rest_api', label: 'REST API', icon: '🌐' },
    { value: 'soap_api', label: 'SOAP API', icon: '🧼' },
    { value: 'mqtt', label: 'MQTT', icon: '📡' },
    { value: 'opc_ua', label: 'OPC UA', icon: '🏭' },
    { value: 'modbus_tcp', label: 'Modbus/TCP', icon: '🔌' }
  ];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-900">Device & Protocol Manager</h2>
        <button
          onClick={() => setShowCreateForm(true)}
          className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
        >
          Add Device
        </button>
      </div>

      {showCreateForm && (
        <div className="bg-white rounded-lg shadow-sm border p-6">
          <h3 className="text-lg font-semibold mb-4">Add New Device</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Device Name</label>
              <input
                type="text"
                value={newDevice.name}
                onChange={(e) => setNewDevice({ ...newDevice, name: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="Energy Meter #1"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Protocol Type</label>
              <select
                value={newDevice.protocol_type}
                onChange={(e) => setNewDevice({ ...newDevice, protocol_type: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              >
                {protocolOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.icon} {option.label}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <div className="mt-4">
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea
              value={newDevice.description}
              onChange={(e) => setNewDevice({ ...newDevice, description: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500"
              rows={3}
              placeholder="Device description and configuration notes..."
            />
          </div>
          <div className="flex justify-end space-x-3 mt-4">
            <button
              onClick={() => setShowCreateForm(false)}
              className="px-4 py-2 text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              Cancel
            </button>
            <button
              onClick={createDevice}
              className="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700"
            >
              Add Device
            </button>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {devices.map((device) => {
          const protocolInfo = protocolOptions.find(p => p.value === device.protocol_type);
          return (
            <div key={device.id} className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow">
              <div className="flex justify-between items-start mb-3">
                <div className="flex items-center">
                  <span className="text-2xl mr-2">{protocolInfo?.icon || '📱'}</span>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{device.name}</h3>
                    <p className="text-sm text-gray-500">{protocolInfo?.label}</p>
                  </div>
                </div>
                <span className={`px-2 py-1 text-xs rounded-full ${
                  device.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {device.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>
              <p className="text-sm text-gray-600 mb-4">{device.description || 'No description'}</p>
              <div className="flex justify-between items-center">
                <button className="text-purple-600 hover:text-purple-800 text-sm">
                  Configure
                </button>
                <button className="text-blue-600 hover:text-blue-800 text-sm">
                  Test Connection
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// Navigation Component
const Navigation = () => {
  const location = useLocation();
  
  const isActive = (path) => {
    return location.pathname === path;
  };

  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex">
            <div className="flex-shrink-0 flex items-center">
              <h1 className="text-xl font-bold text-gray-900">TAFA</h1>
              <span className="ml-2 text-sm text-gray-500">Test Automation Platform</span>
            </div>
            <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
              <Link
                to="/"
                className={`${isActive('/') ? 'border-blue-500 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'} whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm transition-colors`}
              >
                Dashboard
              </Link>
              <Link
                to="/test-suites"
                className={`${isActive('/test-suites') ? 'border-blue-500 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'} whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm transition-colors`}
              >
                Test Suites
              </Link>
              <Link
                to="/test-cases"
                className={`${isActive('/test-cases') ? 'border-blue-500 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'} whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm transition-colors`}
              >
                Test Cases
              </Link>
              <Link
                to="/devices"
                className={`${isActive('/devices') ? 'border-blue-500 text-gray-900' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'} whitespace-nowrap py-2 px-1 border-b-2 font-medium text-sm transition-colors`}
              >
                Devices
              </Link>
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
};

// Main App Component
function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navigation />
        <main className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/test-suites" element={<TestSuiteManager />} />
            <Route path="/test-cases" element={<TestCaseBuilder />} />
            <Route path="/devices" element={<DeviceManager />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;