from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState
from tools.predictive_formulas import calculate_predictive_metrics

class PredictiveMaintenanceAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Predictive Maintenance Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, "Starting predictive maintenance analytics and remaining useful life calculation.")
        
        # 1. Run deterministic predictive tool formulas
        sensor_status = state.sensor_status
        sensor_anomalies = state.sensor_anomalies
        runtime = state.sensor_reading.runtime_hours
        faults_count = len(state.fault_history)
        env_risk = state.environmental_risk_level
        wear_mult = state.environmental_wear_multiplier
        
        metrics = calculate_predictive_metrics(
            sensor_status=sensor_status,
            sensor_anomalies=sensor_anomalies,
            runtime_hours=runtime,
            fault_history_count=faults_count,
            environmental_risk=env_risk,
            wear_multiplier=wear_mult
        )
        
        state.predictive_health_score = metrics["health_score"]
        state.remaining_useful_life_days = metrics["remaining_useful_life_days"]
        state.maintenance_priority = metrics["priority"]
        state.predictive_observations = metrics["observations"]
        
        self.log(
            state,
            f"Calculated predictive metrics: Health Score={state.predictive_health_score}%, "
            f"RUL={state.remaining_useful_life_days} days, Priority={state.maintenance_priority}"
        )
        
        # 2. Query Gemini for explainable prediction rationale
        system_instruction = (
            "You are a Lead Maintenance Planning Engineer. Your role is to provide explainable decision support "
            "for maintenance scheduling. You justify the calculated remaining useful life (RUL), maintenance priority, "
            "and health score degradation based on sensor telemetry, historical component faults, and operational stress."
        )
        
        observations_list = "\n".join([f"- {o}" for o in state.predictive_observations])
        
        prompt = (
            f"--- Predictive Metrics --- \n"
            f"Calculated Health Score: {state.predictive_health_score}%\n"
            f"Estimated Remaining Useful Life: {state.remaining_useful_life_days} Days\n"
            f"Assigned Maintenance Priority: {state.maintenance_priority}\n\n"
            f"--- Degradation Factors (Formula Logs) ---\n"
            f"{observations_list}\n\n"
            "Please write an engineering rationale explaining why this maintenance priority and RUL estimate "
            "were assigned. Discuss how historical failures and current telemetry values combine to justify this scheduling window. "
            "Focus on explainable AI (XAI) concepts—help the workshop crew understand why the prediction was made."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to synthesize predictive maintenance rationale...")
            summary_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Synthesizing predictive maintenance rationale offline...")
            # Fallback mock summary
            summary_text = (
                f"Maintenance priority is classified as '{state.maintenance_priority}' with a Remaining Useful Life "
                f"of {state.remaining_useful_life_days} days. The health index is degraded to {state.predictive_health_score}% due to "
                f"runtime ({runtime:.1f} hrs) and {faults_count} previous faults. Action should be scheduled within {state.remaining_useful_life_days} days."
            )
            
        # Store observations
        state.agent_observations[self.name] = {
            "health_score": state.predictive_health_score,
            "remaining_useful_life_days": state.remaining_useful_life_days,
            "priority": state.maintenance_priority,
            "analysis": summary_text
        }
        
        self.log(state, "Finished predictive maintenance analytics.")
        return state
