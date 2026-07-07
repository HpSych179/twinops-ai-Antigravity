import streamlit as st
import os
import sys
import json
import datetime
import pandas as pd

# Add the parent directory to the path so we can import models and agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.shared_state import DigitalTwinState, SensorReading
from agents.supervisor import SupervisorAgent
from tools.database import lookup_coach_info, lookup_maintenance_history, lookup_fault_history

# Page configuration
st.set_page_config(
    page_title="TwinOps AI – Digital Twin Copilot",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium CSS styling for the industrial dashboard
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&family=JetBrains+Mono:wght@300;400;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stCodeBlock, code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }
    
    .report-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #3a7bd5, #3a6073);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .kpi-container {
        display: flex;
        gap: 15px;
        margin-bottom: 25px;
    }
    
    .kpi-card {
        flex: 1;
        background-color: #1a1e24;
        border: 1px solid #2d333b;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.15);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.25);
    }
    
    .kpi-title {
        font-size: 0.9rem;
        text-transform: uppercase;
        color: #8b949e;
        margin-bottom: 5px;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        margin-bottom: 5px;
    }
    
    .kpi-desc {
        font-size: 0.8rem;
        color: #57606a;
    }
    
    .status-safe {
        color: #2ea44f !important;
    }
    
    .status-warning {
        color: #dbab09 !important;
    }
    
    .status-critical {
        color: #cf222e !important;
    }
    
    .timeline-log {
        background-color: #0d1117;
        border-left: 3px solid #3a7bd5;
        padding: 10px 15px;
        margin-bottom: 8px;
        border-radius: 0 8px 8px 0;
    }
    
    .log-header {
        display: flex;
        justify-content: space-between;
        font-size: 0.8rem;
        color: #8b949e;
        margin-bottom: 4px;
        font-weight: 600;
    }
    
    .log-msg {
        font-size: 0.95rem;
        color: #c9d1d9;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE SYNC -----------------
# Predefined scenarios
SCENARIOS = {
    "Nominal Operation (CR-101)": {
        "coach_id": "CR-101",
        "temperature": 38.5,
        "vibration": 1.8,
        "runtime_hours": 1200.0,
        "humidity": 45.0,
        "passenger_load": 24
    },
    "Elevated Wear Warning (CR-102)": {
        "coach_id": "CR-102",
        "temperature": 78.2,
        "vibration": 4.8,
        "runtime_hours": 4200.0,
        "humidity": 82.0,
        "passenger_load": 68
    },
    "Critical Failure Risk (CR-101)": {
        "coach_id": "CR-101",
        "temperature": 89.0,
        "vibration": 8.5,
        "runtime_hours": 5200.0,
        "humidity": 90.0,
        "passenger_load": 85
    }
}

if "loaded_scenario" not in st.session_state:
    st.session_state["loaded_scenario"] = None

# Initialize inputs in session state if not present
if "coach_id" not in st.session_state:
    st.session_state["coach_id"] = "CR-101"
if "temperature" not in st.session_state:
    st.session_state["temperature"] = 40.0
if "vibration" not in st.session_state:
    st.session_state["vibration"] = 2.0
if "runtime_hours" not in st.session_state:
    st.session_state["runtime_hours"] = 2500.0
if "humidity" not in st.session_state:
    st.session_state["humidity"] = 50.0
if "passenger_load" not in st.session_state:
    st.session_state["passenger_load"] = 45

# Handler to load scenario details
def load_scenario_values():
    scenario_name = st.session_state["selected_scenario"]
    if scenario_name in SCENARIOS:
        vals = SCENARIOS[scenario_name]
        st.session_state["coach_id"] = vals["coach_id"]
        st.session_state["temperature"] = vals["temperature"]
        st.session_state["vibration"] = vals["vibration"]
        st.session_state["runtime_hours"] = vals["runtime_hours"]
        st.session_state["humidity"] = vals["humidity"]
        st.session_state["passenger_load"] = vals["passenger_load"]
        st.session_state["loaded_scenario"] = scenario_name

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #58a6ff; font-weight: 800; font-size: 1.8rem; margin-bottom: 0px;'>🚆 TwinOps AI</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #8b949e; font-size: 0.85rem; margin-top: 0px;'>Industrial Digital Twin Copilot</p>", unsafe_allow_html=True)
    st.markdown("<hr style='margin-top: 10px; margin-bottom: 20px; border-color: #2d333b;'/>", unsafe_allow_html=True)
    
    st.markdown("### 🔑 API Configuration")
    gemini_key = st.text_input("Gemini API Key", type="password", placeholder="Enter key for LLM agents...", help="Provide your Gemini key from Google AI Studio. If left blank, mock mode runs.")
    if not gemini_key:
        st.warning("⚠️ No API key provided. App will run in Offline Mock Mode.")
    else:
        st.success("✅ API key set.")
        
    st.markdown("<hr style='margin-top: 20px; margin-bottom: 20px; border-color: #2d333b;'/>", unsafe_allow_html=True)
    
    st.markdown("### 🎯 Quick Scenario Loader")
    scenario_options = ["Custom Inputs"] + list(SCENARIOS.keys())
    st.selectbox(
        "Select Scenario Template",
        scenario_options,
        key="selected_scenario",
        on_change=load_scenario_values
    )
    
    st.markdown("<hr style='margin-top: 20px; margin-bottom: 20px; border-color: #2d333b;'/>", unsafe_allow_html=True)
    
    st.markdown("### 📋 Capstone Competition Info")
    st.markdown("""
    **Topic:** Kaggle × Google AI Agents  
    **Role:** Multi-Agent Digital Twin  
    **Tech:** Gemini (ADK Pattern), Streamlit, Python, Pydantic, Pandas.
    
    TwinOps AI demonstrates collaborative multi-agent reasoning using a shared Digital Twin state model, bypassing rigid procedural logic for safety clearance.
    """)

# ----------------- HEADER -----------------
col_title, col_status = st.columns([3, 1])
with col_title:
    st.markdown("<h1 style='margin-bottom: 0px;'>TwinOps AI Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #8b949e; margin-top: 0px;'>Railway rolling stock monitoring and multi-agent collaborative diagnostics</p>", unsafe_allow_html=True)

with col_status:
    mode_text = "🟢 ONLINE (Gemini LLM)" if gemini_key else "🟡 OFFLINE (Mock Logic)"
    st.markdown(f"<div style='text-align: right; font-weight: 600; padding: 10px; border-radius: 8px; background-color: #161b22; border: 1px solid #30363d; margin-top: 15px;'>{mode_text}</div>", unsafe_allow_html=True)

# ----------------- MAIN LAYOUT -----------------
col_inputs, col_twin = st.columns([1, 2])

# LEFT COLUMN: Telemetry Inputs
with col_inputs:
    st.markdown("### 🛠️ Telemetry & Asset Inputs")
    with st.form("telemetry_form"):
        # Coach Selector
        coach_id = st.selectbox(
            "Coach ID Register", 
            ["CR-101", "CR-102", "CR-103", "CR-104", "CR-105"],
            index=["CR-101", "CR-102", "CR-103", "CR-104", "CR-105"].index(st.session_state["coach_id"])
        )
        
        # Current Coach Capacity dynamically read to guide passenger slider
        coach_meta = lookup_coach_info(coach_id)
        max_cap = coach_meta["max_capacity"] if coach_meta else 72
        coach_type = coach_meta["coach_type"] if coach_meta else "Sleeper LHB"
        
        st.markdown(f"**Asset Profile:** `{coach_type}` (Max seat capacity: `{max_cap}`)")
        
        st.markdown("<hr style='margin: 10px 0; border-color: #2d333b;'/>", unsafe_allow_html=True)
        st.markdown("**Sensor Diagnostics:**")
        
        # Sliders
        temperature = st.slider(
            "Axle Box Temperature (°C)", 
            min_value=20.0, max_value=110.0, 
            value=float(st.session_state["temperature"]), 
            step=0.5,
            help="Normal <= 75C | Warning 75-85C | Critical > 85C"
        )
        
        vibration = st.slider(
            "Axle Vibration (mm/s RMS)", 
            min_value=0.0, max_value=12.0, 
            value=float(st.session_state["vibration"]), 
            step=0.1,
            help="Normal <= 4.5 mm/s | Warning 4.5-7.1 mm/s | Critical > 7.1 mm/s"
        )
        
        runtime_hours = st.slider(
            "Cumulative Running Time (Hours)", 
            min_value=0.0, max_value=6000.0, 
            value=float(st.session_state["runtime_hours"]), 
            step=50.0,
            help="Major overhaul due at 5000 hours"
        )
        
        st.markdown("<hr style='margin: 10px 0; border-color: #2d333b;'/>", unsafe_allow_html=True)
        st.markdown("**Ambient Conditions:**")
        
        humidity = st.slider(
            "Relative Humidity (%)", 
            min_value=10.0, max_value=100.0, 
            value=float(st.session_state["humidity"]), 
            step=1.0,
            help="Humidity above 80% accelerates corrosion and electrical wear"
        )
        
        passenger_load = st.slider(
            "Current Passenger Load", 
            min_value=0, max_value=120, 
            value=int(st.session_state["passenger_load"]), 
            step=1,
            help="Load exceeding seat capacity stress tests the secondary air spring dampers"
        )
        
        # Submit Button
        run_sim = st.form_submit_button("⚡ Run Multi-Agent Digital Twin Analysis", use_container_width=True)

# Run Simulation logic when button is clicked
if run_sim or "twin_state" not in st.session_state:
    # 1. Instantiate the telemetry input Pydantic models
    reading = SensorReading(
        temperature=temperature,
        vibration=vibration,
        runtime_hours=runtime_hours,
        humidity=humidity,
        passenger_load=passenger_load
    )
    
    # 2. Build initial empty digital twin state
    initial_state = DigitalTwinState(
        coach_id=coach_id,
        sensor_reading=reading
    )
    
    # 3. Instantiate Supervisor
    with st.spinner("Initializing Multi-Agent Collaboration and Shared State..."):
        # Setup supervisor agent (will pass the API key entered)
        supervisor = SupervisorAgent(api_key=gemini_key if gemini_key else None)
        
        # Run orchestration
        finished_state = supervisor.run(initial_state)
        
        # Save in session state
        st.session_state["twin_state"] = finished_state

# Retrieve state from session
twin_state = st.session_state["twin_state"]

# RIGHT COLUMN: KPI Dashboard & Diagnostics
with col_twin:
    # 1. Render KPI Metric Panel
    # Map colors based on statuses
    safety_classes = {
        "Safe": ("🟢 SAFE", "status-safe"),
        "Warning": ("🟡 WARNING", "status-warning"),
        "Critical": ("🔴 CRITICAL", "status-critical")
    }
    safety_text, safety_class = safety_classes.get(twin_state.safety_status, ("Unknown", ""))
    
    priority_classes = {
        "Low": "status-safe",
        "Medium": "status-warning",
        "High": "status-warning",
        "Immediate": "status-critical"
    }
    priority_class = priority_classes.get(twin_state.maintenance_priority, "")
    
    health = twin_state.predictive_health_score
    health_class = "status-safe" if health >= 80 else ("status-warning" if health >= 60 else "status-critical")
    
    st.markdown(f"""
    <div class="kpi-container">
        <div class="kpi-card">
            <div class="kpi-title">Safety Clearance Status</div>
            <div class="kpi-value {safety_class}">{safety_text}</div>
            <div class="kpi-desc">{" clearance approved" if twin_state.should_continue_operation else "operation suspended"}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Predictive Health Score</div>
            <div class="kpi-value {health_class}">{health:.1f}%</div>
            <div class="kpi-desc">degradation based on wear factors</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Maintenance Priority</div>
            <div class="kpi-value {priority_class}">{twin_state.maintenance_priority}</div>
            <div class="kpi-desc">urgency classification</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Remaining Useful Life (RUL)</div>
            <div class="kpi-value">{twin_state.remaining_useful_life_days} Days</div>
            <div class="kpi-desc">until service overhauling required</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 2. Tabs for Report, Shared State JSON, Execution Timeline, and Database logs
    tab_report, tab_timeline, tab_state, tab_db = st.tabs([
        "📋 Final Maintenance Report", 
        "⚙️ Agent Execution Timeline", 
        "🔄 Shared Digital Twin State", 
        "🗃️ Historical Databases"
    ])
    
    # Tab 1: Engineering Report
    with tab_report:
        if twin_state.final_report_markdown:
            st.markdown(twin_state.final_report_markdown)
        else:
            st.warning("No report generated. Please check the supervisor logs.")
            
    # Tab 2: Execution Timeline
    with tab_timeline:
        st.markdown("### ⏱️ Agent Collaboration Log")
        st.markdown("The Supervisor Agent coordinates execution, sharing a single state object that agents read from and modify sequentially:")
        
        for entry in twin_state.execution_logs:
            agent_name = entry["agent"]
            time_str = entry["timestamp"]
            msg = entry["message"]
            
            st.markdown(f"""
            <div class="timeline-log">
                <div class="log-header">
                    <span>👤 {agent_name}</span>
                    <span>🕒 {time_str}</span>
                </div>
                <div class="log-msg">{msg}</div>
            </div>
            """, unsafe_allow_html=True)
            
        # Explander for Agent detailed observations
        with st.expander("🔍 Show individual agent reasoning observations (raw logs)"):
            for agent, obs in twin_state.agent_observations.items():
                st.markdown(f"**Agent: `{agent}`**")
                st.json(obs)
                st.markdown("<hr style='margin: 8px 0; border-color: #2d333b;'/>", unsafe_allow_html=True)
                
    # Tab 3: Shared Digital Twin State
    with tab_state:
        st.markdown("### 🔄 Current State Object")
        st.markdown("This Pydantic object serves as the Single Source of Truth, passed through the agent pipeline:")
        # Render state as JSON
        state_json = twin_state.model_dump_json(indent=2)
        st.code(state_json, language="json")
        
    # Tab 4: Historical Databases
    with tab_db:
        st.markdown(f"### 🗃️ Retrieved Database logs for Coach `{twin_state.coach_id}`")
        
        col_maint, col_faults = st.columns(2)
        
        with col_maint:
            st.markdown("#### 🛠️ Maintenance History")
            if twin_state.maintenance_history:
                maint_df = pd.DataFrame([m.model_dump() for m in twin_state.maintenance_history])
                st.dataframe(maint_df[["date", "type", "parts_replaced", "notes"]], use_container_width=True)
            else:
                st.info("No maintenance logs on file.")
                
        with col_faults:
            st.markdown("#### ⚠️ Fault History")
            if twin_state.fault_history:
                faults_df = pd.DataFrame([f.model_dump() for f in twin_state.fault_history])
                st.dataframe(faults_df[["date", "symptom", "severity", "action_taken"]], use_container_width=True)
            else:
                st.info("No previous fault records on file.")
