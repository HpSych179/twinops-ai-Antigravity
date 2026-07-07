import pandas as pd
from agents.base_agent import BaseAgent
from models.shared_state import DigitalTwinState, CoachInfo, MaintenanceRecord, FaultRecord
from tools.database import lookup_coach_info, lookup_maintenance_history, lookup_fault_history

class IdentityHistoryAgent(BaseAgent):
    def __init__(self, api_key: str = None, model_name: str = "gemini-2.5-flash"):
        super().__init__(name="Identity & History Agent", api_key=api_key, model_name=model_name)
        
    def run(self, state: DigitalTwinState) -> DigitalTwinState:
        self.log(state, f"Starting validation for Coach ID: {state.coach_id}")
        
        # 1. Fetch from CSV database
        coach_data = lookup_coach_info(state.coach_id)
        if not coach_data:
            self.log(state, f"ERROR: Coach ID '{state.coach_id}' was not found in the database.")
            state.coach_info = None
            state.agent_observations[self.name] = {
                "status": "Invalid",
                "summary": f"Coach ID {state.coach_id} does not exist in the database register."
            }
            return state
            
        # Parse into Pydantic models
        state.coach_info = CoachInfo(**coach_data)
        self.log(state, f"Validated Coach ID. Type: {state.coach_info.coach_type}, Capacity: {state.coach_info.max_capacity}")
        
        maintenance_records = lookup_maintenance_history(state.coach_id)
        cleaned_maint = []
        for r in maintenance_records:
            parts = r.get("parts_replaced")
            if pd.isna(parts) or not parts:
                parts = "None"
            cleaned_maint.append(MaintenanceRecord(
                record_id=str(r.get("record_id")),
                coach_id=str(r.get("coach_id")),
                date=str(r.get("maintenance_date")),
                type=str(r.get("maintenance_type")),
                parts_replaced=str(parts),
                notes=str(r.get("notes") or "")
            ))
        state.maintenance_history = cleaned_maint
        self.log(state, f"Retrieved {len(state.maintenance_history)} historical maintenance records.")
        
        fault_records = lookup_fault_history(state.coach_id)
        cleaned_faults = []
        for f in fault_records:
            action = f.get("action_taken")
            if pd.isna(action) or not action:
                action = "None"
            cleaned_faults.append(FaultRecord(
                fault_id=str(f.get("fault_id")),
                coach_id=str(f.get("coach_id")),
                date=str(f.get("fault_date")),
                symptom=str(f.get("symptom") or ""),
                severity=str(f.get("severity") or "Warning"),
                action_taken=str(action)
            ))
        state.fault_history = cleaned_faults
        self.log(state, f"Retrieved {len(state.fault_history)} previous fault events.")
        
        # 2. Let the LLM summarize the coach history and historical status
        system_instruction = (
            "You are an experienced railway reliability engineer. Your task is to review the coach identity "
            "and historical logs, and write a summary highlighting previous critical failures, repeated maintenance issues, "
            "and any long-standing concerns for the Supervisor Agent."
        )
        
        # Format history for LLM prompt
        maint_summary = "\n".join([
            f"- Date: {r.date}, Type: {r.type}, Replaced: {r.parts_replaced}, Notes: {r.notes}"
            for r in state.maintenance_history
        ]) or "No maintenance records on file."
        
        fault_summary = "\n".join([
            f"- Date: {f.date}, Severity: {f.severity}, Symptom: {f.symptom}, Action: {f.action_taken}"
            for f in state.fault_history
        ]) or "No previous faults recorded."
        
        prompt = (
            f"Coach ID: {state.coach_id}\n"
            f"Coach Type: {state.coach_info.coach_type}\n"
            f"Manufactured: {state.coach_info.manufacture_year}\n"
            f"Max Capacity: {state.coach_info.max_capacity} passengers\n\n"
            f"--- MAINTENANCE HISTORY ---\n{maint_summary}\n\n"
            f"--- FAULT HISTORY ---\n{fault_summary}\n\n"
            "Please provide a concise, high-level technical summary of this coach's reliability profile. "
            "Identify if this coach has a history of repeating bearing issues, suspensions wear, or electrical faults."
        )
        
        if self.client:
            self.log(state, "Querying Gemini to synthesize historical reliability profile...")
            summary_text = self.query_llm(prompt, system_instruction)
        else:
            self.log(state, "[MOCK MODE] Synthesizing historical profile offline...")
            # Fallback mock summary
            fault_count = len(state.fault_history)
            if fault_count > 0:
                summary_text = (
                    f"Coach {state.coach_id} shows a history of {fault_count} faults, including "
                    f"severe symptoms such as '{state.fault_history[0].symptom}'. The coach underwent "
                    f"corrective action. Suspensions or bearings should be monitored closely."
                )
            else:
                summary_text = f"Coach {state.coach_id} has a clean reliability record with no recorded faults."
                
        # Store observations
        state.agent_observations[self.name] = {
            "status": "Success",
            "summary": summary_text,
            "fault_count": len(state.fault_history),
            "maintenance_count": len(state.maintenance_history)
        }
        
        self.log(state, "Finished history check and reliability profiling.")
        return state
