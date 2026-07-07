# TwinOps AI 🚆

### *An Industry 4.0 Digital Twin Copilot powered by Collaborative AI Agents*
Developed as a Capstone Project for the **Kaggle × Google "AI Agents: Intensive Vibe Coding"** competition.

TwinOps AI demonstrates a production-quality Multi-Agent Digital Twin platform for predictive railway rolling stock maintenance, replacing rigid threshold checklists with dynamic, explainable agentic decision support.

---

## 📖 Problem Statement
Modern industries struggle with maintenance orchestration. Traditional maintenance is either **reactive** (waiting for a critical bearing failure that stalls tracks) or **strictly scheduled** (replacing parts with remaining lifetime, increasing costs).

Engineers must manually review disconnected sources:
1. Live sensor telemetry (axle box temperature, vibration)
2. Cumulative runtime histories
3. Historical defects and repair logs
4. Environmental conditions (corrosion from high humidity or dynamic stress from overloading)

TwinOps AI builds an intelligent, collaborative **Shared Digital Twin** environment where a team of specialized AI agents analyze equipment health and generate actionable, safety-first maintenance decisions.

---

## ⚙️ System Architecture

TwinOps AI is built on a **Shared Digital Twin State** design pattern. Rather than transferring disconnected strings between agents, every agent reads from and updates a single structured Pydantic state model (`DigitalTwinState`), preserving a unified "source of truth".

### Multi-Agent Collaboration Workflow (Mermaid Diagram)

```mermaid
graph TD
    A[User Inputs Telemetry] -->|Triggers Session| S[Supervisor Agent]
    S -->|1. Validate ID & Get Logs| IH[Identity & History Agent]
    IH -->|Reads CSVs & Summarizes| S
    
    S -->|2. Check Telemetry & Flags| SA[Sensor Analysis Agent]
    SA -->|Calculates Limits & Analytically Diagnoses| S
    
    S -->|3. Evaluate Weather & Load| ER[Environmental Risk Agent]
    ER -->|Calculates Stress & Wear Factors| S
    
    S -->|4. Forecast Life & Urgency| PM[Predictive Maintenance Agent]
    PM -->|Calculates Health Index & RUL| S
    
    S -->|5. Audit Passenger Safety| SAF[Safety Agent]
    SAF -->|Applies Directives & Service Clearances| S
    
    S -->|6. Compile Observations| RA[Report Agent]
    RA -->|Formats Publication-Grade Markdown| S
    
    S -->|Final Output| UI[Streamlit UI Dashboard]
    
    classDef supervisor fill:#3a7bd5,stroke:#fff,stroke-width:2px,color:#fff;
    classDef agent fill:#1a1e24,stroke:#58a6ff,stroke-width:1px,color:#c9d1d9;
    class S supervisor;
    class IH,SA,ER,PM,SAF,RA agent;
```

---

## 🤖 AI Agents Directory

### 1. Supervisor Agent (`agents/supervisor.py`)
- **Role:** Orchestrator and coordinator.
- **Responsibilities:** Initializes the `DigitalTwinState`, delegates tasks sequentially to sub-agents, gathers reasoning traces, and logs the execution timeline.

### 2. Identity & History Agent (`agents/identity_history.py`)
- **Role:** Data retrieval and reliability profiler.
- **Tools Used:** CSV lookup tools for coach records, previous faults, and maintenance logs.
- **LLM Summary:** Outlines historical patterns (e.g., repeating bearing issues) for the Supervisor.

### 3. Sensor Analysis Agent (`agents/sensor_analysis.py`)
- **Role:** Telemetry analyst.
- **Tools Used:** Threshold checker (`tools/thresholds.py`).
- **LLM Summary:** Identifies thermal or vibration anomalies, explaining root mechanical failures (e.g., bearing race spalling).

### 4. Environmental Risk Agent (`agents/environmental_risk.py`)
- **Role:** Climate & stress engineer.
- **Tools Used:** Weather simulator (`tools/weather.py`).
- **LLM Summary:** Computes wear multipliers based on passenger overloading and humidity index.

### 5. Predictive Maintenance Agent (`agents/predictive_maintenance.py`)
- **Role:** Diagnostics and forecasting lead.
- **Tools Used:** Predictive formulas (`tools/predictive_formulas.py`).
- **LLM Summary:** Estimates health score (0-100), Remaining Useful Life (RUL) in days, and justifies maintenance scheduling.

### 6. Safety Agent (`agents/safety.py`)
- **Role:** Chief Safety Auditor.
- **LLM Summary:** Grants operational clearance or suspends operations based on passenger safety bounds.

### 7. Report Agent (`agents/report_agent.py`)
- **Role:** Technical Documentation Lead.
- **LLM Summary:** Combines agent findings into a cohesive, structured markdown engineering report.

---

## 📂 Project Structure

```
c:\Users\0sank\Documents\capstone project/
├── requirements.txt         # Package dependencies
├── README.md                # System documentation
├── data/                    # Simulated databases
│   ├── coaches.csv          # Coach registry
│   ├── maintenance_history.csv
│   └── fault_history.csv    # Historical failures
├── models/                  # Shared state schemas
│   ├── __init__.py
│   └── shared_state.py      # Pydantic State Object
├── tools/                   # Analytical libraries (Skills)
│   ├── __init__.py
│   ├── database.py          # CSV parser
│   ├── thresholds.py        # Temperature/vibration limits
│   ├── weather.py           # Environmental wear
│   └── predictive_formulas.py # RUL & priority calculations
├── agents/                  # LLM Agent Implementations
│   ├── __init__.py
│   ├── base_agent.py        # Parent client wrapper
│   ├── supervisor.py
│   ├── identity_history.py
│   ├── sensor_analysis.py
│   ├── environmental_risk.py
│   ├── predictive_maintenance.py
│   ├── safety.py
│   └── report_agent.py
└── ui/                      # Dashboard UI
    ├── __init__.py
    └── app.py               # Streamlit application
```

---

## ⚙️ Installation & Setup

1. **Clone or navigate** to the project workspace directory:
   ```bash
   cd "c:\Users\0sank\Documents\capstone project"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify Gemini API Key** (optional, for online LLM mode):
   Provide your key in the sidebar text input field when running the Streamlit app.
   Alternatively, you can export it to your environment:
   ```bash
   export GEMINI_API_KEY="your-api-key"
   ```
   *Note: If no API key is provided, the application automatically runs in an **Offline Mock Mode** using built-in fallback heuristics to ensure a working demonstration.*

4. **Launch the Dashboard**:
   ```bash
   streamlit run ui/app.py
   ```

---

## ⚡ Demo Testing Guide
The sidebar contains a **Quick Scenario Loader** dropdown. Select one of the templates to pre-load inputs:

1. **Nominal Operation (CR-101):** Low temperature (38°C), low vibration (1.8 mm/s). The safety status resolves to `🟢 SAFE`, the health score is high, and the report recommends routine servicing.
2. **Elevated Wear Warning (CR-102):** Moderate temperature (78°C) and vibration (4.8 mm/s) in a humid climate. The safety status resolves to `🟡 WARNING`, the maintenance priority is set to `Medium`, and speed restrictions are advised.
3. **Critical Failure Risk (CR-101):** Axle temperature spikes to 89°C (over the 85°C limit) and vibration spikes to 8.5 mm/s. The safety status is flagged as `🔴 CRITICAL`, operation clearance is **SUSPENDED**, and immediate track intervention is ordered.

---

## 🚀 Future Scope (Mention Only)
In future production iterations, TwinOps AI can be extended with:
- **ESP32 IoT Sensors:** Live telemetry ingestion via MQTT/WebSockets from actual coach bearings.
- **Robot Operating System (ROS):** Automated depot inspection triggers sending coordinates to drone surveyors.
- **Computer Vision:** Image analysis of wheel profile flange wear using cameras mounted under train bodies.
- **Geographical Live Digital Twins:** Track visual map overlays showing active train fleets colored by health index.
- **Cloud Scale Deployment:** Serverless multi-agent pipelines deploying via Vertex AI Agent Engine.
#   t w i n o p s - a i - A n t i g r a v i t y  
 