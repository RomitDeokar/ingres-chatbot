# Utility functions and helpers

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
import re
import datetime

def format_number(num: float, decimals: int = 2) -> str:
    """Format number with appropriate units"""
    if pd.isna(num):
        return "N/A"
    
    if num >= 1e9:
        return f"{num / 1e9:.{decimals}f}B"
    elif num >= 1e6:
        return f"{num / 1e6:.{decimals}f}M"
    elif num >= 1e3:
        return f"{num / 1e3:.{decimals}f}K"
    else:
        return f"{num:.{decimals}f}"

def categorize_extraction_stage(stage: float) -> str:
    """Categorize extraction stage"""
    if pd.isna(stage):
        return "unknown"
    
    if stage < 70:
        return "safe"
    elif stage < 90:
        return "semi_critical"
    elif stage < 100:
        return "critical"
    else:
        return "over_exploited"

def validate_coordinates(lat: float, lon: float) -> bool:
    """Validate if coordinates are within India bounds"""
    # Approximate bounds for India
    INDIA_BOUNDS = {
        'lat_min': 6.0,
        'lat_max': 37.0,
        'lon_min': 68.0,
        'lon_max': 97.5
    }
    
    if pd.isna(lat) or pd.isna(lon):
        return False
    
    return (INDIA_BOUNDS['lat_min'] <= lat <= INDIA_BOUNDS['lat_max'] and 
            INDIA_BOUNDS['lon_min'] <= lon <= INDIA_BOUNDS['lon_max'])

def clean_location_name(name: str) -> str:
    """Clean and standardize location names"""
    if pd.isna(name) or not isinstance(name, str):
        return ""
    
    # Remove extra spaces and standardize case
    cleaned = re.sub(r'\s+', ' ', name.strip().title())
    
    # Common corrections
    corrections = {
        'Tamilnadu': 'Tamil Nadu',
        'Andhrapradesh': 'Andhra Pradesh',
        'Madhyapradesh': 'Madhya Pradesh',
        'Uttarpradesh': 'Uttar Pradesh',
        'Himachalpradesh': 'Himachal Pradesh',
        'Arunachalpradesh': 'Arunachal Pradesh'
    }
    
    for wrong, correct in corrections.items():
        if wrong.lower() in cleaned.lower():
            cleaned = cleaned.replace(wrong, correct)
    
    return cleaned

def calculate_sustainability_index(recharge: float, extraction: float) -> float:
    """Calculate sustainability index"""
    if pd.isna(recharge) or pd.isna(extraction) or recharge == 0:
        return 0.0
    
    return min(100.0, (recharge / extraction) * 100)

def get_season_from_month(month: int) -> str:
    """Get season from month number"""
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Summer"
    elif month in [6, 7, 8, 9]:
        return "Monsoon"
    elif month in [10, 11]:
        return "Post-Monsoon"
    else:
        return "Unknown"

def extract_year_from_string(text: str) -> Optional[int]:
    """Extract year from text string"""
    if not isinstance(text, str):
        return None
    
    # Look for 4-digit year pattern
    year_match = re.search(r'\b(20[0-9]{2})\b', text)
    if year_match:
        return int(year_match.group(1))
    
    return None

def calculate_trend(values: List[float]) -> Dict[str, Any]:
    """Calculate trend direction and strength"""
    if len(values) < 2:
        return {"direction": "insufficient_data", "strength": 0, "slope": 0}
    
    # Remove NaN values
    clean_values = [v for v in values if not pd.isna(v)]
    
    if len(clean_values) < 2:
        return {"direction": "insufficient_data", "strength": 0, "slope": 0}
    
    # Calculate simple linear trend
    x = range(len(clean_values))
    slope = np.polyfit(x, clean_values, 1)[0]
    
    # Determine direction
    if abs(slope) < 0.1:
        direction = "stable"
    elif slope > 0:
        direction = "increasing"
    else:
        direction = "decreasing"
    
    # Calculate strength (correlation coefficient)
    correlation = np.corrcoef(x, clean_values)[0, 1] if len(clean_values) > 1 else 0
    strength = abs(correlation) if not pd.isna(correlation) else 0
    
    return {
        "direction": direction,
        "strength": strength,
        "slope": slope
    }

def generate_summary_stats(data: pd.DataFrame, column: str) -> Dict[str, float]:
    """Generate summary statistics for a column"""
    if column not in data.columns or data[column].empty:
        return {}
    
    series = data[column].dropna()
    
    if series.empty:
        return {}
    
    return {
        "count": len(series),
        "mean": series.mean(),
        "median": series.median(),
        "std": series.std(),
        "min": series.min(),
        "max": series.max(),
        "q25": series.quantile(0.25),
        "q75": series.quantile(0.75)
    }

def create_data_quality_report(data: pd.DataFrame) -> Dict[str, Any]:
    """Create data quality report"""
    report = {
        "total_rows": len(data),
        "total_columns": len(data.columns),
        "missing_data": {},
        "data_types": {},
        "unique_values": {}
    }
    
    for column in data.columns:
        missing_count = data[column].isna().sum()
        missing_percentage = (missing_count / len(data)) * 100
        
        report["missing_data"][column] = {
            "count": missing_count,
            "percentage": missing_percentage
        }
        
        report["data_types"][column] = str(data[column].dtype)
        
        if data[column].dtype == 'object':
            report["unique_values"][column] = data[column].nunique()
    
    return report

def format_datetime(dt: datetime.datetime) -> str:
    """Format datetime for display"""
    if pd.isna(dt):
        return "N/A"
    
    if isinstance(dt, str):
        try:
            dt = datetime.datetime.fromisoformat(dt)
        except:
            return dt
    
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def safe_division(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Perform safe division with default value"""
    if pd.isna(numerator) or pd.isna(denominator) or denominator == 0:
        return default
    
    return numerator / denominator
