"""
Mock Data Provider for SecureCommute AI

Provides realistic Bengaluru commute data without external API calls.
Includes traffic, weather, school rush, metro availability, and parking data.
"""

import random
from typing import Dict, List, Any


# Bengaluru locations
LOCATIONS = [
    "Yelahanka", "Hebbal", "MG Road", "Silk Board",
    "Koramangala", "Whitefield", "Electronic City", "Indiranagar"
]

# Congestion-prone areas
CONGESTION_AREAS = ["Hebbal", "Silk Board", "Marathahalli", "Outer Ring Road"]

# Metro-connected locations (locations with direct metro stations)
METRO_CONNECTED_LOCATIONS = [
    "MG Road",
    "Majestic",
    "Indiranagar",
    "Koramangala",
    "Silk Board"
]

# Nearest metro station mapping for locations without direct metro access
NEAREST_METRO_STATION = {
    "Yelahanka": "Majestic",
    "Hebbal": "Majestic",
    "Whitefield": "Indiranagar",
    "Electronic City": "Silk Board"
}


def get_traffic_data(source: str, destination: str) -> Dict[str, Any]:
    """
    Get traffic data for a route between source and destination.
    
    Args:
        source: Starting location
        destination: Ending location
        
    Returns:
        Dictionary with traffic level and congestion areas
    """
    # Simulate traffic based on route
    traffic_levels = ["Light", "Moderate", "Heavy"]
    
    # Routes involving congestion-prone areas tend to have heavier traffic
    if any(area in [source, destination] for area in ["Silk Board", "Hebbal"]):
        level = random.choice(["Moderate", "Heavy", "Heavy"])
    else:
        level = random.choice(traffic_levels)
    
    # Select congestion areas
    num_congested = 1 if level == "Light" else (2 if level == "Moderate" else 3)
    congestion_areas = random.sample(CONGESTION_AREAS, min(num_congested, len(CONGESTION_AREAS)))
    
    return {
        "level": level,
        "congestion_areas": congestion_areas
    }


def get_weather_data() -> Dict[str, Any]:
    """
    Get current weather data for Bengaluru.
    
    Returns:
        Dictionary with weather condition and rain probability
    """
    conditions = ["Clear", "Cloudy", "Rainy"]
    condition = random.choice(conditions)
    
    # Rain probability based on condition
    if condition == "Clear":
        rain_prob = random.randint(0, 20)
    elif condition == "Cloudy":
        rain_prob = random.randint(30, 60)
    else:  # Rainy
        rain_prob = random.randint(70, 100)
    
    return {
        "condition": condition,
        "rain_probability": rain_prob
    }


def get_school_rush_data(time: str) -> Dict[str, Any]:
    """
    Get school rush hour data based on time of day.
    
    Args:
        time: Time string (e.g., "8:30 AM", "3:00 PM")
        
    Returns:
        Dictionary with rush hour status and affected areas
    """
    # Parse time to determine if it's school rush hour
    time_lower = time.lower()
    
    # Morning rush: 7:30 AM - 9:30 AM
    # Evening rush: 2:30 PM - 4:30 PM
    is_rush = False
    if "am" in time_lower:
        # Extract hour
        if "7:" in time_lower or "8:" in time_lower or "9:" in time_lower:
            is_rush = True
    elif "pm" in time_lower:
        if "2:" in time_lower or "3:" in time_lower or "4:" in time_lower:
            is_rush = True
    
    affected_areas = []
    if is_rush:
        # Areas with many schools
        school_areas = ["Yelahanka", "Hebbal", "Koramangala", "Indiranagar"]
        affected_areas = random.sample(school_areas, random.randint(2, 3))
    
    return {
        "is_rush_hour": is_rush,
        "affected_areas": affected_areas
    }


def get_metro_available(source: str, destination: str) -> bool:
    """
    Check if DIRECT metro connectivity exists between source and destination.
    
    Args:
        source: Starting location
        destination: Ending location
        
    Returns:
        Boolean indicating if BOTH locations have direct metro access
    """
    # Direct metro available only if both locations have metro stations
    return source in METRO_CONNECTED_LOCATIONS and destination in METRO_CONNECTED_LOCATIONS


def has_metro_access(location: str) -> bool:
    """
    Check if a location has direct metro station access.
    
    Args:
        location: Location name
        
    Returns:
        Boolean indicating if location has direct metro access
    """
    return location in METRO_CONNECTED_LOCATIONS


def get_nearest_metro_station(location: str) -> str:
    """
    Get the nearest metro station for a location without direct metro access.
    
    Args:
        location: Location name
        
    Returns:
        Name of nearest metro station, or the location itself if it has metro
    """
    if location in METRO_CONNECTED_LOCATIONS:
        return location
    return NEAREST_METRO_STATION.get(location, "Majestic")


def get_parking_status(destination: str) -> Dict[str, Any]:
    """
    Get parking availability status at destination.
    
    Args:
        destination: Destination location
        
    Returns:
        Dictionary with parking status and nearby options
    """
    statuses = ["Available", "Limited", "Full"]
    
    # Commercial areas tend to have limited parking
    if destination in ["MG Road", "Koramangala", "Indiranagar"]:
        status = random.choice(["Limited", "Full", "Limited"])
    else:
        status = random.choice(statuses)
    
    nearby_options = []
    if status in ["Limited", "Full"]:
        nearby_options = ["Street Parking", "Paid Parking Lot", "Mall Parking"]
    
    return {
        "status": status,
        "nearby_options": nearby_options
    }
