"""
Protocol Simulators for Industrial Testing
Supports OPC UA, MQTT, Modbus/TCP, REST/SOAP APIs
"""

import asyncio
import json
import time
import random
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime, timezone

# Import protocol libraries
try:
    import paho.mqtt.client as mqtt
    from asyncua import Client as OPCUAClient, Server as OPCUAServer, ua
    from pymodbus.client import ModbusTcpClient
    from pymodbus.server import StartTcpServer
    from pymodbus.device import ModbusDeviceIdentification
    from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
    import aiohttp
except ImportError as e:
    logging.warning(f"Some protocol libraries not available: {e}")
    # Continue with simulation even if libraries are missing

logger = logging.getLogger(__name__)

class ProtocolSimulator:
    """Base class for protocol simulators"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.is_running = False
        self.last_activity = None
        
    async def start(self):
        """Start the simulator"""
        self.is_running = True
        self.last_activity = datetime.now(timezone.utc)
        
    async def stop(self):
        """Stop the simulator"""
        self.is_running = False
        
    async def simulate_data(self) -> Dict[str, Any]:
        """Generate simulated data"""
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "simulator": self.__class__.__name__,
            "status": "active" if self.is_running else "inactive"
        }

class RESTAPISimulator(ProtocolSimulator):
    """Simulates REST API endpoints for testing"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.endpoint_url = config.get('endpoint_url', 'http://localhost:8080/api/test')
        self.method = config.get('method', 'GET')
        self.headers = config.get('headers', {})
        self.response_data = config.get('response_data', {})
        
    async def simulate_request(self, payload: Optional[Dict] = None) -> Dict[str, Any]:
        """Simulate an API request"""
        try:
            # Simulate network delay
            await asyncio.sleep(random.uniform(0.1, 0.5))
            
            # Generate response data
            simulated_response = {
                "status": "success",
                "method": self.method,
                "endpoint": self.endpoint_url,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "data": self.response_data,
                "request_payload": payload,
                "response_time_ms": random.randint(50, 300),
                "status_code": 200
            }
            
            # Simulate occasional errors
            if random.random() < 0.05:  # 5% error rate
                simulated_response.update({
                    "status": "error",
                    "status_code": random.choice([404, 500, 503]),
                    "error_message": "Simulated error condition"
                })
            
            self.last_activity = datetime.now(timezone.utc)
            return simulated_response
            
        except Exception as e:
            logger.error(f"REST API simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }

class MQTTSimulator(ProtocolSimulator):
    """Simulates MQTT broker and message publishing"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.broker_host = config.get('broker_host', 'localhost')
        self.broker_port = config.get('broker_port', 1883)
        self.topic = config.get('topic', 'test/energy/meter')
        self.client_id = config.get('client_id', f'simulator_{int(time.time())}')
        self.client = None
        self.published_messages = []
        
    async def start(self):
        """Start MQTT client simulation"""
        await super().start()
        try:
            # Simulate MQTT client without actual connection
            logger.info(f"MQTT Simulator started for topic: {self.topic}")
            return True
        except Exception as e:
            logger.error(f"Failed to start MQTT simulator: {e}")
            return False
            
    async def publish_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate publishing an MQTT message"""
        try:
            # Add timestamp and metadata
            message_data = {
                **message,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "topic": self.topic,
                "qos": 1,
                "retained": False
            }
            
            # Simulate publish delay
            await asyncio.sleep(random.uniform(0.01, 0.1))
            
            # Store message
            self.published_messages.append(message_data)
            
            # Keep only last 100 messages
            if len(self.published_messages) > 100:
                self.published_messages = self.published_messages[-100:]
            
            self.last_activity = datetime.now(timezone.utc)
            
            return {
                "status": "published",
                "topic": self.topic,
                "message_id": len(self.published_messages),
                "payload_size": len(json.dumps(message_data)),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"MQTT publish simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    async def simulate_energy_meter_data(self) -> Dict[str, Any]:
        """Simulate energy meter data via MQTT"""
        meter_data = {
            "meter_id": f"EM_{random.randint(1, 10):03d}",
            "voltage": round(random.uniform(220, 240), 2),
            "current": round(random.uniform(10, 50), 2),
            "power": round(random.uniform(2000, 12000), 2),
            "energy_total": round(random.uniform(1000, 50000), 2),
            "frequency": round(random.uniform(49.8, 50.2), 2),
            "power_factor": round(random.uniform(0.85, 0.99), 3),
            "temperature": round(random.uniform(20, 45), 1),
            "status": random.choice(["normal", "warning", "alarm"])
        }
        
        return await self.publish_message(meter_data)

class OPCUASimulator(ProtocolSimulator):
    """Simulates OPC UA server and nodes"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.server_url = config.get('server_url', 'opc.tcp://localhost:4840')
        self.namespace = config.get('namespace', 'http://industrial.simulator')
        self.nodes = config.get('nodes', {})
        self.node_values = {}
        
    async def start(self):
        """Start OPC UA server simulation"""
        await super().start()
        try:
            # Initialize simulated node values
            for node_id, node_config in self.nodes.items():
                self.node_values[node_id] = {
                    "value": node_config.get('default_value', 0),
                    "timestamp": datetime.now(timezone.utc),
                    "quality": "Good",
                    "data_type": node_config.get('data_type', 'Double')
                }
            
            logger.info(f"OPC UA Simulator started with {len(self.nodes)} nodes")
            return True
        except Exception as e:
            logger.error(f"Failed to start OPC UA simulator: {e}")
            return False
    
    async def read_node(self, node_id: str) -> Dict[str, Any]:
        """Simulate reading an OPC UA node"""
        try:
            if node_id not in self.node_values:
                return {
                    "status": "error",
                    "error_message": f"Node {node_id} not found"
                }
            
            # Simulate read delay
            await asyncio.sleep(random.uniform(0.05, 0.2))
            
            # Update node value with some variation
            current_value = self.node_values[node_id]["value"]
            if isinstance(current_value, (int, float)):
                variation = random.uniform(-0.1, 0.1) * current_value
                new_value = current_value + variation
            else:
                new_value = current_value
                
            self.node_values[node_id].update({
                "value": new_value,
                "timestamp": datetime.now(timezone.utc),
                "quality": "Good"
            })
            
            self.last_activity = datetime.now(timezone.utc)
            
            return {
                "status": "success",
                "node_id": node_id,
                "value": new_value,
                "timestamp": self.node_values[node_id]["timestamp"].isoformat(),
                "quality": "Good",
                "data_type": self.node_values[node_id]["data_type"]
            }
            
        except Exception as e:
            logger.error(f"OPC UA read simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    async def write_node(self, node_id: str, value: Any) -> Dict[str, Any]:
        """Simulate writing to an OPC UA node"""
        try:
            if node_id not in self.node_values:
                return {
                    "status": "error",
                    "error_message": f"Node {node_id} not found"
                }
            
            # Simulate write delay
            await asyncio.sleep(random.uniform(0.05, 0.2))
            
            # Update node value
            self.node_values[node_id].update({
                "value": value,
                "timestamp": datetime.now(timezone.utc),
                "quality": "Good"
            })
            
            self.last_activity = datetime.now(timezone.utc)
            
            return {
                "status": "success",
                "node_id": node_id,
                "written_value": value,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"OPC UA write simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }

class ModbusSimulator(ProtocolSimulator):
    """Simulates Modbus TCP device"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 502)
        self.unit_id = config.get('unit_id', 1)
        self.registers = {}
        self.coils = {}
        
        # Initialize default register values
        for i in range(100):
            self.registers[i] = random.randint(0, 65535)
            self.coils[i] = random.choice([True, False])
    
    async def start(self):
        """Start Modbus simulator"""
        await super().start()
        logger.info(f"Modbus TCP Simulator started on {self.host}:{self.port}")
        return True
    
    async def read_holding_registers(self, address: int, count: int = 1) -> Dict[str, Any]:
        """Simulate reading holding registers"""
        try:
            # Simulate read delay
            await asyncio.sleep(random.uniform(0.02, 0.1))
            
            values = []
            for i in range(address, address + count):
                if i in self.registers:
                    # Add some variation to simulate real device
                    variation = random.randint(-10, 10)
                    self.registers[i] = max(0, min(65535, self.registers[i] + variation))
                    values.append(self.registers[i])
                else:
                    values.append(0)
            
            self.last_activity = datetime.now(timezone.utc)
            
            return {
                "status": "success",
                "function_code": 3,
                "address": address,
                "count": count,
                "values": values,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Modbus read simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }
    
    async def write_holding_register(self, address: int, value: int) -> Dict[str, Any]:
        """Simulate writing to holding register"""
        try:
            # Simulate write delay
            await asyncio.sleep(random.uniform(0.02, 0.1))
            
            # Validate value range
            if not (0 <= value <= 65535):
                return {
                    "status": "error",
                    "error_message": f"Value {value} out of range (0-65535)"
                }
            
            self.registers[address] = value
            self.last_activity = datetime.now(timezone.utc)
            
            return {
                "status": "success",
                "function_code": 6,
                "address": address,
                "value": value,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"Modbus write simulation error: {e}")
            return {
                "status": "error",
                "error_message": str(e)
            }

class ProtocolSimulatorManager:
    """Manages all protocol simulators"""
    
    def __init__(self):
        self.simulators: Dict[str, ProtocolSimulator] = {}
        
    async def create_simulator(self, simulator_id: str, protocol_type: str, config: Dict[str, Any]) -> bool:
        """Create a new protocol simulator"""
        try:
            if protocol_type == "rest_api":
                simulator = RESTAPISimulator(config)
            elif protocol_type == "mqtt":
                simulator = MQTTSimulator(config)
            elif protocol_type == "opc_ua":
                simulator = OPCUASimulator(config)
            elif protocol_type == "modbus_tcp":
                simulator = ModbusSimulator(config)
            else:
                logger.error(f"Unsupported protocol type: {protocol_type}")
                return False
            
            await simulator.start()
            self.simulators[simulator_id] = simulator
            logger.info(f"Created {protocol_type} simulator: {simulator_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create simulator {simulator_id}: {e}")
            return False
    
    async def get_simulator(self, simulator_id: str) -> Optional[ProtocolSimulator]:
        """Get simulator by ID"""
        return self.simulators.get(simulator_id)
    
    async def stop_simulator(self, simulator_id: str) -> bool:
        """Stop and remove simulator"""
        if simulator_id in self.simulators:
            await self.simulators[simulator_id].stop()
            del self.simulators[simulator_id]
            logger.info(f"Stopped simulator: {simulator_id}")
            return True
        return False
    
    async def list_simulators(self) -> Dict[str, Dict[str, Any]]:
        """List all active simulators"""
        result = {}
        for sim_id, simulator in self.simulators.items():
            result[sim_id] = {
                "type": simulator.__class__.__name__,
                "is_running": simulator.is_running,
                "last_activity": simulator.last_activity.isoformat() if simulator.last_activity else None,
                "config": simulator.config
            }
        return result

# Global simulator manager instance
simulator_manager = ProtocolSimulatorManager()

# Industrial device presets
INDUSTRIAL_DEVICE_PRESETS = {
    "energy_meter": {
        "protocol_type": "mqtt",
        "config": {
            "topic": "energy/meter/data",
            "broker_host": "localhost",
            "broker_port": 1883
        },
        "description": "Industrial energy meter with MQTT interface"
    },
    "temperature_sensor": {
        "protocol_type": "modbus_tcp",
        "config": {
            "host": "localhost",
            "port": 502,
            "unit_id": 1
        },
        "description": "Temperature sensor with Modbus TCP interface"
    },
    "scada_hmi": {
        "protocol_type": "opc_ua",
        "config": {
            "server_url": "opc.tcp://localhost:4840",
            "nodes": {
                "ns=2;s=Temperature": {"data_type": "Double", "default_value": 25.0},
                "ns=2;s=Pressure": {"data_type": "Double", "default_value": 1013.25},
                "ns=2;s=FlowRate": {"data_type": "Double", "default_value": 100.0}
            }
        },
        "description": "SCADA HMI system with OPC UA interface"
    },
    "cloud_api": {
        "protocol_type": "rest_api",
        "config": {
            "endpoint_url": "https://api.industrial-cloud.com/v1/data",
            "method": "POST",
            "headers": {"Content-Type": "application/json"},
            "response_data": {"status": "success", "data_received": True}
        },
        "description": "Cloud API endpoint for data upload"
    }
}