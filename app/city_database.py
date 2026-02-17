"""
City Database for Panchang API
Contains city coordinates and timezone information
"""

from typing import Optional, List, Dict

# ============================================================================
# CITY DATABASE
# ============================================================================

CITIES = [
    # INDIA - Major Cities
    {"name": "Mumbai", "country": "India", "latitude": 19.0760, "longitude": 72.8777, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Delhi", "country": "India", "latitude": 28.6139, "longitude": 77.2090, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Bangalore", "country": "India", "latitude": 12.9716, "longitude": 77.5946, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Chennai", "country": "India", "latitude": 13.0827, "longitude": 80.2707, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Kolkata", "country": "India", "latitude": 22.5726, "longitude": 88.3639, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Hyderabad", "country": "India", "latitude": 17.3850, "longitude": 78.4867, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Pune", "country": "India", "latitude": 18.5204, "longitude": 73.8567, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Ahmedabad", "country": "India", "latitude": 23.0225, "longitude": 72.5714, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Jaipur", "country": "India", "latitude": 26.9124, "longitude": 75.7873, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Lucknow", "country": "India", "latitude": 26.8467, "longitude": 80.9462, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Varanasi", "country": "India", "latitude": 25.3176, "longitude": 82.9739, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Ujjain", "country": "India", "latitude": 23.1765, "longitude": 75.7885, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Haridwar", "country": "India", "latitude": 29.9457, "longitude": 78.1642, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Rishikesh", "country": "India", "latitude": 30.0869, "longitude": 78.2676, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Amritsar", "country": "India", "latitude": 31.6340, "longitude": 74.8723, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Chandigarh", "country": "India", "latitude": 30.7333, "longitude": 76.7794, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Indore", "country": "India", "latitude": 22.7196, "longitude": 75.8577, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Bhopal", "country": "India", "latitude": 23.2599, "longitude": 77.4126, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Nagpur", "country": "India", "latitude": 21.1458, "longitude": 79.0882, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Surat", "country": "India", "latitude": 21.1702, "longitude": 72.8311, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Kochi", "country": "India", "latitude": 9.9312, "longitude": 76.2673, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Thiruvananthapuram", "country": "India", "latitude": 8.5241, "longitude": 76.9366, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Coimbatore", "country": "India", "latitude": 11.0168, "longitude": 76.9558, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Madurai", "country": "India", "latitude": 9.9252, "longitude": 78.1198, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Visakhapatnam", "country": "India", "latitude": 17.6868, "longitude": 83.2185, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Patna", "country": "India", "latitude": 25.5941, "longitude": 85.1376, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Guwahati", "country": "India", "latitude": 26.1445, "longitude": 91.7362, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Bhubaneswar", "country": "India", "latitude": 20.2961, "longitude": 85.8245, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Dehradun", "country": "India", "latitude": 30.3165, "longitude": 78.0322, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Shimla", "country": "India", "latitude": 31.1048, "longitude": 77.1734, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Srinagar", "country": "India", "latitude": 34.0837, "longitude": 74.7973, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Jammu", "country": "India", "latitude": 32.7266, "longitude": 74.8570, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Raipur", "country": "India", "latitude": 21.2514, "longitude": 81.6296, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Ranchi", "country": "India", "latitude": 23.3441, "longitude": 85.3096, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Goa", "country": "India", "latitude": 15.2993, "longitude": 74.1240, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Mysore", "country": "India", "latitude": 12.2958, "longitude": 76.6394, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Mangalore", "country": "India", "latitude": 12.9141, "longitude": 74.8560, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Tirupati", "country": "India", "latitude": 13.6288, "longitude": 79.4192, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Puri", "country": "India", "latitude": 19.8135, "longitude": 85.8312, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Agra", "country": "India", "latitude": 27.1767, "longitude": 78.0081, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Mathura", "country": "India", "latitude": 27.4924, "longitude": 77.6737, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Vrindavan", "country": "India", "latitude": 27.5530, "longitude": 77.6993, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Ayodhya", "country": "India", "latitude": 26.7922, "longitude": 82.1998, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Dwarka", "country": "India", "latitude": 22.2442, "longitude": 68.9685, "timezone": 5.5, "timezone_name": "IST"},
    
    # UK
    {"name": "London", "country": "UK", "latitude": 51.5074, "longitude": -0.1278, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Birmingham", "country": "UK", "latitude": 52.4862, "longitude": -1.8904, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Manchester", "country": "UK", "latitude": 53.4808, "longitude": -2.2426, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Glasgow", "country": "UK", "latitude": 55.8642, "longitude": -4.2518, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Liverpool", "country": "UK", "latitude": 53.4084, "longitude": -2.9916, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Edinburgh", "country": "UK", "latitude": 55.9533, "longitude": -3.1883, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Leeds", "country": "UK", "latitude": 53.8008, "longitude": -1.5491, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Leicester", "country": "UK", "latitude": 52.6369, "longitude": -1.1398, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Bristol", "country": "UK", "latitude": 51.4545, "longitude": -2.5879, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Cardiff", "country": "UK", "latitude": 51.4816, "longitude": -3.1791, "timezone": 0, "timezone_name": "GMT"},
    
    # USA
    {"name": "New York", "country": "USA", "latitude": 40.7128, "longitude": -74.0060, "timezone": -5, "timezone_name": "EST"},
    {"name": "Los Angeles", "country": "USA", "latitude": 34.0522, "longitude": -118.2437, "timezone": -8, "timezone_name": "PST"},
    {"name": "Chicago", "country": "USA", "latitude": 41.8781, "longitude": -87.6298, "timezone": -6, "timezone_name": "CST"},
    {"name": "Houston", "country": "USA", "latitude": 29.7604, "longitude": -95.3698, "timezone": -6, "timezone_name": "CST"},
    {"name": "San Francisco", "country": "USA", "latitude": 37.7749, "longitude": -122.4194, "timezone": -8, "timezone_name": "PST"},
    {"name": "Seattle", "country": "USA", "latitude": 47.6062, "longitude": -122.3321, "timezone": -8, "timezone_name": "PST"},
    {"name": "Boston", "country": "USA", "latitude": 42.3601, "longitude": -71.0589, "timezone": -5, "timezone_name": "EST"},
    {"name": "Dallas", "country": "USA", "latitude": 32.7767, "longitude": -96.7970, "timezone": -6, "timezone_name": "CST"},
    {"name": "Atlanta", "country": "USA", "latitude": 33.7490, "longitude": -84.3880, "timezone": -5, "timezone_name": "EST"},
    {"name": "Miami", "country": "USA", "latitude": 25.7617, "longitude": -80.1918, "timezone": -5, "timezone_name": "EST"},
    {"name": "Washington DC", "country": "USA", "latitude": 38.9072, "longitude": -77.0369, "timezone": -5, "timezone_name": "EST"},
    {"name": "Denver", "country": "USA", "latitude": 39.7392, "longitude": -104.9903, "timezone": -7, "timezone_name": "MST"},
    {"name": "Phoenix", "country": "USA", "latitude": 33.4484, "longitude": -112.0740, "timezone": -7, "timezone_name": "MST"},
    {"name": "San Diego", "country": "USA", "latitude": 32.7157, "longitude": -117.1611, "timezone": -8, "timezone_name": "PST"},
    {"name": "Austin", "country": "USA", "latitude": 30.2672, "longitude": -97.7431, "timezone": -6, "timezone_name": "CST"},
    
    # CANADA
    {"name": "Toronto", "country": "Canada", "latitude": 43.6532, "longitude": -79.3832, "timezone": -5, "timezone_name": "EST"},
    {"name": "Vancouver", "country": "Canada", "latitude": 49.2827, "longitude": -123.1207, "timezone": -8, "timezone_name": "PST"},
    {"name": "Montreal", "country": "Canada", "latitude": 45.5017, "longitude": -73.5673, "timezone": -5, "timezone_name": "EST"},
    {"name": "Calgary", "country": "Canada", "latitude": 51.0447, "longitude": -114.0719, "timezone": -7, "timezone_name": "MST"},
    {"name": "Ottawa", "country": "Canada", "latitude": 45.4215, "longitude": -75.6972, "timezone": -5, "timezone_name": "EST"},
    
    # AUSTRALIA
    {"name": "Sydney", "country": "Australia", "latitude": -33.8688, "longitude": 151.2093, "timezone": 10, "timezone_name": "AEST"},
    {"name": "Melbourne", "country": "Australia", "latitude": -37.8136, "longitude": 144.9631, "timezone": 10, "timezone_name": "AEST"},
    {"name": "Brisbane", "country": "Australia", "latitude": -27.4698, "longitude": 153.0251, "timezone": 10, "timezone_name": "AEST"},
    {"name": "Perth", "country": "Australia", "latitude": -31.9505, "longitude": 115.8605, "timezone": 8, "timezone_name": "AWST"},
    {"name": "Adelaide", "country": "Australia", "latitude": -34.9285, "longitude": 138.6007, "timezone": 9.5, "timezone_name": "ACST"},
    
    # MIDDLE EAST
    {"name": "Dubai", "country": "UAE", "latitude": 25.2048, "longitude": 55.2708, "timezone": 4, "timezone_name": "GST"},
    {"name": "Abu Dhabi", "country": "UAE", "latitude": 24.4539, "longitude": 54.3773, "timezone": 4, "timezone_name": "GST"},
    {"name": "Doha", "country": "Qatar", "latitude": 25.2854, "longitude": 51.5310, "timezone": 3, "timezone_name": "AST"},
    {"name": "Riyadh", "country": "Saudi Arabia", "latitude": 24.7136, "longitude": 46.6753, "timezone": 3, "timezone_name": "AST"},
    {"name": "Muscat", "country": "Oman", "latitude": 23.5880, "longitude": 58.3829, "timezone": 4, "timezone_name": "GST"},
    {"name": "Kuwait City", "country": "Kuwait", "latitude": 29.3759, "longitude": 47.9774, "timezone": 3, "timezone_name": "AST"},
    {"name": "Bahrain", "country": "Bahrain", "latitude": 26.0667, "longitude": 50.5577, "timezone": 3, "timezone_name": "AST"},
    
    # SOUTHEAST ASIA
    {"name": "Singapore", "country": "Singapore", "latitude": 1.3521, "longitude": 103.8198, "timezone": 8, "timezone_name": "SGT"},
    {"name": "Kuala Lumpur", "country": "Malaysia", "latitude": 3.1390, "longitude": 101.6869, "timezone": 8, "timezone_name": "MYT"},
    {"name": "Bangkok", "country": "Thailand", "latitude": 13.7563, "longitude": 100.5018, "timezone": 7, "timezone_name": "ICT"},
    {"name": "Jakarta", "country": "Indonesia", "latitude": -6.2088, "longitude": 106.8456, "timezone": 7, "timezone_name": "WIB"},
    {"name": "Manila", "country": "Philippines", "latitude": 14.5995, "longitude": 120.9842, "timezone": 8, "timezone_name": "PHT"},
    {"name": "Hong Kong", "country": "Hong Kong", "latitude": 22.3193, "longitude": 114.1694, "timezone": 8, "timezone_name": "HKT"},
    
    # EAST ASIA
    {"name": "Tokyo", "country": "Japan", "latitude": 35.6762, "longitude": 139.6503, "timezone": 9, "timezone_name": "JST"},
    {"name": "Seoul", "country": "South Korea", "latitude": 37.5665, "longitude": 126.9780, "timezone": 9, "timezone_name": "KST"},
    {"name": "Beijing", "country": "China", "latitude": 39.9042, "longitude": 116.4074, "timezone": 8, "timezone_name": "CST"},
    {"name": "Shanghai", "country": "China", "latitude": 31.2304, "longitude": 121.4737, "timezone": 8, "timezone_name": "CST"},
    
    # EUROPE
    {"name": "Paris", "country": "France", "latitude": 48.8566, "longitude": 2.3522, "timezone": 1, "timezone_name": "CET"},
    {"name": "Berlin", "country": "Germany", "latitude": 52.5200, "longitude": 13.4050, "timezone": 1, "timezone_name": "CET"},
    {"name": "Amsterdam", "country": "Netherlands", "latitude": 52.3676, "longitude": 4.9041, "timezone": 1, "timezone_name": "CET"},
    {"name": "Rome", "country": "Italy", "latitude": 41.9028, "longitude": 12.4964, "timezone": 1, "timezone_name": "CET"},
    {"name": "Madrid", "country": "Spain", "latitude": 40.4168, "longitude": -3.7038, "timezone": 1, "timezone_name": "CET"},
    {"name": "Vienna", "country": "Austria", "latitude": 48.2082, "longitude": 16.3738, "timezone": 1, "timezone_name": "CET"},
    {"name": "Zurich", "country": "Switzerland", "latitude": 47.3769, "longitude": 8.5417, "timezone": 1, "timezone_name": "CET"},
    {"name": "Brussels", "country": "Belgium", "latitude": 50.8503, "longitude": 4.3517, "timezone": 1, "timezone_name": "CET"},
    {"name": "Stockholm", "country": "Sweden", "latitude": 59.3293, "longitude": 18.0686, "timezone": 1, "timezone_name": "CET"},
    {"name": "Oslo", "country": "Norway", "latitude": 59.9139, "longitude": 10.7522, "timezone": 1, "timezone_name": "CET"},
    {"name": "Copenhagen", "country": "Denmark", "latitude": 55.6761, "longitude": 12.5683, "timezone": 1, "timezone_name": "CET"},
    {"name": "Dublin", "country": "Ireland", "latitude": 53.3498, "longitude": -6.2603, "timezone": 0, "timezone_name": "GMT"},
    {"name": "Lisbon", "country": "Portugal", "latitude": 38.7223, "longitude": -9.1393, "timezone": 0, "timezone_name": "WET"},
    {"name": "Athens", "country": "Greece", "latitude": 37.9838, "longitude": 23.7275, "timezone": 2, "timezone_name": "EET"},
    {"name": "Prague", "country": "Czech Republic", "latitude": 50.0755, "longitude": 14.4378, "timezone": 1, "timezone_name": "CET"},
    {"name": "Warsaw", "country": "Poland", "latitude": 52.2297, "longitude": 21.0122, "timezone": 1, "timezone_name": "CET"},
    {"name": "Budapest", "country": "Hungary", "latitude": 47.4979, "longitude": 19.0402, "timezone": 1, "timezone_name": "CET"},
    
    # SOUTH ASIA (Other than India)
    {"name": "Kathmandu", "country": "Nepal", "latitude": 27.7172, "longitude": 85.3240, "timezone": 5.75, "timezone_name": "NPT"},
    {"name": "Colombo", "country": "Sri Lanka", "latitude": 6.9271, "longitude": 79.8612, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Dhaka", "country": "Bangladesh", "latitude": 23.8103, "longitude": 90.4125, "timezone": 6, "timezone_name": "BST"},
    {"name": "Karachi", "country": "Pakistan", "latitude": 24.8607, "longitude": 67.0011, "timezone": 5, "timezone_name": "PKT"},
    {"name": "Lahore", "country": "Pakistan", "latitude": 31.5204, "longitude": 74.3587, "timezone": 5, "timezone_name": "PKT"},
    {"name": "Islamabad", "country": "Pakistan", "latitude": 33.6844, "longitude": 73.0479, "timezone": 5, "timezone_name": "PKT"},
    
    # AFRICA
    {"name": "Johannesburg", "country": "South Africa", "latitude": -26.2041, "longitude": 28.0473, "timezone": 2, "timezone_name": "SAST"},
    {"name": "Cape Town", "country": "South Africa", "latitude": -33.9249, "longitude": 18.4241, "timezone": 2, "timezone_name": "SAST"},
    {"name": "Nairobi", "country": "Kenya", "latitude": -1.2921, "longitude": 36.8219, "timezone": 3, "timezone_name": "EAT"},
    {"name": "Lagos", "country": "Nigeria", "latitude": 6.5244, "longitude": 3.3792, "timezone": 1, "timezone_name": "WAT"},
    {"name": "Cairo", "country": "Egypt", "latitude": 30.0444, "longitude": 31.2357, "timezone": 2, "timezone_name": "EET"},
    
    # NEW ZEALAND
    {"name": "Auckland", "country": "New Zealand", "latitude": -36.8509, "longitude": 174.7645, "timezone": 12, "timezone_name": "NZST"},
    {"name": "Wellington", "country": "New Zealand", "latitude": -41.2865, "longitude": 174.7762, "timezone": 12, "timezone_name": "NZST"},
    
    # SOUTH AMERICA
    {"name": "Sao Paulo", "country": "Brazil", "latitude": -23.5505, "longitude": -46.6333, "timezone": -3, "timezone_name": "BRT"},
    {"name": "Buenos Aires", "country": "Argentina", "latitude": -34.6037, "longitude": -58.3816, "timezone": -3, "timezone_name": "ART"},
    {"name": "Lima", "country": "Peru", "latitude": -12.0464, "longitude": -77.0428, "timezone": -5, "timezone_name": "PET"},
    {"name": "Bogota", "country": "Colombia", "latitude": 4.7110, "longitude": -74.0721, "timezone": -5, "timezone_name": "COT"},
    {"name": "Santiago", "country": "Chile", "latitude": -33.4489, "longitude": -70.6693, "timezone": -4, "timezone_name": "CLT"},
    
    # MAURITIUS & ISLANDS
    {"name": "Port Louis", "country": "Mauritius", "latitude": -20.1609, "longitude": 57.5012, "timezone": 4, "timezone_name": "MUT"},
    {"name": "Fiji", "country": "Fiji", "latitude": -18.1416, "longitude": 178.4419, "timezone": 12, "timezone_name": "FJT"},
]


# ============================================================================
# SEARCH FUNCTIONS
# ============================================================================

def search_cities(query: str, limit: int = 10) -> List[Dict]:
    """
    Search cities by name (case-insensitive partial match).
    
    Args:
        query: Search string
        limit: Maximum number of results
        
    Returns:
        List of matching city dictionaries
    """
    query_lower = query.lower()
    
    results = []
    for city in CITIES:
        if query_lower in city["name"].lower() or query_lower in city["country"].lower():
            results.append(city)
            if len(results) >= limit:
                break
    
    return results


def get_city_by_name(city_name: str, country: Optional[str] = None) -> Optional[Dict]:
    """
    Get city by exact name match (case-insensitive).
    
    Args:
        city_name: City name to find
        country: Optional country to disambiguate
        
    Returns:
        City dictionary or None if not found
    """
    city_lower = city_name.lower()
    country_lower = country.lower() if country else None
    
    # First, try exact match
    for city in CITIES:
        if city["name"].lower() == city_lower:
            if country_lower is None or country_lower in city["country"].lower():
                return city
    
    # Then, try partial match
    for city in CITIES:
        if city_lower in city["name"].lower():
            if country_lower is None or country_lower in city["country"].lower():
                return city
    
    return None


def get_cities_by_country(country: str) -> List[Dict]:
    """
    Get all cities in a country.
    
    Args:
        country: Country name
        
    Returns:
        List of cities in that country
    """
    country_lower = country.lower()
    return [city for city in CITIES if country_lower in city["country"].lower()]

    # Additional Indian Cities (added by user request)
    {"name": "Sagar", "country": "India", "latitude": 23.8388, "longitude": 78.7378, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Jhansi", "country": "India", "latitude": 25.4484, "longitude": 78.5685, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Moth", "country": "India", "latitude": 25.6167, "longitude": 78.8167, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Noida", "country": "India", "latitude": 28.5355, "longitude": 77.3910, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Rai Bareli", "country": "India", "latitude": 26.2345, "longitude": 81.2409, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Raebareli", "country": "India", "latitude": 26.2345, "longitude": 81.2409, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Banda", "country": "India", "latitude": 25.4756, "longitude": 80.3355, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Morena", "country": "India", "latitude": 26.4991, "longitude": 78.0029, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Guna", "country": "India", "latitude": 24.6477, "longitude": 77.3120, "timezone": 5.5, "timezone_name": "IST"},
    {"name": "Jabalpur", "country": "India", "latitude": 23.1815, "longitude": 79.9864, "timezone": 5.5, "timezone_name": "IST"},
