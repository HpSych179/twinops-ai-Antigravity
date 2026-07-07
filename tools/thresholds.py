from typing import Dict, Any, List

def check_sensor_thresholds(temperature: float, vibration: float, runtime_hours: float) -> Dict[str, Any]:
    """
    Checks axle temperature, vibration, and runtime hours against industrial railway standards.
    
    Standards:
    - Temperature: Normal <= 75 C, Warning 75-85 C, Critical > 85 C (Hot box detection limit)
    - Vibration (RMS): Normal <= 4.5 mm/s, Warning 4.5-7.1 mm/s, Critical > 7.1 mm/s (ISO 10816 standards)
    - Runtime: Overhaul due at 5000 hours. Warning > 4000 hours, Critical > 5000 hours.
    """
    anomalies = []
    status = "Normal"
    
    # Check Temperature
    if temperature > 85.0:
        anomalies.append(f"CRITICAL: Axle bearing temperature is extremely high ({temperature}°C). Imminent hot box failure risk.")
        status = "Critical"
    elif temperature > 75.0:
        anomalies.append(f"WARNING: Axle bearing temperature is elevated ({temperature}°C). Increased wear detected.")
        if status != "Critical":
            status = "Warning"
            
    # Check Vibration
    if vibration > 7.1:
        anomalies.append(f"CRITICAL: Axle vibration levels are dangerous ({vibration} mm/s RMS). Immediate derailment/suspension hazard.")
        status = "Critical"
    elif vibration > 4.5:
        anomalies.append(f"WARNING: Axle vibration levels are elevated ({vibration} mm/s RMS). Suspected wheel flat spots or damper degradation.")
        if status != "Critical":
            status = "Warning"
            
    # Check Runtime
    if runtime_hours > 5000.0:
        anomalies.append(f"CRITICAL: Cumulative operating runtime ({runtime_hours:.1f} hrs) exceeds the 5000-hr safety limit for major overhaul.")
        status = "Critical"
    elif runtime_hours > 4000.0:
        anomalies.append(f"WARNING: Cumulative operating runtime ({runtime_hours:.1f} hrs) is approaching major overhaul limit (5000 hrs).")
        if status != "Critical":
            status = "Warning"
            
    return {
        "status": status,
        "anomalies": anomalies
    }
