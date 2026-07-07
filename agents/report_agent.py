from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState

class ReportAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Report Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, "Starting engineering report generation.")
        
        # Gather summaries from other agents
        history_summary = state.agent_observations.get("Identity & History Agent", {}).get("summary", "No historical summary available.")
        sensor_summary = state.agent_observations.get("Sensor Analysis Agent", {}).get("analysis", "No sensor analysis available.")
        env_summary = state.agent_observations.get("Environmental Risk Agent", {}).get("analysis", "No environmental analysis available.")
        predictive_summary = state.agent_observations.get("Predictive Maintenance Agent", {}).get("analysis", "No predictive analysis available.")
        safety_summary = state.agent_observations.get("Safety Agent", {}).get("analysis", "No safety assessment available.")
        
        system_instruction = (
            "You are a Technical Writer and Chief Inspector for a national railway systems authority. "
            "Your task is to take all observations compiled by specialized engineering agents and format "
            "them into a publication-grade, professional Engineering Maintenance Report. Use clean markdown "
            "formatting, tables, alerts, and distinct headers."
        )
        
        # Build prompt compiling all observations
        prompt = (
            f"Please generate a comprehensive, professional Railway Engineering Report for Coach **{state.coach_id}**.\n\n"
            f"### [ASSET PROFILE]\n"
            f"- **Coach Type:** {state.coach_info.coach_type if state.coach_info else 'Unknown'}\n"
            f"- **Year of Manufacture:** {state.coach_info.manufacture_year if state.coach_info else 'Unknown'}\n"
            f"- **Cumulative Runtime:** {state.sensor_reading.runtime_hours} hours\n"
            f"- **Max Passenger Capacity:** {state.coach_info.max_capacity if state.coach_info else 'Unknown'}\n\n"
            
            f"### [TELEMETRY VALUES]\n"
            f"- **Axle Temperature:** {state.sensor_reading.temperature}°C (Status: {state.sensor_status})\n"
            f"- **Axle Vibration:** {state.sensor_reading.vibration} mm/s RMS\n"
            f"- **Relative Humidity:** {state.sensor_reading.humidity}%\n"
            f"- **Current Passenger Load:** {state.sensor_reading.passenger_load}\n\n"
            
            f"### [PREDICTIVE MAINTENANCE ANALYTICS]\n"
            f"- **Health Index Score:** {state.predictive_health_score}%\n"
            f"- **Remaining Useful Life (RUL):** {state.remaining_useful_life_days} Days\n"
            f"- **Maintenance Priority:** {state.maintenance_priority}\n\n"
            
            f"### [SAFETY AUDIT]\n"
            f"- **Safety Status:** {state.safety_status}\n"
            f"- **Operational Clearance:** {'APPROVED FOR ACTIVE SERVICE' if state.should_continue_operation else 'IMMEDIATE OPERATION SUSPENSION'}\n"
            f"- **Directives:** {', '.join(state.safety_recommendations)}\n\n"
            
            f"--- AGENT OBSERVATIONS TO SYNTHESIZE ---\n"
            f"1. **Reliability & History:** {history_summary}\n\n"
            f"2. **Sensor Analysis:** {sensor_summary}\n\n"
            f"3. **Environmental Exposure:** {env_summary}\n\n"
            f"4. **Predictive Analysis:** {predictive_summary}\n\n"
            f"5. **Safety Assessment:** {safety_summary}\n\n"
            
            "Format the final report with the following structure:\n"
            "1. **Executive Summary** (with a Callout box indicating the safety status and clearance)\n"
            "2. **Detailed Asset & Operational Telemetry** (Represent this in a clean Markdown Table)\n"
            "3. **Historical Reliability & Fault Profile**\n"
            "4. **Environmental & Climate Stress Evaluation**\n"
            "5. **Predictive Maintenance Recommendations**\n"
            "6. **Official Safety Directives & Sign-off**\n\n"
            "Keep the tone formal, technical, and precise."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to format the final engineering report...")
            report_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Formatting engineering report offline...")
            # Fallback mock report
            safety_badge = "🟢 SAFE" if state.safety_status == "Safe" else ("🟡 WARNING" if state.safety_status == "Warning" else "🔴 CRITICAL - STOP")
            report_text = f"""# TwinOps AI – Digital Twin Engineering Report
## Coach {state.coach_id}

> [!IMPORTANT]
> **Safety Status:** {safety_badge}  
> **Clearance:** {"APPROVED FOR ACTIVE SERVICE" if state.should_continue_operation else "IMMEDIATE OPERATION SUSPENSION"}

### 1. Executive Summary
This report presents the collaborative digital twin evaluation of Coach **{state.coach_id}**. Based on telemetry analysis, history, and environmental risk assessment, the coach has an estimated health score of **{state.predictive_health_score}%** and a remaining useful life of **{state.remaining_useful_life_days} days**.

### 2. Operational Telemetry
| Metric | Current Value | Threshold Status |
|---|---|---|
| Axle Temperature | {state.sensor_reading.temperature}°C | {state.sensor_status} |
| Axle Vibration | {state.sensor_reading.vibration} mm/s RMS | {state.sensor_status} |
| Runtime Hours | {state.sensor_reading.runtime_hours} hrs | {"Overdue" if state.sensor_reading.runtime_hours > 5000 else "Nominal"} |
| Humidity | {state.sensor_reading.humidity}% | Nominal |
| Passenger Load | {state.sensor_reading.passenger_load} | Nominal |

### 3. Reliability & Historical Profile
- **Total Maintenance Overhauls:** {len(state.maintenance_history)}
- **Total Fault events:** {len(state.fault_history)}
- **Historical Assessment:** {history_summary}

### 4. Environmental Stress
- **Wear Multiplier:** {state.environmental_wear_multiplier}x
- **Assessment:** {env_summary}

### 5. Predictive Diagnostics
- **Maintenance Priority:** {state.maintenance_priority}
- **RUL Days:** {state.remaining_useful_life_days}
- **Heuristic Observations:** {predictive_summary}

### 6. Safety Directives & Recommendations
{"".join([f"- {r}\n" for r in state.safety_recommendations])}
Safety assessment: {safety_summary}
"""
        state.final_report_markdown = report_text
        self.log(state, "Engineering report generated successfully.")
        return state
