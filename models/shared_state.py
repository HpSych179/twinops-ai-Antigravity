from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field

class CoachInfo(BaseModel):
    coach_id: str
    coach_type: str = "Unknown"
    manufacture_year: int = 2020
    max_capacity: int = 72
    status: str = "Active"

class SensorReading(BaseModel):
    temperature: float      # In Celsius
    vibration: float        # In mm/s (RMS)
    runtime_hours: float    # Cumulative hours of operation
    humidity: float         # Relative Humidity %
    passenger_load: int     # Passenger count inside the coach

class MaintenanceRecord(BaseModel):
    record_id: str
    coach_id: str
    date: str
    type: str
    parts_replaced: Optional[str] = "None"
    notes: Optional[str] = ""

class FaultRecord(BaseModel):
    fault_id: str
    coach_id: str
    date: str
    symptom: str
    severity: str
    action_taken: Optional[str] = "None"

class DigitalTwinState(BaseModel):
    # Inputs
    coach_id: str
    sensor_reading: SensorReading
    
    # Retrieved Database Data
    coach_info: Optional[CoachInfo] = None
    maintenance_history: List[MaintenanceRecord] = Field(default_factory=list)
    fault_history: List[FaultRecord] = Field(default_factory=list)
    
    # Intermediate observations & calculations
    sensor_anomalies: List[str] = Field(default_factory=list)
    sensor_status: str = "Normal"  # Normal, Warning, Critical
    
    environmental_risk_level: str = "Low"  # Low, Medium, High
    environmental_observations: List[str] = Field(default_factory=list)
    environmental_wear_multiplier: float = 1.0
    
    predictive_health_score: float = 100.0  # 0 to 100
    remaining_useful_life_days: int = 180    # Days until maintenance required
    maintenance_priority: str = "Low"       # Low, Medium, High, Immediate
    predictive_observations: List[str] = Field(default_factory=list)
    
    safety_status: str = "Safe"              # Safe, Warning, Critical
    safety_recommendations: List[str] = Field(default_factory=list)
    should_continue_operation: bool = True
    
    # Execution Tracking
    agent_observations: Dict[str, Any] = Field(default_factory=dict)
    execution_logs: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Outputs
    final_report_markdown: Optional[str] = None
