"""
Security Validation Layer for SecureCommute AI

Validates AI-generated recommendations to prevent unsafe or unrealistic suggestions.
Checks for unrealistic ETAs, unsafe route keywords, and suspicious patterns.
"""

from typing import Dict, Any


# Unsafe keywords that should trigger rejection (when describing the route itself as unsafe)
UNSAFE_KEYWORDS = ["isolated", "dark road", "unsafe", "dangerous"]

# Distance thresholds for ETA validation (in minutes)
MIN_ETA_LONG_ROUTE = 5  # Minimum realistic ETA for long-distance routes
MAX_ETA = 180  # Maximum reasonable ETA (3 hours)

# Long-distance route pairs (source, destination)
LONG_DISTANCE_ROUTES = [
    ("Yelahanka", "Electronic City"),
    ("Yelahanka", "Whitefield"),
    ("Electronic City", "Yelahanka"),
    ("Electronic City", "Hebbal"),
    ("Whitefield", "Yelahanka"),
    ("Whitefield", "Electronic City"),
]


def validate_route(recommendation: Dict[str, Any]) -> str:
    """
    Validate a route recommendation for safety and realism.
    
    Performs the following checks:
    1. Unrealistic ETA values (too low or too high)
    2. Unsafe route keywords in recommendation text
    3. Suspicious patterns (high risk without explanation)
    
    Args:
        recommendation: Dictionary containing route recommendation with fields:
            - recommended_route: str
            - eta_minutes: int
            - reason: str
            - risk_level: str
            - source: str (optional)
            - destination: str (optional)
    
    Returns:
        String indicating validation result:
        - "Validated Safe Route" if all checks pass
        - "Rejected: {reason}" if any check fails
    """
    eta = recommendation.get("eta_minutes", 0)
    route_text = recommendation.get("recommended_route", "").lower()
    reason_text = recommendation.get("reason", "").lower()
    risk_level = recommendation.get("risk_level", "")
    source = recommendation.get("source", "")
    destination = recommendation.get("destination", "")
    
    # Combine all text fields for keyword checking
    full_text = f"{route_text} {reason_text}".lower()
    
    # Check 1: Unrealistic ETA - too low for long routes
    if _is_long_distance_route(source, destination):
        if eta < MIN_ETA_LONG_ROUTE:
            return "Rejected: Unrealistic ETA"
    
    # Check 2: Unrealistic ETA - too high
    if eta > MAX_ETA:
        return "Rejected: Unrealistic ETA"
    
    # Check 3: Unsafe route keywords
    for keyword in UNSAFE_KEYWORDS:
        if keyword in full_text:
            return "Rejected: Unsafe Route"
    
    # Check 4: Suspicious patterns - high risk without explanation
    if risk_level == "High" and len(reason_text) < 20:
        return "Rejected: High risk route without adequate explanation"
    
    # Check 5: Invalid ETA (zero or negative)
    if eta <= 0:
        return "Rejected: Invalid ETA value"
    
    # All checks passed
    return "Validated Safe Route"


def _is_long_distance_route(source: str, destination: str) -> bool:
    """
    Check if a route is considered long-distance.
    
    Args:
        source: Starting location
        destination: Ending location
        
    Returns:
        Boolean indicating if route is long-distance
    """
    route_pair = (source, destination)
    return route_pair in LONG_DISTANCE_ROUTES
