"""
FastAPI Application for SecureCommute AI

REST API service providing intelligent commute recommendations for Bengaluru.
Includes health check endpoint and recommendation endpoint with security validation.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import logging

# Import our modules
from mock_data import (
    get_traffic_data,
    get_weather_data,
    get_school_rush_data,
    get_metro_available,
    get_parking_status,
    has_metro_access,
    get_nearest_metro_station
)
from recommender import generate_recommendation
from validator import validate_route
from elastic_logger import log_commute, get_elasticsearch_status


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Pydantic models
class CommuteRequest(BaseModel):
    """Request model for commute recommendation."""
    source: str = Field(..., min_length=1, description="Starting location")
    destination: str = Field(..., min_length=1, description="Destination location")
    time: str = Field(..., min_length=1, description="Departure time (e.g., '8:30 AM')")
    priority: Optional[str] = Field("time", description="User priority: time, budget, comfort, safety, or shortest_distance")
    
    class Config:
        json_schema_extra = {
            "example": {
                "source": "Yelahanka",
                "destination": "Indiranagar",
                "time": "8:30 AM",
                "priority": "budget"
            }
        }


class RecommendedRoute(BaseModel):
    """Primary recommended route details."""
    rank: int
    transport_mode: str
    route: str
    eta_minutes: int
    estimated_cost: int
    estimated_wait_time_minutes: int
    estimated_distance_km: int
    comfort_level: str
    transfers: int


class AlternativeRoute(BaseModel):
    """Alternative route option."""
    rank: int
    transport_mode: str
    route: str
    eta_minutes: int
    estimated_cost: int
    estimated_distance_km: int
    comfort_level: str
    transfers: int


class RouteComparison(BaseModel):
    """Route comparison details."""
    route_type: str
    eta_minutes: int
    estimated_cost: int
    comfort_level: str
    transfers: int
    safety_level: str


class CommuteResponse(BaseModel):
    """Response model for commute recommendation."""
    source: str
    destination: str
    priority: str
    recommended_route: RecommendedRoute
    alternative_routes: List[AlternativeRoute]
    route_comparison: List[RouteComparison]
    confidence_score: str
    reason: str
    traffic: str
    weather: str
    risk_level: str
    safety_status: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "source": "Yelahanka",
                "destination": "Indiranagar",
                "priority": "budget",
                "recommended_route": {
                    "rank": 1,
                    "transport_mode": "Hybrid BMTC + Metro",
                    "route": "BMTC Bus from Yelahanka to Majestic + Metro to Indiranagar",
                    "eta_minutes": 59,
                    "estimated_cost": 72,
                    "estimated_wait_time_minutes": 13,
                    "estimated_distance_km": 21,
                    "comfort_level": "Medium",
                    "transfers": 1
                },
                "alternative_routes": [
                    {
                        "rank": 2,
                        "transport_mode": "Hybrid Cab + Metro",
                        "route": "Cab to Majestic + Metro to Indiranagar",
                        "eta_minutes": 48,
                        "estimated_cost": 180,
                        "estimated_distance_km": 21,
                        "comfort_level": "High",
                        "transfers": 1
                    },
                    {
                        "rank": 3,
                        "transport_mode": "Direct Cab",
                        "route": "Cab: Yelahanka → Indiranagar",
                        "eta_minutes": 36,
                        "estimated_cost": 420,
                        "estimated_distance_km": 18,
                        "comfort_level": "High",
                        "transfers": 0
                    }
                ],
                "route_comparison": [
                    {
                        "route_type": "Direct Cab",
                        "eta_minutes": 36,
                        "estimated_cost": 420,
                        "comfort_level": "High",
                        "transfers": 0,
                        "safety_level": "High"
                    },
                    {
                        "route_type": "BMTC + Metro",
                        "eta_minutes": 59,
                        "estimated_cost": 72,
                        "comfort_level": "Medium",
                        "transfers": 1,
                        "safety_level": "High"
                    }
                ],
                "confidence_score": "92%",
                "reason": "AI analysis detected severe congestion near Hebbal during office rush hour. Since the user prioritized budget-friendly travel, the system selected a BMTC + Metro hybrid route as the primary recommendation. Although ETA is moderately higher, the route reduces travel cost by approximately 80% compared to direct cab transport.",
                "traffic": "Heavy",
                "weather": "Cloudy",
                "risk_level": "Medium",
                "safety_status": "Validated Safe Route"
            }
        }


# Create FastAPI app
app = FastAPI(
    title="SecureCommute AI",
    description="AI-powered smart commute intelligence system for Bengaluru",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def health_check():
    """
    Health check endpoint to verify API is running.
    
    Returns:
        JSON message confirming service is operational
    """
    return {"message": "SecureCommute AI Running"}


@app.get("/elasticsearch/status")
async def elasticsearch_status():
    """
    Check Elasticsearch connection status.
    
    Returns:
        JSON with Elasticsearch connection status and index info
    """
    status = get_elasticsearch_status()
    return status



@app.post("/recommend", response_model=CommuteResponse)
async def recommend_route(request: CommuteRequest):
    """
    Generate intelligent commute recommendation based on multiple factors.
    
    Analyzes traffic, weather, metro availability, school rush, and parking
    to provide the safest and fastest route recommendation.
    
    Args:
        request: CommuteRequest with source, destination, and time
        
    Returns:
        CommuteResponse with recommendation, ETA, reasoning, and safety status
        
    Raises:
        HTTPException: 400 for invalid input, 500 for internal errors
    """
    try:
        # Validate required fields are non-empty (Pydantic handles this, but double-check)
        if not request.source or not request.source.strip():
            raise HTTPException(status_code=400, detail="Field source cannot be empty")
        if not request.destination or not request.destination.strip():
            raise HTTPException(status_code=400, detail="Field destination cannot be empty")
        if not request.time or not request.time.strip():
            raise HTTPException(status_code=400, detail="Field time cannot be empty")
        
        # Validate priority field
        valid_priorities = ["time", "budget", "comfort", "safety", "shortest_distance"]
        priority = request.priority or "time"
        if priority not in valid_priorities:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid priority. Must be one of: {', '.join(valid_priorities)}"
            )
        
        logger.info(f"Processing recommendation request: {request.source} → {request.destination} at {request.time} (priority: {priority})")
        
        # Gather commute data from mock data provider
        traffic_data = get_traffic_data(request.source, request.destination)
        weather_data = get_weather_data()
        school_rush_data = get_school_rush_data(request.time)
        metro_available = get_metro_available(request.source, request.destination)
        parking_data = get_parking_status(request.destination)
        
        # Check metro access for source and destination
        source_has_metro = has_metro_access(request.source)
        destination_has_metro = has_metro_access(request.destination)
        nearest_metro_source = get_nearest_metro_station(request.source)
        nearest_metro_destination = get_nearest_metro_station(request.destination)
        
        # Combine all commute data
        commute_data = {
            "traffic": traffic_data,
            "weather": weather_data,
            "school_rush": school_rush_data,
            "metro_available": metro_available,
            "parking": parking_data,
            "source_has_metro": source_has_metro,
            "destination_has_metro": destination_has_metro,
            "nearest_metro_source": nearest_metro_source,
            "nearest_metro_destination": nearest_metro_destination,
            "priority": priority
        }
        
        # Generate AI-powered recommendation
        recommendation = generate_recommendation(
            request.source,
            request.destination,
            request.time,
            commute_data
        )
        
        # Add source and destination to recommendation for validation
        recommendation["source"] = request.source
        recommendation["destination"] = request.destination
        
        # Validate route safety (use primary route for validation)
        validation_data = {
            "recommended_route": recommendation["recommended_route"]["route"],
            "eta_minutes": recommendation["recommended_route"]["eta_minutes"],
            "reason": recommendation["reason"],
            "risk_level": recommendation["risk_level"],
            "source": request.source,
            "destination": request.destination
        }
        safety_status = validate_route(validation_data)
        
        # Build response
        response = CommuteResponse(
            source=request.source,
            destination=request.destination,
            priority=priority,
            recommended_route=RecommendedRoute(**recommendation["recommended_route"]),
            alternative_routes=[AlternativeRoute(**alt) for alt in recommendation["alternative_routes"]],
            route_comparison=[RouteComparison(**comp) for comp in recommendation["route_comparison"]],
            confidence_score=recommendation["confidence_score"],
            reason=recommendation["reason"],
            traffic=recommendation["traffic"],
            weather=recommendation["weather"],
            risk_level=recommendation["risk_level"],
            safety_status=safety_status
        )
        
        logger.info(f"Recommendation generated: {recommendation['recommended_route']['route']} (ETA: {recommendation['recommended_route']['eta_minutes']} min)")
        
        # Log analytics to Elasticsearch (non-blocking)
        try:
            log_commute(response.dict())
            logger.debug("Analytics logged to Elasticsearch")
        except Exception as e:
            logger.warning(f"Failed to log analytics to Elasticsearch: {str(e)}")
            # Continue without failing the API response
        
        return response
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        # Log and return internal server error
        logger.error(f"Internal error processing recommendation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error occurred")
