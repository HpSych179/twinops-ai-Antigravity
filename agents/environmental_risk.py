from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState
from tools.weather import get_environmental_impact

class EnvironmentalRiskAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Environmental Risk Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, "Starting environmental and passenger load stress analysis.")
        
        # Determine coach max capacity (default to 72 if coach info not loaded)
        max_cap = 72
        if state.coach_info:
            max_cap = state.coach_info.max_capacity
            
        humidity = state.sensor_reading.humidity
        passenger_load = state.sensor_reading.passenger_load
        
        # 1. Run deterministic weather tool
        impact_results = get_environmental_impact(humidity, passenger_load, max_cap)
        state.environmental_risk_level = impact_results["risk_level"]
        state.environmental_wear_multiplier = impact_results["wear_multiplier"]
        state.environmental_observations = impact_results["observations"]
        
        self.log(state, f"Environmental impact: Risk={state.environmental_risk_level}, Multiplier={state.environmental_wear_multiplier}x")
        
        # 2. Query Gemini to assess exposure risks
        system_instruction = (
            "You are an Industrial Operations Environmental Engineer. Your role is to estimate the compound wear "
            "imposed on rolling stock under ambient conditions (extreme relative humidity, passenger loading, "
            "climate exposure) and explain how it affects the wear rate of structural steel, rubber suspension elements, "
            "brake friction surfaces, and passenger cabin climate systems."
        )
        
        observations_list = "\n".join([f"- {o}" for o in state.environmental_observations])
        
        prompt = (
            f"--- Environmental Telemetry ---\n"
            f"Relative Humidity: {humidity}%\n"
            f"Passenger Load: {passenger_load} (Max Capacity: {max_cap})\n"
            f"Calculated Wear Multiplier: {state.environmental_wear_multiplier}x\n\n"
            f"--- Tool Analysis Observations ---\n"
            f"{observations_list}\n\n"
            "Please provide a technical environmental risk assessment. "
            "Explain how the humidity and loading levels compound mechanical stress, accelerate oxidation, "
            "or increase structural strain on the dampers and secondary suspension springs."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to synthesize environmental assessment...")
            summary_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Synthesizing environmental assessment offline...")
            # Fallback mock summary
            if state.environmental_risk_level == "High":
                summary_text = (
                    f"HIGH environmental exposure risk. Relative humidity of {humidity}% combined with "
                    f"passenger load of {passenger_load} ({passenger_load / max_cap:.1%}) creates maximum "
                    "structural stress. Dampers are operating near upper strain bounds, and moisture "
                    "accelerates under-gear rust."
                )
            elif state.environmental_risk_level == "Medium":
                summary_text = (
                    f"MEDIUM environmental risk. Relative humidity ({humidity}%) or passenger load "
                    f"({passenger_load}) is elevated, increasing standard wear coefficients by {state.environmental_wear_multiplier}x."
                )
            else:
                summary_text = "LOW environmental risk. Current weather conditions and passenger loads are well within normal operating envelopes."
                
        # Store observations
        state.agent_observations[self.name] = {
            "risk_level": state.environmental_risk_level,
            "wear_multiplier": state.environmental_wear_multiplier,
            "analysis": summary_text
        }
        
        self.log(state, "Finished environmental risk evaluation.")
        return state
