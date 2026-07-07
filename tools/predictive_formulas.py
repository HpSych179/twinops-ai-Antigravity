from typing import Dict, Any, List

def calculate_predictive_metrics(
    sensor_status: str,
    sensor_anomalies: List[str],
    runtime_hours: float,
    fault_history_count: int,
    environmental_risk: str,
    wear_multiplier: float
) -> Dict[str, Any]:
    """
    Computes a heuristic health score (0-100), estimated remaining useful life (days), 
    and maintenance priority based on current telemetry, environmental wear, and history.
    """
    health_score = 100.0
    observations = []
    
    # 1. Deduct based on sensor status and anomalies
    if sensor_status == "Critical":
        health_score -= 30.0
        observations.append("Health Score: Deducted 30 pts due to CRITICAL sensor anomalies.")
    elif sensor_status == "Warning":
        health_score -= 15.0
        observations.append("Health Score: Deducted 15 pts due to WARNING sensor anomalies.")
        
    anomaly_deduction = len(sensor_anomalies) * 5.0
    if anomaly_deduction > 0:
        health_score -= min(anomaly_deduction, 20.0)
        observations.append(f"Health Score: Deducted {min(anomaly_deduction, 20.0)} pts for individual telemetry warnings ({len(sensor_anomalies)} found).")
        
    # 2. Deduct based on runtime hours (standard overhaul cycle is 5000 hours)
    runtime_deduction = (runtime_hours / 5000.0) * 20.0
    health_score -= min(runtime_deduction, 25.0)
    observations.append(f"Health Score: Deducted {min(runtime_deduction, 25.0):.1f} pts due to cumulative runtime hours ({runtime_hours:.1f} hrs).")
    
    # 3. Deduct based on fault history frequency
    history_deduction = fault_history_count * 4.0
    health_score -= min(history_deduction, 15.0)
    if fault_history_count > 0:
        observations.append(f"Health Score: Deducted {min(history_deduction, 15.0):.1f} pts due to equipment fault history ({fault_history_count} previous faults).")
        
    # 4. Deduct based on environmental risk level
    if environmental_risk == "High":
        health_score -= 10.0
        observations.append("Health Score: Deducted 10 pts due to High environmental stress environment.")
    elif environmental_risk == "Medium":
        health_score -= 5.0
        observations.append("Health Score: Deducted 5 pts due to Medium environmental stress environment.")
        
    # Clamp health score between 0 and 100
    health_score = max(0.0, min(100.0, health_score))
    health_score = round(health_score, 1)
    
    # 5. Remaining Useful Life (RUL) estimation (Base is 180 days for a perfect coach)
    base_rul = 180.0
    # Health factor scales the RUL
    health_factor = (health_score / 100.0) ** 1.5 # non-linear drop
    estimated_rul = base_rul * health_factor
    # Wear multiplier accelerates RUL consumption
    estimated_rul = estimated_rul / wear_multiplier
    # Clamp estimated RUL
    estimated_rul = int(max(0, min(180, estimated_rul)))
    
    # If sensor is Critical, override RUL to 0 or 1 day
    if sensor_status == "Critical":
        estimated_rul = min(estimated_rul, 1)
        observations.append("Predictive RUL: Override to immediate warning (0-1 days) due to CRITICAL sensor readings.")
        
    # 6. Determine Maintenance Priority
    if health_score < 50.0 or sensor_status == "Critical":
        priority = "Immediate"
    elif health_score < 70.0 or estimated_rul <= 14:
        priority = "High"
    elif health_score < 85.0 or estimated_rul <= 45:
        priority = "Medium"
    else:
        priority = "Low"
        
    return {
        "health_score": health_score,
        "remaining_useful_life_days": estimated_rul,
        "priority": priority,
        "observations": observations
    }
