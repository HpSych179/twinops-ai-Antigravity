from typing import List
from models.shared_state import DigitalTwinState
from agents.base_agent import BaseAgent
from agents.identity_history import IdentityHistoryAgent
from agents.sensor_analysis import SensorAnalysisAgent
from agents.environmental_risk import EnvironmentalRiskAgent
from agents.predictive_maintenance import PredictiveMaintenanceAgent
from agents.safety import SafetyAgent
from agents.report_agent import ReportAgent

class SupervisorAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Supervisor Agent", api_key=api_key, model_name=model_name)
        # Instantiate sub-agents
        self.identity_agent = IdentityHistoryAgent(api_key=api_key, model_name=model_name)
        self.sensor_agent = SensorAnalysisAgent(api_key=api_key, model_name=model_name)
        self.env_agent = EnvironmentalRiskAgent(api_key=api_key, model_name=model_name)
        self.predictive_agent = PredictiveMaintenanceAgent(api_key=api_key, model_name=model_name)
        self.safety_agent = SafetyAgent(api_key=api_key, model_name=model_name)
        self.report_agent = ReportAgent(api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, f"=== START TWINOPS AI DIGITAL TWIN SESSION FOR COACH {state.coach_id} ===")
        
        # Reset previous execution logs and observations
        state.execution_logs = []
        state.agent_observations = {}
        
        self.log(state, "Supervisor initialized. Starting coordination flow.")
        
        # Step 1: Identity & History Agent
        self.log(state, "Delegating task to: Identity & History Agent")
        state = self.identity_agent.run(state)
        if not state.coach_info:
            self.log(state, "Supervisor coordination aborted: Invalid Coach ID.")
            self.log(state, "=== END SESSION ===")
            return state
            
        # Step 2: Sensor Analysis Agent
        self.log(state, "Delegating task to: Sensor Analysis Agent")
        state = self.sensor_agent.run(state)
        
        # Step 3: Environmental Risk Agent
        self.log(state, "Delegating task to: Environmental Risk Agent")
        state = self.env_agent.run(state)
        
        # Step 4: Predictive Maintenance Agent
        self.log(state, "Delegating task to: Predictive Maintenance Agent")
        state = self.predictive_agent.run(state)
        
        # Step 5: Safety Agent
        self.log(state, "Delegating task to: Safety Agent")
        state = self.safety_agent.run(state)
        
        # Step 6: Report Agent
        self.log(state, "Delegating task to: Report Agent")
        state = self.report_agent.run(state)
        
        self.log(state, "Supervisor consolidated all sub-agent findings.")
        self.log(state, "=== SUCCESSFUL END OF DIGITAL TWIN ANALYSIS SESSION ===")
        
        return state
