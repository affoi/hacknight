"""
AI-Powered Recommendation Engine for SecureCommute AI

Analyzes multiple commute factors (traffic, weather, metro, school rush, parking)
to generate intelligent multi-modal route recommendations with explainable reasoning.
"""

from typing import Dict, Any, Tuple
import random


# Base ETA estimates (in minutes) for different route types
BASE_ETA_SHORT = 15  # Short routes (within same area)
BASE_ETA_MEDIUM = 30  # Medium routes (cross-city)
BASE_ETA_LONG = 45  # Long routes (opposite ends of city)

# Transport mode base times (in minutes)
BMTC_TO_METRO_TIME = 20  # Time to reach metro station via BMTC
CAB_TO_METRO_TIME = 15   # Time to reach metro station via Cab
METRO_TRAVEL_TIME = 10   # Base metro travel time

# Traffic multipliers
TRAFFIC_MULTIPLIERS = {
    "Light": 1.0,
    "Moderate": 1.2,
    "Heavy": 1.5
}

# Weather multipliers
WEATHER_MULTIPLIERS = {
    "Clear": 1.0,
    "Cloudy": 1.1,
    "Rainy": 1.3
}

# School rush multiplier
SCHOOL_RUSH_MULTIPLIER = 1.2

# Cost estimates (in INR) for different transport modes
COST_ESTIMATES = {
    "direct_metro": {"min": 30, "max": 60},
    "bmtc_metro": {"min": 45, "max": 80},  # BMTC + Metro
    "cab_metro": {"min": 180, "max": 320},  # Cab + Metro
    "metro_cab": {"min": 180, "max": 320},  # Metro + Cab
    "direct_cab": {"min": 250, "max": 500},
    "direct_bmtc": {"min": 15, "max": 40}
}

# Waiting time estimates (in minutes)
WAIT_TIME_ESTIMATES = {
    "metro": {"min": 3, "max": 6},
    "bmtc": {"min": 5, "max": 12},
    "cab": {"min": 2, "max": 8}
}

# Distance estimates (in km) for different route pairs
DISTANCE_ESTIMATES = {
    ("Yelahanka", "Indiranagar"): 18,
    ("Yelahanka", "MG Road"): 16,
    ("Yelahanka", "Electronic City"): 35,
    ("Yelahanka", "Whitefield"): 28,
    ("Hebbal", "Indiranagar"): 14,
    ("Hebbal", "MG Road"): 12,
    ("Hebbal", "Koramangala"): 16,
    ("MG Road", "Indiranagar"): 6,
    ("MG Road", "Koramangala"): 8,
    ("Whitefield", "Electronic City"): 22,
    ("Koramangala", "Indiranagar"): 5,
    ("Silk Board", "Electronic City"): 12
}

# Comfort levels for different transport modes
COMFORT_LEVELS = {
    "direct_cab": "High",
    "direct_metro": "High",
    "cab_metro": "High",
    "metro_cab": "High",
    "bmtc_metro": "Medium",
    "direct_bmtc": "Low"
}

# Number of transfers for each route type
TRANSFER_COUNTS = {
    "direct_cab": 0,
    "direct_metro": 0,
    "cab_metro": 1,
    "metro_cab": 1,
    "bmtc_metro": 1,
    "direct_bmtc": 0
}


def generate_recommendation(
    source: str,
    destination: str,
    time: str,
    commute_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Generate AI-powered multi-modal commute recommendation based on user priority.
    
    Analyzes traffic, weather, metro availability, school rush, parking, and user preferences
    to recommend the optimal route with explainable reasoning.
    
    Args:
        source: Starting location
        destination: Ending location
        time: Departure time (e.g., "8:30 AM")
        commute_data: Dictionary containing:
            - traffic: {level, congestion_areas}
            - weather: {condition, rain_probability}
            - school_rush: {is_rush_hour, affected_areas}
            - metro_available: bool (direct metro between source and destination)
            - parking: {status, nearby_options}
            - source_has_metro: bool
            - destination_has_metro: bool
            - nearest_metro_source: str
            - nearest_metro_destination: str
            - priority: str (time, budget, comfort, safety)
    
    Returns:
        Dictionary with:
            - recommended_route: str
            - transport_mode: str
            - nearest_metro_station_used: str or None
            - eta_minutes: int
            - estimated_cost: int
            - estimated_wait_time_minutes: int
            - confidence_score: str
            - reason: str (AI-generated explanation)
            - traffic: str
            - weather: str
            - risk_level: str
    """
    # Extract commute data
    traffic = commute_data["traffic"]
    weather = commute_data["weather"]
    school_rush = commute_data["school_rush"]
    metro_available = commute_data["metro_available"]
    parking = commute_data["parking"]
    source_has_metro = commute_data.get("source_has_metro", False)
    destination_has_metro = commute_data.get("destination_has_metro", False)
    nearest_metro_source = commute_data.get("nearest_metro_source", "Majestic")
    nearest_metro_destination = commute_data.get("nearest_metro_destination", "Majestic")
    priority = commute_data.get("priority", "time")
    
    traffic_level = traffic["level"]
    weather_condition = weather["condition"]
    congestion_areas = traffic["congestion_areas"]
    is_school_rush = school_rush["is_rush_hour"]
    
    # Generate all possible routes
    all_routes = _generate_all_possible_routes(
        source, destination, time,
        traffic_level, weather_condition,
        metro_available, source_has_metro, destination_has_metro,
        nearest_metro_source, nearest_metro_destination,
        is_school_rush
    )
    
    # Rank routes based on priority
    ranked_routes = _rank_routes_by_priority(all_routes, priority, traffic_level, weather_condition)
    
    # Get top 3 routes
    primary_route = ranked_routes[0]
    alternative_routes = ranked_routes[1:3] if len(ranked_routes) > 1 else []
    
    # Build route comparison
    route_comparison = _build_route_comparison(ranked_routes[:3])
    
    # Calculate confidence score
    confidence_score = _calculate_confidence_score(
        traffic_level, weather_condition, primary_route["route_type"], priority
    )
    
    # Assign risk level
    risk_level = _assign_risk_level(traffic_level, weather_condition, is_school_rush)
    
    # Generate AI-powered reasoning
    reason = _generate_multi_route_reasoning(
        primary_route, alternative_routes, source, destination,
        traffic_level, weather_condition, congestion_areas,
        is_school_rush, school_rush.get("affected_areas", []),
        parking, time, priority
    )
    
    return {
        "recommended_route": {
            "rank": 1,
            "transport_mode": primary_route["transport_mode"],
            "route": primary_route["route_description"],
            "eta_minutes": primary_route["eta_minutes"],
            "estimated_cost": primary_route["estimated_cost"],
            "estimated_wait_time_minutes": primary_route["estimated_wait_time"],
            "estimated_distance_km": primary_route["estimated_distance_km"],
            "comfort_level": primary_route["comfort_level"],
            "transfers": primary_route["transfers"]
        },
        "alternative_routes": [
            {
                "rank": i + 2,
                "transport_mode": route["transport_mode"],
                "route": route["route_description"],
                "eta_minutes": route["eta_minutes"],
                "estimated_cost": route["estimated_cost"],
                "estimated_distance_km": route["estimated_distance_km"],
                "comfort_level": route["comfort_level"],
                "transfers": route["transfers"]
            }
            for i, route in enumerate(alternative_routes)
        ],
        "route_comparison": route_comparison,
        "confidence_score": confidence_score,
        "reason": reason,
        "traffic": traffic_level,
        "weather": weather_condition,
        "risk_level": risk_level
    }


def _generate_all_possible_routes(
    source, destination, time,
    traffic_level, weather_condition,
    metro_available, source_has_metro, destination_has_metro,
    nearest_metro_source, nearest_metro_destination,
    is_school_rush
) -> list:
    """Generate all possible route options."""
    routes = []
    is_late_night = _is_late_night(time)
    
    # Route 1: Direct Cab
    routes.append(_create_route_option(
        "direct_cab", source, destination, None,
        traffic_level, weather_condition, is_school_rush,
        source_has_metro, destination_has_metro
    ))
    
    # Route 2: Direct Metro (if available)
    if metro_available and source_has_metro and destination_has_metro:
        routes.append(_create_route_option(
            "direct_metro", source, destination, None,
            traffic_level, weather_condition, is_school_rush,
            source_has_metro, destination_has_metro
        ))
    
    # Route 3: BMTC + Metro (if destination has metro and not late night)
    if destination_has_metro and not source_has_metro and not is_late_night:
        routes.append(_create_route_option(
            "bmtc_metro", source, destination, nearest_metro_source,
            traffic_level, weather_condition, is_school_rush,
            source_has_metro, destination_has_metro
        ))
    
    # Route 4: Cab + Metro (if destination has metro)
    if destination_has_metro and not source_has_metro:
        routes.append(_create_route_option(
            "cab_metro", source, destination, nearest_metro_source,
            traffic_level, weather_condition, is_school_rush,
            source_has_metro, destination_has_metro
        ))
    
    # Route 5: Direct BMTC (if not late night)
    if not is_late_night:
        routes.append(_create_route_option(
            "direct_bmtc", source, destination, None,
            traffic_level, weather_condition, is_school_rush,
            source_has_metro, destination_has_metro
        ))
    
    return routes


def _create_route_option(
    route_type, source, destination, metro_station,
    traffic_level, weather_condition, is_school_rush,
    source_has_metro, destination_has_metro
) -> dict:
    """Create a complete route option with all details."""
    # Generate route description
    if route_type == "direct_cab":
        route_desc = f"Cab: {source} → {destination}"
        transport_mode = "Direct Cab"
    elif route_type == "direct_metro":
        route_desc = f"Metro: {source} → {destination}"
        transport_mode = "Direct Metro"
    elif route_type == "bmtc_metro":
        route_desc = f"BMTC Bus from {source} to {metro_station} + Metro to {destination}"
        transport_mode = "Hybrid BMTC + Metro"
    elif route_type == "cab_metro":
        route_desc = f"Cab to {metro_station} + Metro to {destination}"
        transport_mode = "Hybrid Cab + Metro"
    elif route_type == "direct_bmtc":
        route_desc = f"BMTC Bus: {source} → {destination}"
        transport_mode = "Direct BMTC"
    else:
        route_desc = f"{source} → {destination}"
        transport_mode = "Unknown"
    
    # Calculate all metrics
    eta_minutes = _calculate_eta(
        source, destination, traffic_level, weather_condition,
        is_school_rush, route_type, source_has_metro, destination_has_metro
    )
    
    estimated_cost = _calculate_cost(route_type, source, destination)
    estimated_wait_time = _calculate_wait_time(route_type, traffic_level)
    estimated_distance_km = _calculate_distance(source, destination, route_type)
    comfort_level = COMFORT_LEVELS.get(route_type, "Medium")
    transfers = TRANSFER_COUNTS.get(route_type, 0)
    
    return {
        "route_type": route_type,
        "transport_mode": transport_mode,
        "route_description": route_desc,
        "eta_minutes": eta_minutes,
        "estimated_cost": estimated_cost,
        "estimated_wait_time": estimated_wait_time,
        "estimated_distance_km": estimated_distance_km,
        "comfort_level": comfort_level,
        "transfers": transfers,
        "metro_station": metro_station
    }


def _calculate_distance(source: str, destination: str, route_type: str) -> int:
    """Calculate estimated distance in kilometers."""
    # Check direct distance
    direct_distance = DISTANCE_ESTIMATES.get((source, destination))
    if not direct_distance:
        # Try reverse
        direct_distance = DISTANCE_ESTIMATES.get((destination, source))
    
    if not direct_distance:
        # Estimate based on route type
        if "long" in route_type or source in ["Yelahanka", "Whitefield", "Electronic City"]:
            direct_distance = random.randint(20, 35)
        else:
            direct_distance = random.randint(10, 18)
    
    # Add distance for hybrid routes (detour to metro station)
    if route_type in ["bmtc_metro", "cab_metro", "metro_cab"]:
        return direct_distance + random.randint(2, 5)  # Add detour distance
    
    return direct_distance


def _rank_routes_by_priority(routes: list, priority: str, traffic_level: str, weather_condition: str) -> list:
    """Rank routes based on user priority."""
    if priority == "time":
        # Sort by ETA (fastest first)
        return sorted(routes, key=lambda r: r["eta_minutes"])
    
    elif priority == "budget":
        # Sort by cost (cheapest first)
        return sorted(routes, key=lambda r: r["estimated_cost"])
    
    elif priority == "comfort":
        # Sort by comfort level and transfers
        comfort_order = {"High": 0, "Medium": 1, "Low": 2}
        return sorted(routes, key=lambda r: (comfort_order.get(r["comfort_level"], 1), r["transfers"]))
    
    elif priority == "safety":
        # Prefer metro and cab, avoid BMTC in bad weather
        def safety_score(route):
            score = 0
            if "metro" in route["route_type"]:
                score -= 2  # Metro is safer
            if "cab" in route["route_type"]:
                score -= 1  # Cab is safe
            if weather_condition == "Rainy" and "bmtc" in route["route_type"]:
                score += 3  # Avoid BMTC in rain
            return score
        return sorted(routes, key=safety_score)
    
    elif priority == "shortest_distance":
        # Sort by distance (shortest first)
        return sorted(routes, key=lambda r: r["estimated_distance_km"])
    
    else:
        # Default: sort by ETA
        return sorted(routes, key=lambda r: r["eta_minutes"])


def _build_route_comparison(routes: list) -> list:
    """Build route comparison data."""
    comparison = []
    for route in routes:
        comparison.append({
            "route_type": route["transport_mode"],
            "eta_minutes": route["eta_minutes"],
            "estimated_cost": route["estimated_cost"],
            "comfort_level": route["comfort_level"],
            "transfers": route["transfers"],
            "safety_level": "High" if "metro" in route["route_type"] or "cab" in route["route_type"] else "Medium"
        })
    return comparison


def _generate_multi_route_reasoning(
    primary_route, alternative_routes, source, destination,
    traffic_level, weather_condition, congestion_areas,
    is_school_rush, school_rush_areas,
    parking, time, priority
) -> str:
    """Generate reasoning for multi-route recommendation."""
    reasons = []
    
    # Traffic analysis
    if traffic_level == "Heavy":
        if congestion_areas:
            reasons.append(f"severe congestion detected near {congestion_areas[0]}")
        else:
            reasons.append("heavy traffic conditions across the route")
    elif traffic_level == "Moderate":
        reasons.append("moderate traffic flow")
    
    # Weather analysis
    if weather_condition == "Rainy":
        reasons.append("rainfall expected which may cause delays on surface roads")
    elif weather_condition == "Cloudy":
        reasons.append("cloudy conditions with possible rain")
    
    # School rush analysis
    if is_school_rush and school_rush_areas:
        reasons.append(f"school rush hour affecting {school_rush_areas[0]} area")
    
    # Build reasoning
    reasoning = f"AI analysis detected {', '.join(reasons) if reasons else 'favorable commute conditions'}. "
    
    # Priority-specific reasoning
    if priority == "time":
        reasoning += f"Since the user prioritized fastest travel time, the system selected {primary_route['transport_mode']} as the primary recommendation with {primary_route['eta_minutes']}-minute ETA. "
        if alternative_routes:
            alt_eta = alternative_routes[0]['eta_minutes']
            reasoning += f"Alternative routes offering lower cost were deprioritized due to {alt_eta - primary_route['eta_minutes']}-minute longer travel time."
    
    elif priority == "budget":
        reasoning += f"Since the user prioritized budget-friendly travel, the system selected {primary_route['transport_mode']} as the primary recommendation. "
        if alternative_routes:
            alt_cost = alternative_routes[-1]['estimated_cost'] if len(alternative_routes) > 1 else alternative_routes[0]['estimated_cost']
            savings_percent = int(((alt_cost - primary_route['estimated_cost']) / alt_cost) * 100)
            reasoning += f"Although ETA is moderately higher, the route reduces travel cost by approximately {savings_percent}% compared to faster alternatives."
    
    elif priority == "comfort":
        reasoning += f"Since the user prioritized comfort, the system selected {primary_route['transport_mode']} with {primary_route['comfort_level'].lower()} comfort level and {primary_route['transfers']} transfer(s). "
        reasoning += "This route minimizes passenger inconvenience through AC transport and reduced transfers."
    
    elif priority == "safety":
        reasoning += f"Since the user prioritized safety, the system selected {primary_route['transport_mode']} as the safest option. "
        if _is_late_night(time):
            reasoning += "Late-night hours prioritize secure door-to-door transport with real-time tracking."
        else:
            reasoning += "This route provides maximum passenger security through reliable transit modes and well-connected areas."
    
    elif priority == "shortest_distance":
        reasoning += f"Since the user prioritized shortest distance, the system selected {primary_route['transport_mode']} covering approximately {primary_route['estimated_distance_km']} km. "
        reasoning += "This route minimizes geographical travel distance while maintaining reasonable travel time."
    
    # Parking consideration
    if parking["status"] == "Limited":
        reasoning += " Note: Limited parking at destination, consider nearby alternatives."
    elif parking["status"] == "Full":
        reasoning += " Note: Parking typically full at destination, plan accordingly."
    
    return reasoning.strip()


def _determine_transport_mode_by_priority(
    source: str,
    destination: str,
    time: str,
    traffic_level: str,
    weather_condition: str,
    metro_available: bool,
    source_has_metro: bool,
    destination_has_metro: bool,
    nearest_metro_source: str,
    nearest_metro_destination: str,
    is_school_rush: bool,
    priority: str
) -> Dict[str, Any]:
    """
    Determine the optimal transport mode based on user priority.
    
    Returns:
        Dictionary with transport_mode, route_description, nearest_metro_station, route_type
    """
    is_late_night = _is_late_night(time)
    
    # PRIORITY: TIME - Fastest route
    if priority == "time":
        return _get_fastest_route(
            source, destination, time, traffic_level, weather_condition,
            metro_available, source_has_metro, destination_has_metro,
            nearest_metro_source, nearest_metro_destination, is_late_night
        )
    
    # PRIORITY: BUDGET - Cheapest route
    elif priority == "budget":
        return _get_cheapest_route(
            source, destination, time, traffic_level, weather_condition,
            metro_available, source_has_metro, destination_has_metro,
            nearest_metro_source, nearest_metro_destination, is_late_night
        )
    
    # PRIORITY: COMFORT - Most comfortable route
    elif priority == "comfort":
        return _get_most_comfortable_route(
            source, destination, time, traffic_level, weather_condition,
            metro_available, source_has_metro, destination_has_metro,
            nearest_metro_source, nearest_metro_destination, is_late_night
        )
    
    # PRIORITY: SAFETY - Safest route
    elif priority == "safety":
        return _get_safest_route(
            source, destination, time, traffic_level, weather_condition,
            metro_available, source_has_metro, destination_has_metro,
            nearest_metro_source, nearest_metro_destination, is_late_night
        )
    
    # Default to time priority
    else:
        return _get_fastest_route(
            source, destination, time, traffic_level, weather_condition,
            metro_available, source_has_metro, destination_has_metro,
            nearest_metro_source, nearest_metro_destination, is_late_night
        )


def _get_fastest_route(
    source, destination, time, traffic_level, weather_condition,
    metro_available, source_has_metro, destination_has_metro,
    nearest_metro_source, nearest_metro_destination, is_late_night
) -> Dict[str, Any]:
    """Get the fastest route (TIME priority)."""
    # Prefer direct cab for speed
    if traffic_level == "Light":
        return {
            "transport_mode": "Direct Cab",
            "route_description": f"Cab: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_cab"
        }
    
    # Heavy traffic - check metro options
    if metro_available and source_has_metro and destination_has_metro:
        return {
            "transport_mode": "Direct Metro",
            "route_description": f"Metro: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_metro"
        }
    
    # Destination has metro - cab to metro is faster than BMTC
    if destination_has_metro and not source_has_metro:
        return {
            "transport_mode": "Hybrid Cab + Metro",
            "route_description": f"Cab to {nearest_metro_source} + Metro to {destination}",
            "nearest_metro_station": nearest_metro_source,
            "route_type": "cab_metro"
        }
    
    # Default to direct cab
    return {
        "transport_mode": "Direct Cab",
        "route_description": f"Cab: {source} → {destination}",
        "nearest_metro_station": None,
        "route_type": "direct_cab"
    }


def _get_cheapest_route(
    source, destination, time, traffic_level, weather_condition,
    metro_available, source_has_metro, destination_has_metro,
    nearest_metro_source, nearest_metro_destination, is_late_night
) -> Dict[str, Any]:
    """Get the cheapest route (BUDGET priority)."""
    # Late night - limited public transport
    if is_late_night:
        return {
            "transport_mode": "Direct Cab",
            "route_description": f"Cab: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_cab"
        }
    
    # Direct metro is cheapest if available
    if metro_available and source_has_metro and destination_has_metro:
        return {
            "transport_mode": "Direct Metro",
            "route_description": f"Metro: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_metro"
        }
    
    # BMTC + Metro is next cheapest
    if destination_has_metro and not source_has_metro:
        return {
            "transport_mode": "Hybrid BMTC + Metro",
            "route_description": f"BMTC Bus from {source} to {nearest_metro_source} + Metro to {destination}",
            "nearest_metro_station": nearest_metro_source,
            "route_type": "bmtc_metro"
        }
    
    # Direct BMTC for non-metro routes
    return {
        "transport_mode": "Direct BMTC",
        "route_description": f"BMTC Bus: {source} → {destination}",
        "nearest_metro_station": None,
        "route_type": "direct_bmtc"
    }


def _get_most_comfortable_route(
    source, destination, time, traffic_level, weather_condition,
    metro_available, source_has_metro, destination_has_metro,
    nearest_metro_source, nearest_metro_destination, is_late_night
) -> Dict[str, Any]:
    """Get the most comfortable route (COMFORT priority)."""
    # Direct cab is most comfortable (AC, no transfers)
    if traffic_level == "Light" or is_late_night:
        return {
            "transport_mode": "Direct Cab",
            "route_description": f"Cab: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_cab"
        }
    
    # Direct metro is comfortable (AC, no traffic)
    if metro_available and source_has_metro and destination_has_metro:
        return {
            "transport_mode": "Direct Metro",
            "route_description": f"Metro: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_metro"
        }
    
    # Cab + Metro (fewer transfers than BMTC + Metro)
    if destination_has_metro and not source_has_metro:
        return {
            "transport_mode": "Hybrid Cab + Metro",
            "route_description": f"Cab to {nearest_metro_source} + Metro to {destination}",
            "nearest_metro_station": nearest_metro_source,
            "route_type": "cab_metro"
        }
    
    # Default to direct cab for comfort
    return {
        "transport_mode": "Direct Cab",
        "route_description": f"Cab: {source} → {destination}",
        "nearest_metro_station": None,
        "route_type": "direct_cab"
    }


def _get_safest_route(
    source, destination, time, traffic_level, weather_condition,
    metro_available, source_has_metro, destination_has_metro,
    nearest_metro_source, nearest_metro_destination, is_late_night
) -> Dict[str, Any]:
    """Get the safest route (SAFETY priority)."""
    # Late night - direct cab is safest
    if is_late_night:
        return {
            "transport_mode": "Direct Cab",
            "route_description": f"Cab: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_cab"
        }
    
    # Metro is safe and reliable
    if metro_available and source_has_metro and destination_has_metro:
        return {
            "transport_mode": "Direct Metro",
            "route_description": f"Metro: {source} → {destination}",
            "nearest_metro_station": None,
            "route_type": "direct_metro"
        }
    
    # Rainy weather - prefer metro combinations
    if weather_condition == "Rainy" and destination_has_metro:
        if source_has_metro:
            return {
                "transport_mode": "Direct Metro",
                "route_description": f"Metro: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_metro"
            }
        else:
            return {
                "transport_mode": "Hybrid Cab + Metro",
                "route_description": f"Cab to {nearest_metro_source} + Metro to {destination}",
                "nearest_metro_station": nearest_metro_source,
                "route_type": "cab_metro"
            }
    
    # Default to cab for safety
    return {
        "transport_mode": "Direct Cab",
        "route_description": f"Cab: {source} → {destination}",
        "nearest_metro_station": None,
        "route_type": "direct_cab"
    }


def _determine_transport_mode(
    source: str,
    destination: str,
    time: str,
    traffic_level: str,
    weather_condition: str,
    metro_available: bool,
    source_has_metro: bool,
    destination_has_metro: bool,
    nearest_metro_source: str,
    nearest_metro_destination: str,
    is_school_rush: bool
) -> Dict[str, Any]:
    """
    Determine the optimal transport mode based on conditions.
    
    Returns:
        Dictionary with transport_mode, route_description, nearest_metro_station, route_type
    """
    # Check if it's late night (prioritize safer direct cab)
    is_late_night = _is_late_night(time)
    
    # RULE 1: Both source and destination have direct metro access
    if metro_available and source_has_metro and destination_has_metro:
        if traffic_level == "Heavy" or weather_condition == "Rainy":
            return {
                "transport_mode": "Direct Metro",
                "route_description": f"Metro: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_metro"
            }
        elif traffic_level == "Moderate":
            # Moderate traffic - metro still good option
            return {
                "transport_mode": "Direct Metro",
                "route_description": f"Metro: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_metro"
            }
        else:
            # Light traffic - cab is fine
            return {
                "transport_mode": "Direct Cab",
                "route_description": f"Cab: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_cab"
            }
    
    # RULE 2: Only destination has metro (hybrid route needed)
    elif destination_has_metro and not source_has_metro:
        if traffic_level == "Heavy" or (weather_condition == "Rainy" and not is_late_night):
            # Use BMTC + Metro for heavy traffic/rain
            return {
                "transport_mode": "Hybrid BMTC + Metro",
                "route_description": f"BMTC Bus from {source} to {nearest_metro_source} + Metro to {destination}",
                "nearest_metro_station": nearest_metro_source,
                "route_type": "bmtc_metro"
            }
        elif traffic_level == "Moderate" and not is_late_night:
            # Cab to metro station + Metro
            return {
                "transport_mode": "Hybrid Cab + Metro",
                "route_description": f"Cab to {nearest_metro_source} + Metro to {destination}",
                "nearest_metro_station": nearest_metro_source,
                "route_type": "cab_metro"
            }
        else:
            # Light traffic or late night - direct cab
            return {
                "transport_mode": "Direct Cab",
                "route_description": f"Cab: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_cab"
            }
    
    # RULE 3: Only source has metro (less common, but handle it)
    elif source_has_metro and not destination_has_metro:
        if is_late_night or traffic_level == "Light":
            return {
                "transport_mode": "Direct Cab",
                "route_description": f"Cab: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_cab"
            }
        else:
            # Metro + Cab for last mile
            return {
                "transport_mode": "Hybrid Metro + Cab",
                "route_description": f"Metro to {nearest_metro_destination} + Cab to {destination}",
                "nearest_metro_station": nearest_metro_destination,
                "route_type": "metro_cab"
            }
    
    # RULE 4: Neither has metro - pure surface transport
    else:
        if traffic_level == "Light" or is_late_night:
            return {
                "transport_mode": "Direct Cab",
                "route_description": f"Cab: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_cab"
            }
        elif traffic_level == "Moderate":
            return {
                "transport_mode": "Direct Cab",
                "route_description": f"Cab: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_cab"
            }
        else:
            # Heavy traffic but no metro - BMTC is more reliable
            return {
                "transport_mode": "Direct BMTC",
                "route_description": f"BMTC Bus: {source} → {destination}",
                "nearest_metro_station": None,
                "route_type": "direct_bmtc"
            }


def _is_late_night(time: str) -> bool:
    """Check if the time is late night (after 10 PM or before 6 AM)."""
    time_lower = time.lower()
    if "pm" in time_lower:
        if "10:" in time_lower or "11:" in time_lower:
            return True
    elif "am" in time_lower:
        if any(h in time_lower for h in ["12:", "1:", "2:", "3:", "4:", "5:"]):
            return True
    return False


def _calculate_eta(
    source: str,
    destination: str,
    traffic_level: str,
    weather_condition: str,
    is_school_rush: bool,
    route_type: str,
    source_has_metro: bool,
    destination_has_metro: bool
) -> int:
    """
    Calculate estimated time of arrival based on multiple factors.
    
    Args:
        source: Starting location
        destination: Ending location
        traffic_level: Traffic congestion level
        weather_condition: Current weather
        is_school_rush: Whether it's school rush hour
        route_type: Type of route (direct_metro, bmtc_metro, cab_metro, direct_cab, direct_bmtc)
        source_has_metro: Whether source has metro
        destination_has_metro: Whether destination has metro
    
    Returns:
        ETA in minutes
    """
    # Determine base ETA based on route distance
    long_routes = [
        ("Yelahanka", "Electronic City"), ("Yelahanka", "Whitefield"),
        ("Electronic City", "Yelahanka"), ("Whitefield", "Yelahanka"),
        ("Hebbal", "Electronic City"), ("Hebbal", "Whitefield")
    ]
    
    if (source, destination) in long_routes:
        base_eta = BASE_ETA_LONG
    elif source == destination:
        base_eta = BASE_ETA_SHORT // 2
    else:
        base_eta = BASE_ETA_MEDIUM
    
    # Calculate ETA based on route type
    if route_type == "direct_metro":
        # Direct metro - fast and reliable
        eta = base_eta * 0.6
    elif route_type == "bmtc_metro":
        # BMTC to metro station + metro travel
        eta = BMTC_TO_METRO_TIME + METRO_TRAVEL_TIME
        # BMTC affected by traffic
        eta *= TRAFFIC_MULTIPLIERS.get(traffic_level, 1.0)
    elif route_type == "cab_metro":
        # Cab to metro station + metro travel
        eta = CAB_TO_METRO_TIME + METRO_TRAVEL_TIME
        # Cab affected by traffic
        eta *= TRAFFIC_MULTIPLIERS.get(traffic_level, 1.0)
    elif route_type == "metro_cab":
        # Metro + cab for last mile
        eta = METRO_TRAVEL_TIME + CAB_TO_METRO_TIME
        eta *= TRAFFIC_MULTIPLIERS.get(traffic_level, 1.0)
    elif route_type == "direct_bmtc":
        # Direct BMTC bus
        eta = base_eta * 1.3  # BMTC is slower than cab
        eta *= TRAFFIC_MULTIPLIERS.get(traffic_level, 1.0)
    else:  # direct_cab
        # Direct cab
        eta = base_eta
        eta *= TRAFFIC_MULTIPLIERS.get(traffic_level, 1.0)
    
    # Apply weather multiplier
    eta *= WEATHER_MULTIPLIERS.get(weather_condition, 1.0)
    
    # Apply school rush multiplier
    if is_school_rush:
        eta *= SCHOOL_RUSH_MULTIPLIER
    
    return int(max(eta, 10))  # Minimum 10 minutes


def _calculate_cost(route_type: str, source: str, destination: str) -> int:
    """
    Calculate estimated cost for the route.
    
    Args:
        route_type: Type of route
        source: Starting location
        destination: Ending location
        
    Returns:
        Estimated cost in INR
    """
    cost_range = COST_ESTIMATES.get(route_type, {"min": 100, "max": 300})
    
    # Long distance routes cost more
    long_routes = [
        ("Yelahanka", "Electronic City"), ("Yelahanka", "Whitefield"),
        ("Electronic City", "Yelahanka"), ("Whitefield", "Yelahanka"),
        ("Hebbal", "Electronic City"), ("Hebbal", "Whitefield")
    ]
    
    if (source, destination) in long_routes:
        # Add 30% for long routes
        base_cost = int((cost_range["min"] + cost_range["max"]) / 2 * 1.3)
    else:
        base_cost = int((cost_range["min"] + cost_range["max"]) / 2)
    
    # Add some randomness for realism
    variation = random.randint(-10, 10)
    return max(base_cost + variation, cost_range["min"])


def _calculate_wait_time(route_type: str, traffic_level: str) -> int:
    """
    Calculate estimated waiting time.
    
    Args:
        route_type: Type of route
        traffic_level: Current traffic level
        
    Returns:
        Estimated waiting time in minutes
    """
    if route_type == "direct_metro":
        wait_range = WAIT_TIME_ESTIMATES["metro"]
    elif route_type in ["bmtc_metro", "direct_bmtc"]:
        wait_range = WAIT_TIME_ESTIMATES["bmtc"]
        # Heavy traffic increases BMTC wait time
        if traffic_level == "Heavy":
            wait_range = {"min": wait_range["min"] + 3, "max": wait_range["max"] + 5}
    elif route_type in ["cab_metro", "metro_cab", "direct_cab"]:
        wait_range = WAIT_TIME_ESTIMATES["cab"]
        # Heavy traffic increases cab wait time slightly
        if traffic_level == "Heavy":
            wait_range = {"min": wait_range["min"] + 2, "max": wait_range["max"] + 3}
    else:
        wait_range = {"min": 5, "max": 10}
    
    return random.randint(wait_range["min"], wait_range["max"])


def _calculate_confidence_score(
    traffic_level: str,
    weather_condition: str,
    route_type: str,
    priority: str
) -> str:
    """
    Calculate confidence score for the recommendation.
    
    Args:
        traffic_level: Current traffic level
        weather_condition: Current weather
        route_type: Type of route recommended
        priority: User priority
        
    Returns:
        Confidence score as percentage string
    """
    base_confidence = 85
    
    # Metro routes are more predictable
    if "metro" in route_type:
        base_confidence += 5
    
    # Clear weather increases confidence
    if weather_condition == "Clear":
        base_confidence += 3
    elif weather_condition == "Rainy":
        base_confidence -= 5
    
    # Light traffic increases confidence
    if traffic_level == "Light":
        base_confidence += 4
    elif traffic_level == "Heavy":
        base_confidence -= 3
    
    # Budget priority with public transport is highly confident
    if priority == "budget" and route_type in ["direct_metro", "bmtc_metro", "direct_bmtc"]:
        base_confidence += 3
    
    # Time priority with direct cab in light traffic is confident
    if priority == "time" and route_type == "direct_cab" and traffic_level == "Light":
        base_confidence += 4
    
    # Cap between 70% and 98%
    confidence = max(70, min(98, base_confidence))
    
    return f"{confidence}%"


def _assign_risk_level(
    traffic_level: str,
    weather_condition: str,
    is_school_rush: bool
) -> str:
    """
    Assign risk level based on commute conditions.
    
    Args:
        traffic_level: Traffic congestion level
        weather_condition: Current weather
        is_school_rush: Whether it's school rush hour
    
    Returns:
        Risk level: "Low", "Medium", or "High"
    """
    risk_score = 0
    
    # Traffic contribution
    if traffic_level == "Heavy":
        risk_score += 2
    elif traffic_level == "Moderate":
        risk_score += 1
    
    # Weather contribution
    if weather_condition == "Rainy":
        risk_score += 2
    elif weather_condition == "Cloudy":
        risk_score += 1
    
    # School rush contribution
    if is_school_rush:
        risk_score += 1
    
    # Determine risk level
    if risk_score >= 4:
        return "High"
    elif risk_score >= 2:
        return "Medium"
    else:
        return "Low"


def _generate_reasoning(
    transport_mode: str,
    route_type: str,
    source: str,
    destination: str,
    traffic_level: str,
    weather_condition: str,
    congestion_areas: list,
    is_school_rush: bool,
    school_rush_areas: list,
    source_has_metro: bool,
    destination_has_metro: bool,
    nearest_metro_source: str,
    nearest_metro_destination: str,
    parking: Dict[str, Any],
    eta_minutes: int,
    time: str,
    priority: str,
    estimated_cost: int
) -> str:
    """
    Generate AI-powered explanation for the recommendation including priority considerations.
    
    Returns:
        Human-readable reasoning string
    """
    reasons = []
    
    # Traffic analysis
    if traffic_level == "Heavy":
        if congestion_areas:
            reasons.append(f"severe congestion detected near {congestion_areas[0]}")
        else:
            reasons.append("heavy traffic conditions across the route")
    elif traffic_level == "Moderate":
        reasons.append("moderate traffic flow")
    
    # Weather analysis
    if weather_condition == "Rainy":
        reasons.append("rainfall expected which may cause delays on surface roads")
    elif weather_condition == "Cloudy":
        reasons.append("cloudy conditions with possible rain")
    
    # School rush analysis
    if is_school_rush and school_rush_areas:
        reasons.append(f"school rush hour affecting {school_rush_areas[0]} area")
    
    # Build reasoning based on priority
    reasoning = f"AI analysis detected {', '.join(reasons) if reasons else 'favorable commute conditions'}. "
    
    # Priority-specific reasoning
    if priority == "time":
        reasoning += _get_time_priority_reasoning(
            route_type, transport_mode, source, destination,
            nearest_metro_source, eta_minutes, traffic_level
        )
    elif priority == "budget":
        reasoning += _get_budget_priority_reasoning(
            route_type, transport_mode, source, destination,
            nearest_metro_source, estimated_cost, eta_minutes
        )
    elif priority == "comfort":
        reasoning += _get_comfort_priority_reasoning(
            route_type, transport_mode, source, destination,
            nearest_metro_source, eta_minutes
        )
    elif priority == "safety":
        reasoning += _get_safety_priority_reasoning(
            route_type, transport_mode, source, destination,
            nearest_metro_source, time, weather_condition
        )
    else:
        # Default reasoning
        reasoning += f"Recommended route provides optimal balance with estimated journey time of {eta_minutes} minutes."
    
    # Parking consideration
    if parking["status"] == "Limited":
        reasoning += " Note: Limited parking at destination, consider nearby alternatives."
    elif parking["status"] == "Full":
        reasoning += " Note: Parking typically full at destination, plan accordingly."
    
    return reasoning.strip()


def _get_time_priority_reasoning(
    route_type: str, transport_mode: str, source: str, destination: str,
    nearest_metro_source: str, eta_minutes: int, traffic_level: str
) -> str:
    """Generate reasoning for TIME priority."""
    if route_type == "direct_cab":
        if traffic_level == "Light":
            return f"Since the user prioritized fastest travel time, direct cab is recommended with optimal road conditions providing {eta_minutes}-minute journey with minimal delays."
        else:
            return f"Direct cab selected for time optimization despite traffic conditions. Estimated journey time: {eta_minutes} minutes with traffic-aware routing."
    
    elif route_type == "direct_metro":
        return f"Direct metro connectivity provides the fastest route, avoiding surface traffic entirely. Metro delivers reliable {eta_minutes}-minute journey regardless of road congestion."
    
    elif route_type == "cab_metro":
        return f"Hybrid cab + metro route optimizes travel time by combining quick cab transit to {nearest_metro_source} with fast metro travel, minimizing overall journey time to {eta_minutes} minutes."
    
    else:
        return f"Recommended route balances speed and reliability with estimated {eta_minutes}-minute journey time."


def _get_budget_priority_reasoning(
    route_type: str, transport_mode: str, source: str, destination: str,
    nearest_metro_source: str, estimated_cost: int, eta_minutes: int
) -> str:
    """Generate reasoning for BUDGET priority."""
    if route_type in ["direct_metro", "bmtc_metro", "direct_bmtc"]:
        cab_cost_estimate = estimated_cost * 4  # Cab would cost ~4x more
        savings_percent = int(((cab_cost_estimate - estimated_cost) / cab_cost_estimate) * 100)
        
        if route_type == "bmtc_metro":
            return f"Since the user prioritized budget-friendly travel, the system selected a BMTC + Metro hybrid route. Although total travel time is moderately higher at {eta_minutes} minutes, the estimated commute cost of ₹{estimated_cost} is reduced by approximately {savings_percent}% compared to direct cab transport."
        elif route_type == "direct_metro":
            return f"Direct metro provides the most economical option at approximately ₹{estimated_cost}, reducing commute costs by {savings_percent}% compared to cab alternatives while maintaining {eta_minutes}-minute journey time."
        else:
            return f"Direct BMTC bus service offers the most budget-friendly option at approximately ₹{estimated_cost}, prioritizing affordability over speed with {eta_minutes}-minute journey time."
    else:
        return f"Recommended route balances cost efficiency with journey time. Estimated cost: ₹{estimated_cost} for {eta_minutes}-minute journey."


def _get_comfort_priority_reasoning(
    route_type: str, transport_mode: str, source: str, destination: str,
    nearest_metro_source: str, eta_minutes: int
) -> str:
    """Generate reasoning for COMFORT priority."""
    if route_type == "direct_cab":
        return f"Since the user prioritized comfort, direct AC cab service is recommended, providing door-to-door convenience with no transfers and comfortable seating throughout the {eta_minutes}-minute journey."
    
    elif route_type == "direct_metro":
        return f"Direct metro offers comfortable AC travel with no transfers, avoiding traffic stress and providing reliable {eta_minutes}-minute journey in modern metro coaches."
    
    elif route_type == "cab_metro":
        return f"Hybrid cab + metro route minimizes transfers while maintaining comfort through AC transport modes. Single transfer at {nearest_metro_source} provides optimal balance between comfort and efficiency for {eta_minutes}-minute journey."
    
    else:
        return f"Recommended route prioritizes passenger comfort with minimal transfers and reliable transport modes. Journey time: {eta_minutes} minutes."


def _get_safety_priority_reasoning(
    route_type: str, transport_mode: str, source: str, destination: str,
    nearest_metro_source: str, time: str, weather_condition: str
) -> str:
    """Generate reasoning for SAFETY priority."""
    is_late_night = _is_late_night(time)
    
    if is_late_night:
        return f"Since the user prioritized safety during late-night hours, direct cab service is recommended for secure door-to-door transport with real-time tracking and verified drivers."
    
    elif route_type == "direct_metro":
        return f"Metro provides the safest commute option with CCTV surveillance, security personnel, and well-lit stations. Reliable and secure transport avoiding surface road risks."
    
    elif weather_condition == "Rainy":
        if "metro" in route_type:
            return f"Given rainy conditions and safety priority, metro-based route is recommended to avoid weather-related road hazards while ensuring secure, covered transit."
        else:
            return f"Cab service prioritized for safety in rainy conditions, providing covered door-to-door transport and avoiding exposure to weather elements."
    
    else:
        return f"Recommended route prioritizes passenger safety through reliable transport modes and well-connected areas, ensuring secure commute experience."
