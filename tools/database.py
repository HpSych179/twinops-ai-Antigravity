import os
import pandas as pd
from typing import Optional, List, Dict, Any

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

def lookup_coach_info(coach_id: str) -> Optional[Dict[str, Any]]:
    """Lookup coach details by ID from data/coaches.csv."""
    path = os.path.join(DATA_DIR, 'coaches.csv')
    if not os.path.exists(path):
        return None
    try:
        df = pd.read_csv(path)
        row = df[df['coach_id'].astype(str).str.strip().str.upper() == coach_id.strip().upper()]
        if row.empty:
            return None
        # Convert types to python native
        res = row.iloc[0].to_dict()
        res['manufacture_year'] = int(res['manufacture_year'])
        res['max_capacity'] = int(res['max_capacity'])
        return res
    except Exception as e:
        print(f"Error in lookup_coach_info: {e}")
        return None

def lookup_maintenance_history(coach_id: str) -> List[Dict[str, Any]]:
    """Lookup maintenance records for a coach by ID from data/maintenance_history.csv."""
    path = os.path.join(DATA_DIR, 'maintenance_history.csv')
    if not os.path.exists(path):
        return []
    try:
        df = pd.read_csv(path)
        rows = df[df['coach_id'].astype(str).str.strip().str.upper() == coach_id.strip().upper()]
        # Sort by date descending
        rows = rows.sort_values(by='maintenance_date', ascending=False)
        return rows.to_dict(orient='records')
    except Exception as e:
        print(f"Error in lookup_maintenance_history: {e}")
        return []

def lookup_fault_history(coach_id: str) -> List[Dict[str, Any]]:
    """Lookup fault records for a coach by ID from data/fault_history.csv."""
    path = os.path.join(DATA_DIR, 'fault_history.csv')
    if not os.path.exists(path):
        return []
    try:
        df = pd.read_csv(path)
        rows = df[df['coach_id'].astype(str).str.strip().str.upper() == coach_id.strip().upper()]
        # Sort by date descending
        rows = rows.sort_values(by='fault_date', ascending=False)
        return rows.to_dict(orient='records')
    except Exception as e:
        print(f"Error in lookup_fault_history: {e}")
        return []
