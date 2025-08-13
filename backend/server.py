from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
import uuid
from datetime import datetime, timezone
from enum import Enum
import asyncio
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="Test Automation Functional Application", version="1.0.0")
api_router = APIRouter(prefix="/api")

# Enums
class ProtocolType(str, Enum):
    OPC_UA = "opc_ua"
    MQTT = "mqtt"
    MODBUS_TCP = "modbus_tcp"
    REST_API = "rest_api"
    SOAP_API = "soap_api"

class TestStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class AssertionType(str, Enum):
    EQUALS = "equals"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    TOLERANCE_BAND = "tolerance_band"
    TIME_BASED = "time_based"
    REGEX_MATCH = "regex_match"

# Database Models
class TestSuite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    tags: Dict[str, str] = Field(default_factory=dict)  # product_line, region, factory
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: Optional[str] = None

class DeviceConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    protocol_type: ProtocolType
    connection_params: Dict[str, Any] = Field(default_factory=dict)
    description: Optional[str] = None
    is_active: bool = True

class TestStepConfig(BaseModel):
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    step_type: str  # "api_call", "device_read", "device_write", "assertion", "delay"
    device_id: Optional[str] = None
    parameters: Dict[str, Any] = Field(default_factory=dict)
    expected_result: Optional[Dict[str, Any]] = None
    timeout: int = 30  # seconds
    order: int

class TestCase(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    suite_id: str
    name: str
    description: Optional[str] = None
    test_steps: List[TestStepConfig] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)  # test case IDs this depends on
    tags: Dict[str, str] = Field(default_factory=dict)
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AssertionRule(BaseModel):
    assertion_type: AssertionType
    field_path: str  # JSON path to the field to validate
    expected_value: Any
    tolerance: Optional[float] = None  # for tolerance_band assertions
    timeout_ms: Optional[int] = None  # for time_based assertions
    description: Optional[str] = None

class TestExecution(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    test_case_id: str
    suite_id: str
    status: TestStatus = TestStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    results: Dict[str, Any] = Field(default_factory=dict)
    logs: List[str] = Field(default_factory=list)
    error_message: Optional[str] = None
    execution_time_ms: Optional[int] = None

class TestResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    execution_id: str
    step_id: str
    step_type: str
    status: TestStatus
    actual_result: Optional[Dict[str, Any]] = None
    expected_result: Optional[Dict[str, Any]] = None
    assertion_results: List[Dict[str, Any]] = Field(default_factory=list)
    execution_time_ms: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    error_message: Optional[str] = None

# Request/Response Models
class TestSuiteCreate(BaseModel):
    name: str
    description: Optional[str] = None
    tags: Dict[str, str] = Field(default_factory=dict)

class TestSuiteUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[Dict[str, str]] = None

class TestCaseCreate(BaseModel):
    suite_id: str
    name: str
    description: Optional[str] = None
    test_steps: List[TestStepConfig] = Field(default_factory=list)
    dependencies: List[str] = Field(default_factory=list)
    tags: Dict[str, str] = Field(default_factory=dict)

class DeviceConfigCreate(BaseModel):
    name: str
    protocol_type: ProtocolType
    connection_params: Dict[str, Any] = Field(default_factory=dict)
    description: Optional[str] = None

class TestExecutionRequest(BaseModel):
    test_case_ids: List[str]
    suite_id: Optional[str] = None
    parallel_execution: bool = False

# Test Suite endpoints
@api_router.post("/test-suites", response_model=TestSuite)
async def create_test_suite(suite_data: TestSuiteCreate):
    suite = TestSuite(**suite_data.dict())
    result = await db.test_suites.insert_one(suite.dict())
    return suite

@api_router.get("/test-suites", response_model=List[TestSuite])
async def get_test_suites():
    suites = await db.test_suites.find().to_list(1000)
    return [TestSuite(**suite) for suite in suites]

@api_router.get("/test-suites/{suite_id}", response_model=TestSuite)
async def get_test_suite(suite_id: str):
    suite = await db.test_suites.find_one({"id": suite_id})
    if not suite:
        raise HTTPException(status_code=404, detail="Test suite not found")
    return TestSuite(**suite)

@api_router.put("/test-suites/{suite_id}", response_model=TestSuite)
async def update_test_suite(suite_id: str, suite_data: TestSuiteUpdate):
    update_data = {k: v for k, v in suite_data.dict().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    result = await db.test_suites.update_one(
        {"id": suite_id}, 
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Test suite not found")
    
    updated_suite = await db.test_suites.find_one({"id": suite_id})
    return TestSuite(**updated_suite)

@api_router.delete("/test-suites/{suite_id}")
async def delete_test_suite(suite_id: str):
    result = await db.test_suites.delete_one({"id": suite_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Test suite not found")
    return {"message": "Test suite deleted successfully"}

# Test Case endpoints
@api_router.post("/test-cases", response_model=TestCase)
async def create_test_case(case_data: TestCaseCreate):
    # Verify suite exists
    suite = await db.test_suites.find_one({"id": case_data.suite_id})
    if not suite:
        raise HTTPException(status_code=404, detail="Test suite not found")
    
    test_case = TestCase(**case_data.dict())
    result = await db.test_cases.insert_one(test_case.dict())
    return test_case

@api_router.get("/test-cases", response_model=List[TestCase])
async def get_test_cases(suite_id: Optional[str] = None):
    query = {"suite_id": suite_id} if suite_id else {}
    cases = await db.test_cases.find(query).to_list(1000)
    return [TestCase(**case) for case in cases]

@api_router.get("/test-cases/{case_id}", response_model=TestCase)
async def get_test_case(case_id: str):
    case = await db.test_cases.find_one({"id": case_id})
    if not case:
        raise HTTPException(status_code=404, detail="Test case not found")
    return TestCase(**case)

@api_router.put("/test-cases/{case_id}", response_model=TestCase)
async def update_test_case(case_id: str, case_data: TestCaseCreate):
    update_data = case_data.dict()
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    result = await db.test_cases.update_one(
        {"id": case_id}, 
        {"$set": update_data}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Test case not found")
    
    updated_case = await db.test_cases.find_one({"id": case_id})
    return TestCase(**updated_case)

@api_router.delete("/test-cases/{case_id}")
async def delete_test_case(case_id: str):
    result = await db.test_cases.delete_one({"id": case_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Test case not found")
    return {"message": "Test case deleted successfully"}

# Device Configuration endpoints
@api_router.post("/devices", response_model=DeviceConfig)
async def create_device(device_data: DeviceConfigCreate):
    device = DeviceConfig(**device_data.dict())
    result = await db.devices.insert_one(device.dict())
    return device

@api_router.get("/devices", response_model=List[DeviceConfig])
async def get_devices():
    devices = await db.devices.find().to_list(1000)
    return [DeviceConfig(**device) for device in devices]

@api_router.get("/devices/{device_id}", response_model=DeviceConfig)
async def get_device(device_id: str):
    device = await db.devices.find_one({"id": device_id})
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return DeviceConfig(**device)

@api_router.put("/devices/{device_id}", response_model=DeviceConfig)
async def update_device(device_id: str, device_data: DeviceConfigCreate):
    result = await db.devices.update_one(
        {"id": device_id}, 
        {"$set": device_data.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Device not found")
    
    updated_device = await db.devices.find_one({"id": device_id})
    return DeviceConfig(**updated_device)

@api_router.delete("/devices/{device_id}")
async def delete_device(device_id: str):
    result = await db.devices.delete_one({"id": device_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Device not found")
    return {"message": "Device deleted successfully"}

# Test Execution endpoints
@api_router.post("/test-executions", response_model=Dict[str, Any])
async def start_test_execution(execution_request: TestExecutionRequest, background_tasks: BackgroundTasks):
    execution_ids = []
    
    for case_id in execution_request.test_case_ids:
        # Verify test case exists
        test_case = await db.test_cases.find_one({"id": case_id})
        if not test_case:
            raise HTTPException(status_code=404, detail=f"Test case {case_id} not found")
        
        execution = TestExecution(
            test_case_id=case_id,
            suite_id=execution_request.suite_id or test_case["suite_id"]
        )
        
        await db.test_executions.insert_one(execution.dict())
        execution_ids.append(execution.id)
        
        # Add background task for test execution
        background_tasks.add_task(execute_test_case, execution.id, test_case)
    
    return {
        "execution_ids": execution_ids,
        "message": f"Started execution of {len(execution_ids)} test cases"
    }

@api_router.get("/test-executions", response_model=List[TestExecution])
async def get_test_executions(suite_id: Optional[str] = None, status: Optional[TestStatus] = None):
    query = {}
    if suite_id:
        query["suite_id"] = suite_id
    if status:
        query["status"] = status
    
    executions = await db.test_executions.find(query).sort("started_at", -1).to_list(1000)
    return [TestExecution(**execution) for execution in executions]

@api_router.get("/test-executions/{execution_id}", response_model=TestExecution)
async def get_test_execution(execution_id: str):
    execution = await db.test_executions.find_one({"id": execution_id})
    if not execution:
        raise HTTPException(status_code=404, detail="Test execution not found")
    return TestExecution(**execution)

@api_router.get("/test-executions/{execution_id}/results", response_model=List[TestResult])
async def get_test_results(execution_id: str):
    results = await db.test_results.find({"execution_id": execution_id}).to_list(1000)
    return [TestResult(**result) for result in results]

# Dashboard and statistics endpoints
@api_router.get("/dashboard/stats")
async def get_dashboard_stats():
    total_suites = await db.test_suites.count_documents({})
    total_cases = await db.test_cases.count_documents({})
    total_devices = await db.devices.count_documents({})
    
    # Get execution stats for last 30 days
    thirty_days_ago = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
    recent_executions = await db.test_executions.find({
        "started_at": {"$gte": thirty_days_ago}
    }).to_list(1000)
    
    execution_stats = {
        "total": len(recent_executions),
        "completed": len([e for e in recent_executions if e.get("status") == "completed"]),
        "failed": len([e for e in recent_executions if e.get("status") == "failed"]),
        "running": len([e for e in recent_executions if e.get("status") == "running"])
    }
    
    return {
        "total_suites": total_suites,
        "total_cases": total_cases,
        "total_devices": total_devices,
        "execution_stats": execution_stats
    }

# Import protocol simulators
from protocol_simulators import (
    simulator_manager, 
    INDUSTRIAL_DEVICE_PRESETS,
    RESTAPISimulator,
    MQTTSimulator,
    OPCUASimulator,
    ModbusSimulator
)

# Protocol simulation endpoints
@api_router.post("/simulators")
async def create_simulator(simulator_request: Dict[str, Any]):
    """Create a new protocol simulator"""
    simulator_id = simulator_request.get("id", str(uuid.uuid4()))
    protocol_type = simulator_request.get("protocol_type")
    config = simulator_request.get("config", {})
    
    if not protocol_type:
        raise HTTPException(status_code=400, detail="Protocol type is required")
    
    success = await simulator_manager.create_simulator(simulator_id, protocol_type, config)
    if success:
        return {"simulator_id": simulator_id, "status": "created", "protocol_type": protocol_type}
    else:
        raise HTTPException(status_code=500, detail="Failed to create simulator")

@api_router.get("/simulators")
async def list_simulators():
    """List all active simulators"""
    return await simulator_manager.list_simulators()

@api_router.delete("/simulators/{simulator_id}")
async def delete_simulator(simulator_id: str):
    """Stop and delete a simulator"""
    success = await simulator_manager.stop_simulator(simulator_id)
    if success:
        return {"message": "Simulator stopped successfully"}
    else:
        raise HTTPException(status_code=404, detail="Simulator not found")

@api_router.post("/simulate/rest-api/{simulator_id}")
async def simulate_rest_api(simulator_id: str, request_data: Dict[str, Any]):
    """Execute REST API simulation"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, RESTAPISimulator):
        raise HTTPException(status_code=404, detail="REST API simulator not found")
    
    result = await simulator.simulate_request(request_data)
    return result

@api_router.post("/simulate/mqtt/{simulator_id}")
async def simulate_mqtt_publish(simulator_id: str, message_data: Dict[str, Any]):
    """Simulate MQTT message publishing"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, MQTTSimulator):
        raise HTTPException(status_code=404, detail="MQTT simulator not found")
    
    result = await simulator.publish_message(message_data)
    return result

@api_router.post("/simulate/mqtt/{simulator_id}/energy-meter")
async def simulate_energy_meter_data(simulator_id: str):
    """Simulate energy meter data via MQTT"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, MQTTSimulator):
        raise HTTPException(status_code=404, detail="MQTT simulator not found")
    
    result = await simulator.simulate_energy_meter_data()
    return result

@api_router.post("/simulate/opc-ua/{simulator_id}/read")
async def simulate_opc_ua_read(simulator_id: str, read_request: Dict[str, Any]):
    """Simulate OPC UA node read"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, OPCUASimulator):
        raise HTTPException(status_code=404, detail="OPC UA simulator not found")
    
    node_id = read_request.get("node_id")
    if not node_id:
        raise HTTPException(status_code=400, detail="Node ID is required")
    
    result = await simulator.read_node(node_id)
    return result

@api_router.post("/simulate/opc-ua/{simulator_id}/write")
async def simulate_opc_ua_write(simulator_id: str, write_request: Dict[str, Any]):
    """Simulate OPC UA node write"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, OPCUASimulator):
        raise HTTPException(status_code=404, detail="OPC UA simulator not found")
    
    node_id = write_request.get("node_id")
    value = write_request.get("value")
    
    if not node_id or value is None:
        raise HTTPException(status_code=400, detail="Node ID and value are required")
    
    result = await simulator.write_node(node_id, value)
    return result

@api_router.post("/simulate/modbus/{simulator_id}/read")
async def simulate_modbus_read(simulator_id: str, read_request: Dict[str, Any]):
    """Simulate Modbus register read"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, ModbusSimulator):
        raise HTTPException(status_code=404, detail="Modbus simulator not found")
    
    address = read_request.get("address", 0)
    count = read_request.get("count", 1)
    
    result = await simulator.read_holding_registers(address, count)
    return result

@api_router.post("/simulate/modbus/{simulator_id}/write")
async def simulate_modbus_write(simulator_id: str, write_request: Dict[str, Any]):
    """Simulate Modbus register write"""
    simulator = await simulator_manager.get_simulator(simulator_id)
    if not simulator or not isinstance(simulator, ModbusSimulator):
        raise HTTPException(status_code=404, detail="Modbus simulator not found")
    
    address = write_request.get("address", 0)
    value = write_request.get("value", 0)
    
    result = await simulator.write_holding_register(address, value)
    return result

@api_router.get("/device-presets")
async def get_device_presets():
    """Get predefined industrial device configurations"""
    return INDUSTRIAL_DEVICE_PRESETS

# Background task for test execution
async def execute_test_case(execution_id: str, test_case: Dict[str, Any]):
    """Execute a test case in the background"""
    try:
        # Update execution status to running
        await db.test_executions.update_one(
            {"id": execution_id},
            {"$set": {
                "status": TestStatus.RUNNING,
                "started_at": datetime.now(timezone.utc)
            }}
        )
        
        # Execute test steps (simplified for now)
        for step in test_case.get("test_steps", []):
            step_result = TestResult(
                execution_id=execution_id,
                step_id=step["step_id"],
                step_type=step["step_type"],
                status=TestStatus.COMPLETED,
                execution_time_ms=100,  # Placeholder
                actual_result={"simulated": True}
            )
            await db.test_results.insert_one(step_result.dict())
        
        # Update execution status to completed
        await db.test_executions.update_one(
            {"id": execution_id},
            {"$set": {
                "status": TestStatus.COMPLETED,
                "completed_at": datetime.now(timezone.utc),
                "execution_time_ms": 1000  # Placeholder
            }}
        )
        
    except Exception as e:
        # Update execution status to failed
        await db.test_executions.update_one(
            {"id": execution_id},
            {"$set": {
                "status": TestStatus.FAILED,
                "completed_at": datetime.now(timezone.utc),
                "error_message": str(e)
            }}
        )

# Health check
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc)}

# Include router and middleware
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)