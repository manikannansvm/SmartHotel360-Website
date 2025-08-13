import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any

class TAFAAPITester:
    def __init__(self, base_url="https://appcraft-24.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_resources = {
            'test_suites': [],
            'test_cases': [],
            'devices': [],
            'simulators': []
        }

    def run_test(self, name: str, method: str, endpoint: str, expected_status: int, data: Dict[str, Any] = None, params: Dict[str, str] = None) -> tuple:
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {method} {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)
            else:
                raise ValueError(f"Unsupported method: {method}")

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_health_check(self):
        """Test health check endpoint"""
        return self.run_test("Health Check", "GET", "health", 200)

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        return self.run_test("Dashboard Stats", "GET", "dashboard/stats", 200)

    def test_test_suites_crud(self):
        """Test Test Suites CRUD operations"""
        print("\n📋 Testing Test Suites CRUD Operations")
        
        # Create test suite
        suite_data = {
            "name": "API Test Suite",
            "description": "Test suite created by automated testing",
            "tags": {"environment": "test", "type": "api"}
        }
        success, response = self.run_test("Create Test Suite", "POST", "test-suites", 200, suite_data)
        if not success:
            return False
        
        suite_id = response.get('id')
        if suite_id:
            self.created_resources['test_suites'].append(suite_id)
        
        # Get all test suites
        success, _ = self.run_test("Get All Test Suites", "GET", "test-suites", 200)
        if not success:
            return False
        
        # Get specific test suite
        if suite_id:
            success, _ = self.run_test("Get Test Suite by ID", "GET", f"test-suites/{suite_id}", 200)
            if not success:
                return False
            
            # Update test suite
            update_data = {
                "name": "Updated API Test Suite",
                "description": "Updated description"
            }
            success, _ = self.run_test("Update Test Suite", "PUT", f"test-suites/{suite_id}", 200, update_data)
            if not success:
                return False
        
        return True

    def test_devices_crud(self):
        """Test Device Configuration CRUD operations"""
        print("\n🔌 Testing Device Configuration CRUD Operations")
        
        # Create device
        device_data = {
            "name": "Test MQTT Device",
            "protocol_type": "mqtt",
            "connection_params": {
                "host": "localhost",
                "port": 1883,
                "topic": "test/energy"
            },
            "description": "Test device for automated testing"
        }
        success, response = self.run_test("Create Device", "POST", "devices", 200, device_data)
        if not success:
            return False
        
        device_id = response.get('id')
        if device_id:
            self.created_resources['devices'].append(device_id)
        
        # Get all devices
        success, _ = self.run_test("Get All Devices", "GET", "devices", 200)
        if not success:
            return False
        
        # Get specific device
        if device_id:
            success, _ = self.run_test("Get Device by ID", "GET", f"devices/{device_id}", 200)
            if not success:
                return False
            
            # Update device
            update_data = {
                "name": "Updated Test MQTT Device",
                "protocol_type": "mqtt",
                "connection_params": {
                    "host": "localhost",
                    "port": 1883,
                    "topic": "test/energy/updated"
                },
                "description": "Updated test device"
            }
            success, _ = self.run_test("Update Device", "PUT", f"devices/{device_id}", 200, update_data)
            if not success:
                return False
        
        return True

    def test_test_cases_crud(self):
        """Test Test Cases CRUD operations"""
        print("\n📝 Testing Test Cases CRUD Operations")
        
        # Need a test suite first
        if not self.created_resources['test_suites']:
            print("❌ No test suite available for test case creation")
            return False
        
        suite_id = self.created_resources['test_suites'][0]
        
        # Create test case
        test_case_data = {
            "suite_id": suite_id,
            "name": "API Test Case",
            "description": "Test case created by automated testing",
            "test_steps": [
                {
                    "step_type": "api_call",
                    "parameters": {"endpoint": "/test", "method": "GET"},
                    "timeout": 30,
                    "order": 0
                }
            ],
            "tags": {"type": "api", "priority": "high"}
        }
        success, response = self.run_test("Create Test Case", "POST", "test-cases", 200, test_case_data)
        if not success:
            return False
        
        case_id = response.get('id')
        if case_id:
            self.created_resources['test_cases'].append(case_id)
        
        # Get all test cases
        success, _ = self.run_test("Get All Test Cases", "GET", "test-cases", 200)
        if not success:
            return False
        
        # Get test cases by suite
        success, _ = self.run_test("Get Test Cases by Suite", "GET", "test-cases", 200, params={"suite_id": suite_id})
        if not success:
            return False
        
        # Get specific test case
        if case_id:
            success, _ = self.run_test("Get Test Case by ID", "GET", f"test-cases/{case_id}", 200)
            if not success:
                return False
        
        return True

    def test_test_execution(self):
        """Test Test Execution workflow"""
        print("\n🚀 Testing Test Execution Workflow")
        
        if not self.created_resources['test_cases']:
            print("❌ No test case available for execution")
            return False
        
        case_id = self.created_resources['test_cases'][0]
        
        # Start test execution
        execution_data = {
            "test_case_ids": [case_id],
            "parallel_execution": False
        }
        success, response = self.run_test("Start Test Execution", "POST", "test-executions", 200, execution_data)
        if not success:
            return False
        
        execution_ids = response.get('execution_ids', [])
        
        # Get all test executions
        success, _ = self.run_test("Get All Test Executions", "GET", "test-executions", 200)
        if not success:
            return False
        
        # Get specific test execution
        if execution_ids:
            execution_id = execution_ids[0]
            success, _ = self.run_test("Get Test Execution by ID", "GET", f"test-executions/{execution_id}", 200)
            if not success:
                return False
            
            # Get test results
            success, _ = self.run_test("Get Test Results", "GET", f"test-executions/{execution_id}/results", 200)
            if not success:
                return False
        
        return True

    def test_protocol_simulators(self):
        """Test Protocol Simulator endpoints"""
        print("\n🔧 Testing Protocol Simulator Operations")
        
        # Create MQTT simulator
        mqtt_simulator_data = {
            "id": "test_mqtt_sim",
            "protocol_type": "mqtt",
            "config": {
                "host": "localhost",
                "port": 1883,
                "client_id": "test_client"
            }
        }
        success, response = self.run_test("Create MQTT Simulator", "POST", "simulators", 200, mqtt_simulator_data)
        if success:
            self.created_resources['simulators'].append("test_mqtt_sim")
        
        # Create REST API simulator
        rest_simulator_data = {
            "id": "test_rest_sim",
            "protocol_type": "rest_api",
            "config": {
                "base_url": "http://localhost:8080",
                "timeout": 30
            }
        }
        success, response = self.run_test("Create REST API Simulator", "POST", "simulators", 200, rest_simulator_data)
        if success:
            self.created_resources['simulators'].append("test_rest_sim")
        
        # List all simulators
        success, _ = self.run_test("List All Simulators", "GET", "simulators", 200)
        if not success:
            return False
        
        # Test MQTT energy meter simulation
        if "test_mqtt_sim" in self.created_resources['simulators']:
            success, _ = self.run_test("Simulate MQTT Energy Meter", "POST", "simulate/mqtt/test_mqtt_sim/energy-meter", 200)
        
        # Test REST API simulation
        if "test_rest_sim" in self.created_resources['simulators']:
            rest_request_data = {
                "method": "GET",
                "endpoint": "/api/test",
                "headers": {"Content-Type": "application/json"}
            }
            success, _ = self.run_test("Simulate REST API Request", "POST", "simulate/rest-api/test_rest_sim", 200, rest_request_data)
        
        return True

    def test_device_presets(self):
        """Test device presets endpoint"""
        return self.run_test("Get Device Presets", "GET", "device-presets", 200)

    def cleanup_resources(self):
        """Clean up created test resources"""
        print("\n🧹 Cleaning up test resources...")
        
        # Delete simulators
        for sim_id in self.created_resources['simulators']:
            self.run_test(f"Delete Simulator {sim_id}", "DELETE", f"simulators/{sim_id}", 200)
        
        # Delete test cases
        for case_id in self.created_resources['test_cases']:
            self.run_test(f"Delete Test Case {case_id}", "DELETE", f"test-cases/{case_id}", 200)
        
        # Delete devices
        for device_id in self.created_resources['devices']:
            self.run_test(f"Delete Device {device_id}", "DELETE", f"devices/{device_id}", 200)
        
        # Delete test suites
        for suite_id in self.created_resources['test_suites']:
            self.run_test(f"Delete Test Suite {suite_id}", "DELETE", f"test-suites/{suite_id}", 200)

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting TAFA API Testing")
        print(f"Backend URL: {self.base_url}")
        print("=" * 60)
        
        # Test basic endpoints
        if not self.test_health_check()[0]:
            print("❌ Health check failed, stopping tests")
            return 1
        
        if not self.test_dashboard_stats()[0]:
            print("❌ Dashboard stats failed, stopping tests")
            return 1
        
        # Test CRUD operations
        if not self.test_test_suites_crud():
            print("❌ Test Suites CRUD failed")
            return 1
        
        if not self.test_devices_crud():
            print("❌ Devices CRUD failed")
            return 1
        
        if not self.test_test_cases_crud():
            print("❌ Test Cases CRUD failed")
            return 1
        
        if not self.test_test_execution():
            print("❌ Test Execution failed")
            return 1
        
        # Test protocol simulators
        if not self.test_protocol_simulators():
            print("❌ Protocol Simulators failed")
            return 1
        
        # Test device presets
        if not self.test_device_presets()[0]:
            print("❌ Device Presets failed")
            return 1
        
        # Cleanup
        self.cleanup_resources()
        
        # Print results
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print(f"❌ {self.tests_run - self.tests_passed} tests failed")
            return 1

def main():
    tester = TAFAAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())