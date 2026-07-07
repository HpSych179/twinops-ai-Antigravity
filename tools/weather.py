from typing import Dict, Any, List

def get_environmental_impact(humidity: float, passenger_load: int, max_capacity: int = 72) -> Dict[str, Any]:
    """
    Computes environmental risk factor and wear multiplier based on climate and occupancy.
    
    Inputs:
    - humidity: Relative humidity percentage (0 - 100)
    - passenger_load: Current passenger count
    - max_capacity: Max seat capacity of the coach
    """
    observations = []
    wear_multiplier = 1.0
    
    # Analyze Humidity
    if humidity > 80.0:
        wear_multiplier += 0.20
        observations.append(f"High Relative Humidity ({humidity}%): Increases rust, corrosion speed on under-chassis components, and insulation degradation.")
    elif humidity > 60.0:
        wear_multiplier += 0.05
        observations.append(f"Moderate Relative Humidity ({humidity}%): Standard humid environment; minor moisture risk.")
    else:
        observations.append(f"Low Relative Humidity ({humidity}%): Ideal moisture level, dry environment.")
        
    # Analyze Passenger Load
    load_ratio = passenger_load / max_capacity if max_capacity > 0 else 0
    if load_ratio > 1.1:
        wear_multiplier += 0.25
        observations.append(f"Overloaded ({passenger_load}/{max_capacity} passengers - {load_ratio:.1%}): Severe structural, suspension, and HVAC load stress.")
    elif load_ratio > 0.85:
        wear_multiplier += 0.10
        observations.append(f"High Occupancy ({passenger_load}/{max_capacity} passengers - {load_ratio:.1%}): Elevated load on suspension dampers and climate control.")
    elif load_ratio < 0.20:
        observations.append(f"Light Occupancy ({passenger_load}/{max_capacity} passengers - {load_ratio:.1%}): Minimal dynamic loading stress.")
    else:
        observations.append(f"Normal Occupancy ({passenger_load}/{max_capacity} passengers - {load_ratio:.1%}): Normal operating load stress.")
        
    # Determine Risk Level
    if wear_multiplier >= 1.30:
        risk_level = "High"
    elif wear_multiplier >= 1.10:
        risk_level = "Medium"
    else:
        risk_level = "Low"
        
    return {
        "risk_level": risk_level,
        "wear_multiplier": round(wear_multiplier, 2),
        "observations": observations
    }
