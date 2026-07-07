from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState

class SafetyAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Safety Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, "Starting passenger and operational safety audit.")
        
        # 1. Deterministic safety assessment rules
        temp = state.sensor_reading.temperature
        vib = state.sensor_reading.vibration
        health = state.predictive_health_score
        
        status = "Safe"
        should_continue = True
        recommendations = []
        
        # Check Critical conditions (Highest Priority)
        if temp > 85.0 or vib > 7.1:
            status = "Critical"
            should_continue = False
            recommendations.append("EMERGENCY DIRECTIVE: Pull train out of service immediately at the nearest safe platform.")
            recommendations.append(f"CRITICAL FAULT: Axle temperature ({temp}°C) or vibration ({vib} mm/s) exceeds maximum safe railway envelope.")
            recommendations.append("Action: Dispatch emergency maintenance team to perform physical axle-box bearing inspection and wheel-profile check.")
        # Check Warning conditions
        elif temp > 75.0 or vib > 4.5 or health < 60.0:
            status = "Warning"
            should_continue = True
            recommendations.append("OPERATIONAL RESTRICTION: Apply temporary speed restriction (TSR) of 80 km/h.")
            recommendations.append("Action: Flag coach for priority inspection at the next terminal depot (within 24 hours).")
            recommendations.append("Action: Lubricate axle-box bearings and check dampers for leakage.")
        # Safe conditions
        else:
            status = "Safe"
            should_continue = True
            recommendations.append("NOMINAL OPERATIONS: Continue standard service routing.")
            recommendations.append("Action: Perform routine visual inspection at the next scheduled service interval.")
            
        state.safety_status = status
        state.should_continue_operation = should_continue
        state.safety_recommendations = recommendations
        
        self.log(
            state, 
            f"Safety audit complete: Status={state.safety_status}, "
            f"Continue Operation={state.should_continue_operation}, Recommendations count={len(state.safety_recommendations)}"
        )
        
        # 2. Query Gemini to write a formal engineering safety statement
        system_instruction = (
            "You are a Railway Safety Auditor. Your primary responsibility is passenger safety. "
            "You review rolling stock conditions, issue safety sign-offs or stop-work orders, and justify "
            "these choices based on sensor thresholds, predictive health metrics, and previous mechanical failures."
        )
        
        recs_list = "\n".join([f"- {r}" for r in state.safety_recommendations])
        
        prompt = (
            f"--- Coach Condition --- \n"
            f"Safety Status: {state.safety_status}\n"
            f"Continue Operation: {state.should_continue_operation}\n"
            f"Telemetry: Temp={temp}°C, Vibration={vib} mm/s RMS, Runtime={state.sensor_reading.runtime_hours} hrs\n"
            f"Predictive Health Score: {state.predictive_health_score}%\n\n"
            f"--- Directives & Recommendations ---\n"
            f"{recs_list}\n\n"
            "Please write a formal, authoritative Safety Sign-off statement. "
            "Explain the passenger safety implications of these conditions. "
            "If operation is restricted or stopped, state the safety rationale clearly. "
            "Highlight that passenger safety takes absolute precedence over schedule adherence."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to synthesize formal safety sign-off statement...")
            summary_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Synthesizing safety sign-off statement offline...")
            # Fallback mock summary
            if state.safety_status == "Critical":
                summary_text = (
                    "SAFETY AUDIT STATEMENT: OPERATION SUSPENDED. Axle box showing critical thermal or mechanical "
                    "instability. Continued operation presents an extreme derailment risk. Train must be stopped and passengers transferred."
                )
            elif state.safety_status == "Warning":
                summary_text = (
                    "SAFETY AUDIT STATEMENT: LIMITED OPERATION. Mild bearing wear or vibration detected. "
                    "Operation is permitted under speed restrictions and close monitoring. Scheduled inspection required within 24 hours."
                )
            else:
                summary_text = (
                    "SAFETY AUDIT STATEMENT: APPROVED FOR SERVICE. All critical systems operating within nominal limits. "
                    "Passenger safety margin is fully maintained. Routine schedule authorized."
                )
                
        # Store observations
        state.agent_observations[self.name] = {
            "status": state.safety_status,
            "continue_operation": state.should_continue_operation,
            "directives": state.safety_recommendations,
            "analysis": summary_text
        }
        
        self.log(state, "Finished safety audit.")
        return state
