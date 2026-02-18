"""
Panchang API - FastAPI Backend
Wraps the Vedic Panchang Calculator for mobile app consumption
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import sys
import os

# Add parent directory to path to import panchang_calculator
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from panchang_calculator import get_panchang
from app.city_database import CITIES, search_cities, get_city_by_name

# Initialize FastAPI app
app = FastAPI(
    title="Panchang API",
    description="Vedic Panchang Calculator API for mobile applications",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for mobile app access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your app's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class PanchangRequest(BaseModel):
    """Request model for Panchang calculation"""
    date: str = Field(..., description="Date in DD/MM/YYYY format", example="15/02/2026")
    city: str = Field(..., description="City name", example="London")
    country: Optional[str] = Field(None, description="Country name (optional)", example="UK")

    class Config:
        schema_extra = {
            "example": {
                "date": "15/02/2026",
                "city": "London",
                "country": "UK"
            }
        }


class CityInfo(BaseModel):
    """City information model"""
    name: str
    country: str
    latitude: float
    longitude: float
    timezone: float
    timezone_name: str


class CitySearchResponse(BaseModel):
    """Response model for city search"""
    cities: List[CityInfo]
    count: int


class PanchangResponse(BaseModel):
    """Response model for Panchang data"""
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }


@app.post("/api/panchang", response_model=PanchangResponse)
async def calculate_panchang(request: PanchangRequest):
    """
    Calculate Panchang for a given date and city.
    
    - **date**: Date in DD/MM/YYYY format
    - **city**: City name (e.g., "London", "Mumbai", "New York")
    - **country**: Optional country name to disambiguate cities
    
    Returns complete Panchang data including:
    - Tithi, Nakshatra, Yoga, Karana
    - Sunrise, Sunset, Moonrise, Moonset
    - Auspicious and Inauspicious timings
    - Festivals and events
    """
    try:
        # Validate date format
        if not validate_date_format(request.date):
            raise HTTPException(
                status_code=400,
                detail="Invalid date format. Use DD/MM/YYYY"
            )
        
        # Find city
        city_data = get_city_by_name(request.city, request.country)
        if not city_data:
            raise HTTPException(
                status_code=404,
                detail=f"City '{request.city}' not found. Use /api/cities to search for available cities."
            )
        
        # Calculate Panchang
        panchang = get_panchang(
            request.date,
            city_data["name"],
            city_data["latitude"],
            city_data["longitude"],
            city_data["timezone"]
        )
        
        # Add city info to response
        panchang["city_info"] = {
            "name": city_data["name"],
            "country": city_data["country"],
            "latitude": city_data["latitude"],
            "longitude": city_data["longitude"],
            "timezone": city_data["timezone"],
            "timezone_name": city_data["timezone_name"]
        }
        
        return {
            "success": True,
            "data": panchang,
            "error": None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        return {
            "success": False,
            "data": None,
            "error": str(e)
        }


@app.get("/api/cities", response_model=CitySearchResponse)
async def search_cities_endpoint(
    q: str = Query(..., min_length=2, description="Search query (minimum 2 characters)"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results")
):
    """
    Search for cities by name.
    
    - **q**: Search query (minimum 2 characters)
    - **limit**: Maximum number of results (default: 10, max: 50)
    
    Returns list of matching cities with coordinates and timezone info.
    """
    results = search_cities(q, limit)
    
    return {
        "cities": results,
        "count": len(results)
    }


@app.get("/api/cities/all")
async def get_all_cities():
    """
    Get list of all available cities.
    
    Returns complete list of supported cities.
    """
    return {
        "cities": CITIES,
        "count": len(CITIES)
    }


@app.get("/api/cities/{city_name}", response_model=CityInfo)
async def get_city_info(
    city_name: str,
    country: Optional[str] = Query(None, description="Country name to disambiguate")
):
    """
    Get information for a specific city.
    
    - **city_name**: Name of the city
    - **country**: Optional country name
    """
    city_data = get_city_by_name(city_name, country)
    
    if not city_data:
        raise HTTPException(
            status_code=404,
            detail=f"City '{city_name}' not found"
        )
    
    return city_data


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def validate_date_format(date_str: str) -> bool:
    """Validate date format DD/MM/YYYY"""
    try:
        parts = date_str.split('/')
        if len(parts) != 3:
            return False
        
        day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
        
        if not (1 <= day <= 31):
            return False
        if not (1 <= month <= 12):
            return False
        if not (1900 <= year <= 2100):
            return False
        
        return True
    except:
        return False


# ============================================================================
# RUN SERVER
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
