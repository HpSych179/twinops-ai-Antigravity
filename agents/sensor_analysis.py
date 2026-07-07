from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState
from tools.thresholds import check_sensor_thresholds

class SensorAnalysisAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Sensor Analysis Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, "Starting real-time sensor data analysis.")
        
        # 1. Run deterministic threshold checker tool
        temp = state.sensor_reading.temperature
        vib = state.sensor_reading.vibration
        runtime = state.sensor_reading.runtime_hours
        
        threshold_results = check_sensor_thresholds(temp, vib, runtime)
        state.sensor_status = threshold_results["status"]
        state.sensor_anomalies = threshold_results["anomalies"]
        
        self.log(state, f"Threshold check result: Status={state.sensor_status}, Anomalies count={len(state.sensor_anomalies)}")
        for anomaly in state.sensor_anomalies:
            self.log(state, f"Anomaly alert: {anomaly}")
            
        # 2. Query Gemini for qualitative evaluation of anomalies
        system_instruction = (
            "You are a Senior Railway Telemetry Analyst. Your role is to analyze sensor readings "
            "(axle bearing temperature, vibration RMS, and running hours), explain the physical meaning of "
            "any threshold violations, and pinpoint potential component defects (e.g., spalling in bearing races, "
            "improper lubrication, or damper degradation)."
        )
        
        anomalies_list = "\n".join([f"- {a}" for a in state.sensor_anomalies]) or "None. All sensor values are within nominal limits."
        
        prompt = (
            f"--- Telemetry Inputs ---\n"
            f"Axle Temperature: {temp}°C\n"
            f"Vibration Level: {vib} mm/s RMS\n"
            f"Cumulative Operating Runtime: {runtime} Hours\n\n"
            f"--- Detected Anomaly Flags ---\n"
            f"{anomalies_list}\n\n"
            "Please provide a structured, high-level technical assessment of these sensor readings. "
            "Explain what these sensor readings imply about the physical state of the coach's running gear. "
            "Focus on the root cause and mechanical risks (e.g. friction, fatigue, imminent bearing seizure)."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to synthesize telemetry observations...")
            summary_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Synthesizing telemetry observations offline...")
            if state.sensor_status == "Critical":
                summary_text = (
                    f"CRITICAL telemetry readings. Temperature ({temp}°C) or vibration ({vib} mm/s) "
                    f"exceed safety limits. Running gear is at immediate risk of failure (bearing seizure or suspension collapse). "
                    "Emergency inspection recommended."
                )
            elif state.sensor_status == "Warning":
                summary_text = (
                    f"WARNING telemetry readings. Elevated readings (Temp: {temp}°C, Vib: {vib} mm/s) "
                    f"indicate early-stage component wear. Bearings require relubrication, or wheels require turning to fix flange wear."
                )
            else:
                summary_text = "All telemetry readings are nominal. Temperature, vibration, and runtime levels are stable."
                
        # Store observations
        state.agent_observations[self.name] = {
            "status": state.sensor_status,
            "anomalies": state.sensor_anomalies,
            "analysis": summary_text
        }
        
        self.log(state, "Finished sensor telemetry analysis.")
        return state
