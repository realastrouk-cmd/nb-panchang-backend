#!/usr/bin/env python3
"""
PANCHANG ELEMENTS REGISTRY
==========================
This file is the SINGLE SOURCE OF TRUTH for all Panchang elements.
Any element listed here MUST be calculated and displayed.
Any element NOT listed here should NOT be displayed.

To add a new element:
1. Add it to the appropriate category below
2. Update the panchang_calculator.py to calculate it
3. The display functions will automatically include it

To remove an element:
1. Remove or comment it out from this file
2. The display functions will automatically exclude it
"""

# ============================================================================
# ELEMENT CATEGORIES AND DEFINITIONS
# ============================================================================

PANCHANG_ELEMENTS = {
    
    # -------------------------------------------------------------------------
    # CATEGORY 1: BASIC INFORMATION
    # -------------------------------------------------------------------------
    "basic_info": {
        "category_name": "Basic Information",
        "category_icon": "📋",
        "elements": [
            {"key": "date", "name": "Date", "name_hindi": "दिनांक", "required": True},
            {"key": "city", "name": "City", "name_hindi": "शहर", "required": True},
            {"key": "latitude", "name": "Latitude", "name_hindi": "अक्षांश", "required": True},
            {"key": "longitude", "name": "Longitude", "name_hindi": "देशांतर", "required": True},
            {"key": "timezone", "name": "Timezone", "name_hindi": "समय क्षेत्र", "required": True},
            {"key": "hindu_date", "name": "Hindu Date", "name_hindi": "हिंदू तिथि", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 2: SAMVAT & CALENDAR
    # -------------------------------------------------------------------------
    "samvat_calendar": {
        "category_name": "Samvat & Calendar",
        "category_icon": "📆",
        "elements": [
            {"key": "vikram_samvat.year", "name": "Vikram Samvat Year", "name_hindi": "विक्रम संवत वर्ष", "required": True},
            {"key": "vikram_samvat.samvatsara", "name": "Vikram Samvatsara", "name_hindi": "विक्रम संवत्सर", "required": True},
            {"key": "vikram_samvat.month", "name": "Vikram Month (Amanta)", "name_hindi": "विक्रम मास (अमांत)", "required": True},
            {"key": "vikram_samvat.month_purnimant", "name": "Vikram Month (Purnimant)", "name_hindi": "विक्रम मास (पूर्णिमांत)", "required": True},
            {"key": "shaka_samvat.year", "name": "Shaka Samvat Year", "name_hindi": "शक संवत वर्ष", "required": True},
            {"key": "shaka_samvat.samvatsara", "name": "Shaka Samvatsara", "name_hindi": "शक संवत्सर", "required": True},
            {"key": "kaliyuga.year", "name": "Kaliyuga Year", "name_hindi": "कलियुग वर्ष", "required": True},
            {"key": "julian_date", "name": "Julian Date", "name_hindi": "जूलियन तिथि", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 3: WEEKDAY & PAKSHA
    # -------------------------------------------------------------------------
    "weekday_paksha": {
        "category_name": "Weekday & Paksha",
        "category_icon": "📅",
        "elements": [
            {"key": "weekday.english", "name": "Weekday (English)", "name_hindi": "वार (अंग्रेज़ी)", "required": True},
            {"key": "weekday.sanskrit", "name": "Weekday (Sanskrit)", "name_hindi": "वार (संस्कृत)", "required": True},
            {"key": "paksha", "name": "Paksha", "name_hindi": "पक्ष", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 4: SUN & MOON TIMINGS
    # -------------------------------------------------------------------------
    "sun_moon_timings": {
        "category_name": "Sun & Moon Timings",
        "category_icon": "🌅",
        "elements": [
            {"key": "sunrise", "name": "Sunrise", "name_hindi": "सूर्योदय", "required": True},
            {"key": "sunset", "name": "Sunset", "name_hindi": "सूर्यास्त", "required": True},
            {"key": "moonrise", "name": "Moonrise", "name_hindi": "चंद्रोदय", "required": True},
            {"key": "moonset", "name": "Moonset", "name_hindi": "चंद्रास्त", "required": True},
            {"key": "day_duration", "name": "Day Duration", "name_hindi": "दिन की अवधि", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 5: PANCHA ANGA (5 Core Elements)
    # -------------------------------------------------------------------------
    "pancha_anga": {
        "category_name": "Pancha Anga (5 Core Elements)",
        "category_icon": "🕉️",
        "elements": [
            {"key": "tithi.name", "name": "Tithi", "name_hindi": "तिथि", "required": True},
            {"key": "tithi.end_time", "name": "Tithi End Time", "name_hindi": "तिथि समाप्ति", "required": True},
            {"key": "tithi.next_tithi", "name": "Next Tithi", "name_hindi": "अगली तिथि", "required": True},
            {"key": "nakshatra.name", "name": "Nakshatra", "name_hindi": "नक्षत्र", "required": True},
            {"key": "nakshatra.end_time", "name": "Nakshatra End Time", "name_hindi": "नक्षत्र समाप्ति", "required": True},
            {"key": "nakshatra.next_nakshatra", "name": "Next Nakshatra", "name_hindi": "अगला नक्षत्र", "required": True},
            {"key": "yoga.name", "name": "Yoga", "name_hindi": "योग", "required": True},
            {"key": "yoga.end_time", "name": "Yoga End Time", "name_hindi": "योग समाप्ति", "required": True},
            {"key": "yoga.next_yoga", "name": "Next Yoga", "name_hindi": "अगला योग", "required": True},
            {"key": "karana.first", "name": "Karana (1st)", "name_hindi": "करण (प्रथम)", "required": True},
            {"key": "karana.first_end_time", "name": "Karana 1st End Time", "name_hindi": "करण प्रथम समाप्ति", "required": True},
            {"key": "karana.second", "name": "Karana (2nd)", "name_hindi": "करण (द्वितीय)", "required": True},
            {"key": "karana.second_end_time", "name": "Karana 2nd End Time", "name_hindi": "करण द्वितीय समाप्ति", "required": True},
            {"key": "karana.third", "name": "Karana (3rd)", "name_hindi": "करण (तृतीय)", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 6: RASHI & NAKSHATRA POSITIONS
    # -------------------------------------------------------------------------
    "rashi_positions": {
        "category_name": "Rashi & Nakshatra Positions",
        "category_icon": "♈",
        "elements": [
            {"key": "sun_sign", "name": "Sun Sign (Surya Rashi)", "name_hindi": "सूर्य राशि", "required": True},
            {"key": "moon_sign", "name": "Moon Sign (Chandra Rashi)", "name_hindi": "चंद्र राशि", "required": True},
            {"key": "surya_nakshatra", "name": "Sun Nakshatra (Surya Nakshatra)", "name_hindi": "सूर्य नक्षत्र", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 7: AUSPICIOUS TIMINGS (Shubh Muhurat)
    # -------------------------------------------------------------------------
    "auspicious_timings": {
        "category_name": "Auspicious Timings",
        "category_icon": "✨",
        "elements": [
            {"key": "auspicious_timings.abhijit_muhurta.start", "name": "Abhijit Muhurta Start", "name_hindi": "अभिजित मुहूर्त आरंभ", "required": True},
            {"key": "auspicious_timings.abhijit_muhurta.end", "name": "Abhijit Muhurta End", "name_hindi": "अभिजित मुहूर्त समाप्ति", "required": True},
            {"key": "auspicious_timings.vijaya_muhurta.start", "name": "Vijaya Muhurta Start", "name_hindi": "विजय मुहूर्त आरंभ", "required": True},
            {"key": "auspicious_timings.vijaya_muhurta.end", "name": "Vijaya Muhurta End", "name_hindi": "विजय मुहूर्त समाप्ति", "required": True},
            {"key": "auspicious_timings.godhuli_muhurta.start", "name": "Godhuli Muhurta Start", "name_hindi": "गोधूलि मुहूर्त आरंभ", "required": True},
            {"key": "auspicious_timings.godhuli_muhurta.end", "name": "Godhuli Muhurta End", "name_hindi": "गोधूलि मुहूर्त समाप्ति", "required": True},
            {"key": "auspicious_timings.amrit_kalam.start", "name": "Amrit Kalam Start", "name_hindi": "अमृत काल आरंभ", "required": True},
            {"key": "auspicious_timings.amrit_kalam.end", "name": "Amrit Kalam End", "name_hindi": "अमृत काल समाप्ति", "required": True},
            {"key": "auspicious_timings.brahma_muhurta.start", "name": "Brahma Muhurta Start", "name_hindi": "ब्रह्म मुहूर्त आरंभ", "required": True},
            {"key": "auspicious_timings.brahma_muhurta.end", "name": "Brahma Muhurta End", "name_hindi": "ब्रह्म मुहूर्त समाप्ति", "required": True},
            {"key": "auspicious_timings.nishita_muhurta.start", "name": "Nishita Muhurta Start", "name_hindi": "निशीथ मुहूर्त आरंभ", "required": True},
            {"key": "auspicious_timings.nishita_muhurta.end", "name": "Nishita Muhurta End", "name_hindi": "निशीथ मुहूर्त समाप्ति", "required": True},
            {"key": "auspicious_timings.sarvartha_siddhi_yoga.active", "name": "Sarvartha Siddhi Yoga Active", "name_hindi": "सर्वार्थ सिद्धि योग सक्रिय", "required": True},
            {"key": "auspicious_timings.sarvartha_siddhi_yoga.start", "name": "Sarvartha Siddhi Yoga Start", "name_hindi": "सर्वार्थ सिद्धि योग आरंभ", "required": False},
            {"key": "auspicious_timings.sarvartha_siddhi_yoga.end", "name": "Sarvartha Siddhi Yoga End", "name_hindi": "सर्वार्थ सिद्धि योग समाप्ति", "required": False},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 8: INAUSPICIOUS TIMINGS (Ashubh Kaal)
    # -------------------------------------------------------------------------
    "inauspicious_timings": {
        "category_name": "Inauspicious Timings",
        "category_icon": "⚠️",
        "elements": [
            {"key": "inauspicious_timings.rahu_kalam.start", "name": "Rahu Kalam Start", "name_hindi": "राहु काल आरंभ", "required": True},
            {"key": "inauspicious_timings.rahu_kalam.end", "name": "Rahu Kalam End", "name_hindi": "राहु काल समाप्ति", "required": True},
            {"key": "inauspicious_timings.yamaganda.start", "name": "Yamaganda Start", "name_hindi": "यमगंड आरंभ", "required": True},
            {"key": "inauspicious_timings.yamaganda.end", "name": "Yamaganda End", "name_hindi": "यमगंड समाप्ति", "required": True},
            {"key": "inauspicious_timings.gulika_kalam.start", "name": "Gulika Kalam Start", "name_hindi": "गुलिक काल आरंभ", "required": True},
            {"key": "inauspicious_timings.gulika_kalam.end", "name": "Gulika Kalam End", "name_hindi": "गुलिक काल समाप्ति", "required": True},
            {"key": "inauspicious_timings.bhadra.active", "name": "Bhadra (Vishti) Active", "name_hindi": "भद्रा (विष्टि) सक्रिय", "required": True},
            {"key": "inauspicious_timings.bhadra.start", "name": "Bhadra Start", "name_hindi": "भद्रा आरंभ", "required": False},
            {"key": "inauspicious_timings.bhadra.end", "name": "Bhadra End", "name_hindi": "भद्रा समाप्ति", "required": False},
            {"key": "inauspicious_timings.ganda_moola.active", "name": "Ganda Moola Active", "name_hindi": "गंड मूल सक्रिय", "required": True},
            {"key": "inauspicious_timings.ganda_moola.start", "name": "Ganda Moola Start", "name_hindi": "गंड मूल आरंभ", "required": False},
            {"key": "inauspicious_timings.ganda_moola.end", "name": "Ganda Moola End", "name_hindi": "गंड मूल समाप्ति", "required": False},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 9: DAY TIMINGS
    # -------------------------------------------------------------------------
    "day_timings": {
        "category_name": "Day Timings",
        "category_icon": "⏱️",
        "elements": [
            {"key": "day_timings.madhyahna", "name": "Madhyahna (Midday)", "name_hindi": "मध्याह्न", "required": True},
            {"key": "day_timings.dinamana", "name": "Dinamana (Day Duration)", "name_hindi": "दिनमान", "required": True},
            {"key": "day_timings.ratrimana", "name": "Ratrimana (Night Duration)", "name_hindi": "रात्रिमान", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 10: DIRECTIONS & POSITIONS
    # -------------------------------------------------------------------------
    "directions": {
        "category_name": "Directions & Positions",
        "category_icon": "🧭",
        "elements": [
            {"key": "disha_shool.direction", "name": "Disha Shool", "name_hindi": "दिशा शूल", "required": True},
            {"key": "disha_shool.sanskrit", "name": "Disha Shool (Sanskrit)", "name_hindi": "दिशा शूल (संस्कृत)", "required": True},
            {"key": "chandra_vasa.direction", "name": "Chandra Vasa", "name_hindi": "चंद्र वास", "required": True},
            {"key": "chandra_vasa.end_time", "name": "Chandra Vasa Change Time", "name_hindi": "चंद्र वास परिवर्तन समय", "required": False},
            {"key": "chandra_vasa.next_direction", "name": "Chandra Vasa Next Direction", "name_hindi": "चंद्र वास अगली दिशा", "required": False},
            {"key": "rahu_vasa.direction", "name": "Rahu Vasa", "name_hindi": "राहु वास", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 11: SEASON
    # -------------------------------------------------------------------------
    "season": {
        "category_name": "Season",
        "category_icon": "🌸",
        "elements": [
            {"key": "vedic_ritu.name", "name": "Vedic Ritu", "name_hindi": "वैदिक ऋतु", "required": True},
            {"key": "vedic_ritu.sanskrit", "name": "Vedic Ritu (Sanskrit)", "name_hindi": "वैदिक ऋतु (संस्कृत)", "required": True},
            {"key": "vedic_ritu.english", "name": "Vedic Ritu (English)", "name_hindi": "वैदिक ऋतु (अंग्रेज़ी)", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 12: ASTRONOMICAL DATA
    # -------------------------------------------------------------------------
    "astronomical": {
        "category_name": "Astronomical Data",
        "category_icon": "🔭",
        "elements": [
            {"key": "astronomical.sun_longitude", "name": "Sun Longitude (Sidereal)", "name_hindi": "सूर्य देशांतर (सायन)", "required": True},
            {"key": "astronomical.moon_longitude", "name": "Moon Longitude (Sidereal)", "name_hindi": "चंद्र देशांतर (सायन)", "required": True},
            {"key": "astronomical.lahiri_ayanamsha", "name": "Lahiri Ayanamsha", "name_hindi": "लाहिरी अयनांश", "required": True},
        ]
    },
    
    # -------------------------------------------------------------------------
    # CATEGORY 13: FESTIVALS & EVENTS
    # -------------------------------------------------------------------------
    "festivals": {
        "category_name": "Festivals & Events",
        "category_icon": "🎉",
        "elements": [
            {"key": "festivals", "name": "Festivals", "name_hindi": "त्योहार", "required": True},
        ]
    },
}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_all_elements():
    """Get a flat list of all elements"""
    all_elements = []
    for category_key, category in PANCHANG_ELEMENTS.items():
        for element in category["elements"]:
            element["category"] = category_key
            element["category_name"] = category["category_name"]
            element["category_icon"] = category["category_icon"]
            all_elements.append(element)
    return all_elements


def get_required_elements():
    """Get only required elements"""
    return [e for e in get_all_elements() if e.get("required", True)]


def get_element_count():
    """Get total count of elements"""
    return len(get_all_elements())


def get_category_count():
    """Get total count of categories"""
    return len(PANCHANG_ELEMENTS)


def get_element_by_key(key):
    """Get element definition by its key"""
    for element in get_all_elements():
        if element["key"] == key:
            return element
    return None


def validate_panchang_output(panchang_dict):
    """
    Validate that a panchang output dictionary contains all required elements.
    Returns a list of missing elements.
    """
    missing = []
    
    for element in get_required_elements():
        key = element["key"]
        
        # Handle nested keys like "tithi.name"
        keys = key.split(".")
        value = panchang_dict
        
        try:
            for k in keys:
                value = value[k]
            
            # Check if value is None or empty
            if value is None or value == "":
                missing.append(element)
        except (KeyError, TypeError):
            missing.append(element)
    
    return missing


def print_element_summary():
    """Print a summary of all elements"""
    print("=" * 70)
    print("PANCHANG ELEMENTS REGISTRY")
    print("=" * 70)
    
    total = 0
    for category_key, category in PANCHANG_ELEMENTS.items():
        count = len(category["elements"])
        total += count
        print(f"\n{category['category_icon']} {category['category_name']}: {count} elements")
        for element in category["elements"]:
            req = "✓" if element.get("required", True) else "○"
            print(f"   {req} {element['name']}")
    
    print(f"\n{'=' * 70}")
    print(f"TOTAL: {get_category_count()} categories, {total} elements")
    print("=" * 70)


# ============================================================================
# DISPLAY ORDER (for consistent output)
# ============================================================================

DISPLAY_ORDER = [
    "basic_info",
    "samvat_calendar", 
    "weekday_paksha",
    "sun_moon_timings",
    "pancha_anga",
    "rashi_positions",
    "auspicious_timings",
    "inauspicious_timings",
    "day_timings",
    "directions",
    "season",
    "astronomical",
    "festivals",
]


# ============================================================================
# MAIN (for testing)
# ============================================================================

if __name__ == "__main__":
    print_element_summary()
