#!/usr/bin/env python3
"""
Panchang Calculator - Pure Python Implementation
Uses astronomical algorithms to calculate Hindu Panchang elements
Similar to Drik Panchang calculations

Author: Shivam
Date: January 2026
"""

import math
from datetime import datetime, timedelta, date
from typing import Tuple, Dict, Optional
import json

# Import the elements registry for validation
try:
    from panchang_elements import (
        PANCHANG_ELEMENTS, 
        validate_panchang_output, 
        get_element_count,
        print_element_summary,
        DISPLAY_ORDER
    )
    ELEMENTS_REGISTRY_AVAILABLE = True
except ImportError:
    ELEMENTS_REGISTRY_AVAILABLE = False

# ============================================================================
# DAYLIGHT SAVING TIME DETECTION
# ============================================================================

def get_dst_offset(year: int, month: int, day: int, timezone_region: str = "europe") -> float:
    """
    Calculate if Daylight Saving Time is in effect for a given date.
    Returns the DST offset to add to standard time (0 or 1 hour).

    UK/Europe: Last Sunday in March to last Sunday in October
    India: No DST (always 0)
    USA: 2nd Sunday in March to 1st Sunday in November

    Args:
        year: Year
        month: Month (1-12)
        day: Day
        timezone_region: "europe", "usa", or "india"

    Returns:
        DST offset in hours (0 or 1)
    """
    if timezone_region == "india":
        return 0  # India does not observe DST

    if timezone_region == "europe":
        # UK/Europe: Last Sunday in March (1:00 UTC) to last Sunday in October (1:00 UTC)
        # Find last Sunday in March
        march_last = date(year, 3, 31)
        march_last_sunday = march_last.day - march_last.weekday() - 1
        if march_last_sunday < 25:
            march_last_sunday += 7
        dst_start = date(year, 3, march_last_sunday)

        # Find last Sunday in October
        october_last = date(year, 10, 31)
        october_last_sunday = october_last.day - october_last.weekday() - 1
        if october_last_sunday < 25:
            october_last_sunday += 7
        dst_end = date(year, 10, october_last_sunday)

        current_date = date(year, month, day)

        if dst_start <= current_date < dst_end:
            return 1  # BST = UTC+1
        else:
            return 0  # GMT = UTC+0

    if timezone_region == "usa":
        # USA: 2nd Sunday in March to 1st Sunday in November
        # Find 2nd Sunday in March
        march_1 = date(year, 3, 1)
        days_until_sunday = (6 - march_1.weekday()) % 7
        first_sunday_march = 1 + days_until_sunday
        second_sunday_march = first_sunday_march + 7
        dst_start = date(year, 3, second_sunday_march)

        # Find 1st Sunday in November
        november_1 = date(year, 11, 1)
        days_until_sunday = (6 - november_1.weekday()) % 7
        first_sunday_november = 1 + days_until_sunday
        dst_end = date(year, 11, first_sunday_november)

        current_date = date(year, month, day)

        if dst_start <= current_date < dst_end:
            return 1  # DST active
        else:
            return 0  # Standard time

    return 0  # Default: no DST


# ============================================================================
# CONSTANTS
# ============================================================================

# Tithi names (30 tithis in a lunar month)
TITHI_NAMES = [
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Purnima",
    "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
    "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
    "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi", "Amavasya"
]

# Nakshatra names (27 nakshatras)
NAKSHATRA_NAMES = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira",
    "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
    "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati",
    "Vishakha", "Anuradha", "Jyeshtha", "Moola", "Purva Ashadha",
    "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

# Yoga names (27 yogas)
YOGA_NAMES = [
    "Vishkumbha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
    "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda",
    "Vriddhi", "Dhruva", "Vyaghata", "Harshana", "Vajra",
    "Siddhi", "Vyatipata", "Variyan", "Parigha", "Shiva",
    "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma",
    "Indra", "Vaidhriti"
]

# Karana names (11 karanas, some repeat)
KARANA_NAMES = [
    "Bava", "Balava", "Kaulava", "Taitila", "Garaja",
    "Vanija", "Vishti", "Shakuni", "Chatushpada", "Nagava", "Kimstughna"
]

# Paksha names
PAKSHA_NAMES = ["Shukla Paksha", "Krishna Paksha"]

# Weekday names
WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEEKDAY_NAMES_SANSKRIT = ["Ravivara", "Somavara", "Mangalavara", "Budhavara", "Guruvara", "Shukravara", "Shanivara"]

# Rashi (Zodiac) names
RASHI_NAMES = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena"
]

# Hindu months
HINDU_MONTHS = [
    "Chaitra", "Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada",
    "Ashwin", "Kartik", "Margashirsha", "Pausha", "Magha", "Phalguna"
]

# Samvatsara names (60-year cycle of Jupiter)
SAMVATSARA_NAMES = [
    "Prabhava", "Vibhava", "Shukla", "Pramodoota", "Prajothpatti",
    "Angirasa", "Srimukha", "Bhava", "Yuva", "Dhata",
    "Ishvara", "Bahudhanya", "Pramathi", "Vikrama", "Vrisha",
    "Chitrabhanu", "Svabhanu", "Tarana", "Parthiva", "Vyaya",
    "Sarvajith", "Sarvadhari", "Virodhi", "Vikrita", "Khara",
    "Nandana", "Vijaya", "Jaya", "Manmatha", "Durmukhi",
    "Hevilambi", "Vilambi", "Vikari", "Sharvari", "Plava",
    "Shubhakrita", "Shobhakrita", "Krodhi", "Vishvavasu", "Parabhava",
    "Plavanga", "Kilaka", "Saumya", "Sadharana", "Virodhikrita",
    "Paridhavi", "Pramadeecha", "Ananda", "Rakshasa", "Nala",
    "Pingala", "Kalayukta", "Siddharthi", "Raudra", "Durmathi",
    "Dundubhi", "Rudhirodgari", "Raktakshi", "Krodhana", "Akshaya"
]

# Ayanamsa - Lahiri (Chitrapaksha) - most commonly used
# Calibrated to match Drik Panchang values
AYANAMSA_LAHIRI_2000 = 23.864  # degrees at J2000.0 (calibrated)
AYANAMSA_YEARLY_RATE = 50.27 / 3600  # degrees per year (precession rate)

# Vikram Samvat offset from Gregorian year
# Vikram Samvat year = Gregorian year + 57 (approximately, varies by month)
VIKRAM_SAMVAT_OFFSET = 57

# Shaka Samvat offset (Gregorian year - 78)
SHAKA_SAMVAT_OFFSET = 78

# Ganda Moola Nakshatras (inauspicious for birth)
# These are junction nakshatras at the end of water signs and fire signs
GANDA_MOOLA_NAKSHATRAS = [
    0,   # Ashwini (start of Mesha/Aries - fire)
    8,   # Ashlesha (end of Karka/Cancer - water)
    9,   # Magha (start of Simha/Leo - fire)
    17,  # Jyeshtha (end of Vrishchika/Scorpio - water)
    18,  # Moola (start of Dhanu/Sagittarius - fire)
    26   # Revati (end of Meena/Pisces - water)
]

# ============================================================================
# ALGORITHMIC FESTIVAL CALCULATION SYSTEM
# ============================================================================
# Festivals are calculated based on:
# 1. Tithi (lunar day) - e.g., Ekadashi, Purnima, Amavasya
# 2. Nakshatra - e.g., Rohini Vrat, Buddha Purnima (Vaishakha Purnima + Vishakha)
# 3. Lunar Month + Tithi combination - e.g., Diwali (Kartik Amavasya)
# 4. Solar events - Sankranti (Sun entering new rashi)
# 5. Weekday + Tithi - e.g., Pradosh Vrat (Trayodashi)
# 6. Special combinations - e.g., Akshaya Tritiya (Vaishakha Shukla Tritiya)

# Lunar month names (Amanta system - month ends with Amavasya)
LUNAR_MONTHS = [
    "Chaitra", "Vaishakha", "Jyeshtha", "Ashadha",
    "Shravana", "Bhadrapada", "Ashwin", "Kartik",
    "Margashirsha", "Pausha", "Magha", "Phalguna"
]

# Sankranti names when Sun enters each Rashi
SANKRANTI_NAMES = {
    0: "Mesha Sankranti",      # Aries - also Tamil/Malayalam New Year
    1: "Vrishabha Sankranti",  # Taurus
    2: "Mithuna Sankranti",    # Gemini
    3: "Karka Sankranti",      # Cancer - Dakshinayana begins
    4: "Simha Sankranti",      # Leo
    5: "Kanya Sankranti",      # Virgo
    6: "Tula Sankranti",       # Libra
    7: "Vrishchika Sankranti", # Scorpio
    8: "Dhanu Sankranti",      # Sagittarius
    9: "Makara Sankranti",     # Capricorn - Uttarayana begins
    10: "Kumbha Sankranti",    # Aquarius
    11: "Meena Sankranti",     # Pisces
}

# Ekadashi names based on lunar month and paksha
# Format: (month_index, paksha): "Ekadashi Name"
# paksha: 0 = Shukla (bright), 1 = Krishna (dark)
EKADASHI_NAMES = {
    # Chaitra (0)
    (0, 0): "Kamada Ekadashi",
    (0, 1): "Varuthini Ekadashi",
    # Vaishakha (1)
    (1, 0): "Mohini Ekadashi",
    (1, 1): "Apara Ekadashi",
    # Jyeshtha (2)
    (2, 0): "Nirjala Ekadashi",
    (2, 1): "Yogini Ekadashi",
    # Ashadha (3)
    (3, 0): "Devshayani Ekadashi",
    (3, 1): "Kamika Ekadashi",
    # Shravana (4)
    (4, 0): "Putrada Ekadashi",
    (4, 1): "Aja Ekadashi",
    # Bhadrapada (5)
    (5, 0): "Parsva Ekadashi",
    (5, 1): "Indira Ekadashi",
    # Ashwin (6)
    (6, 0): "Papankusha Ekadashi",
    (6, 1): "Rama Ekadashi",
    # Kartik (7)
    (7, 0): "Devutthana Ekadashi",
    (7, 1): "Utpanna Ekadashi",
    # Margashirsha (8)
    (8, 0): "Mokshada Ekadashi",
    (8, 1): "Saphala Ekadashi",
    # Pausha (9)
    (9, 0): "Putrada Ekadashi",
    (9, 1): "Shattila Ekadashi",
    # Magha (10)
    (10, 0): "Jaya Ekadashi",
    (10, 1): "Vijaya Ekadashi",
    # Phalguna (11)
    (11, 0): "Amalaki Ekadashi",
    (11, 1): "Papmochani Ekadashi",
}

# Planet names for Kundali
PLANET_NAMES = {
    "sun": "Surya",
    "moon": "Chandra",
    "mars": "Mangal",
    "mercury": "Budha",
    "jupiter": "Guru",
    "venus": "Shukra",
    "saturn": "Shani",
    "rahu": "Rahu",
    "ketu": "Ketu"
}

# Planet abbreviations for chart display
PLANET_ABBREV = {
    "sun": "Su",
    "moon": "Mo",
    "mars": "Ma",
    "mercury": "Me",
    "jupiter": "Ju",
    "venus": "Ve",
    "saturn": "Sa",
    "rahu": "Ra",
    "ketu": "Ke"
}

# ============================================================================
# ASTRONOMICAL CALCULATIONS
# ============================================================================

def julian_day(year: int, month: int, day: float) -> float:
    """
    Calculate Julian Day Number for a given date.
    Day can include fractional part for time of day.
    """
    if month <= 2:
        year -= 1
        month += 12

    A = int(year / 100)
    B = 2 - A + int(A / 4)

    jd = int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + B - 1524.5
    return jd


def julian_centuries(jd: float) -> float:
    """Calculate Julian centuries from J2000.0"""
    return (jd - 2451545.0) / 36525.0


def normalize_degrees(deg: float) -> float:
    """Normalize angle to 0-360 degrees"""
    deg = deg % 360
    if deg < 0:
        deg += 360
    return deg


def deg_to_rad(deg: float) -> float:
    """Convert degrees to radians"""
    return deg * math.pi / 180


def rad_to_deg(rad: float) -> float:
    """Convert radians to degrees"""
    return rad * 180 / math.pi


def sun_longitude(jd: float) -> float:
    """
    Calculate Sun's tropical longitude using VSOP87 simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of the Sun
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T

    # Mean anomaly of the Sun
    M = 357.52911 + 35999.05029 * T - 0.0001537 * T * T
    M_rad = deg_to_rad(M)

    # Equation of center
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M_rad)
    C += (0.019993 - 0.000101 * T) * math.sin(2 * M_rad)
    C += 0.000289 * math.sin(3 * M_rad)

    # Sun's true longitude
    sun_long = L0 + C

    # Apparent longitude (corrected for nutation and aberration)
    omega = 125.04 - 1934.136 * T
    sun_long = sun_long - 0.00569 - 0.00478 * math.sin(deg_to_rad(omega))

    return normalize_degrees(sun_long)


def moon_longitude(jd: float) -> float:
    """
    Calculate Moon's tropical longitude using ELP2000 simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Moon's mean longitude
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T * T
    Lp += T * T * T / 538841 - T * T * T * T / 65194000

    # Moon's mean elongation
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T * T
    D += T * T * T / 545868 - T * T * T * T / 113065000

    # Sun's mean anomaly
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T * T
    M += T * T * T / 24490000

    # Moon's mean anomaly
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T * T
    Mp += T * T * T / 69699 - T * T * T * T / 14712000

    # Moon's argument of latitude
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T * T
    F -= T * T * T / 3526000 + T * T * T * T / 863310000

    # Convert to radians
    D_rad = deg_to_rad(D)
    M_rad = deg_to_rad(M)
    Mp_rad = deg_to_rad(Mp)
    F_rad = deg_to_rad(F)

    # Correction terms (simplified from ELP2000)
    # Longitude corrections
    dL = 6288774 * math.sin(Mp_rad)
    dL += 1274027 * math.sin(2 * D_rad - Mp_rad)
    dL += 658314 * math.sin(2 * D_rad)
    dL += 213618 * math.sin(2 * Mp_rad)
    dL -= 185116 * math.sin(M_rad)
    dL -= 114332 * math.sin(2 * F_rad)
    dL += 58793 * math.sin(2 * D_rad - 2 * Mp_rad)
    dL += 57066 * math.sin(2 * D_rad - M_rad - Mp_rad)
    dL += 53322 * math.sin(2 * D_rad + Mp_rad)
    dL += 45758 * math.sin(2 * D_rad - M_rad)
    dL -= 40923 * math.sin(M_rad - Mp_rad)
    dL -= 34720 * math.sin(D_rad)
    dL -= 30383 * math.sin(M_rad + Mp_rad)
    dL += 15327 * math.sin(2 * D_rad - 2 * F_rad)
    dL -= 12528 * math.sin(Mp_rad + 2 * F_rad)
    dL += 10980 * math.sin(Mp_rad - 2 * F_rad)

    # Moon's longitude
    moon_long = Lp + dL / 1000000

    return normalize_degrees(moon_long)


def get_ayanamsa(jd: float) -> float:
    """
    Calculate Lahiri Ayanamsa for given Julian Day.
    Ayanamsa is the difference between tropical and sidereal zodiac.
    """
    # Reference: Lahiri Ayanamsa on Jan 1, 2000 = 23.856 degrees
    # Precession rate: ~50.27 arcseconds per year

    jd_2000 = 2451545.0  # J2000.0
    years_from_2000 = (jd - jd_2000) / 365.25

    ayanamsa = AYANAMSA_LAHIRI_2000 + (AYANAMSA_YEARLY_RATE * years_from_2000)

    return ayanamsa


def tropical_to_sidereal(tropical_long: float, jd: float) -> float:
    """Convert tropical longitude to sidereal (Vedic) longitude"""
    ayanamsa = get_ayanamsa(jd)
    sidereal = tropical_long - ayanamsa
    return normalize_degrees(sidereal)


def get_sun_sidereal(jd: float) -> float:
    """Get Sun's sidereal longitude"""
    tropical = sun_longitude(jd)
    return tropical_to_sidereal(tropical, jd)


def get_moon_sidereal(jd: float) -> float:
    """Get Moon's sidereal longitude"""
    tropical = moon_longitude(jd)
    return tropical_to_sidereal(tropical, jd)


# ============================================================================
# PLANETARY CALCULATIONS FOR KUNDALI
# ============================================================================

def mars_longitude(jd: float) -> float:
    """
    Calculate Mars's tropical longitude using simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Mars
    L = 355.433275 + 19140.2993313 * T + 0.00000261 * T * T

    # Mean anomaly of Mars
    M = 19.373730 + 19139.8585346 * T - 0.00000012 * T * T
    M_rad = deg_to_rad(M)

    # Equation of center for Mars
    C = (10.691000 - 0.0032 * T) * math.sin(M_rad)
    C += 0.623 * math.sin(2 * M_rad)
    C += 0.050 * math.sin(3 * M_rad)

    # True longitude
    mars_long = L + C

    return normalize_degrees(mars_long)


def mercury_longitude(jd: float) -> float:
    """
    Calculate Mercury's tropical longitude using simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Mercury
    L = 252.250906 + 149472.6746358 * T - 0.00000535 * T * T

    # Mean anomaly of Mercury
    M = 174.795500 + 149472.5153500 * T + 0.00000560 * T * T
    M_rad = deg_to_rad(M)

    # Sun's mean anomaly
    M_sun = 357.52911 + 35999.05029 * T
    M_sun_rad = deg_to_rad(M_sun)

    # Equation of center
    C = (23.4400 - 0.0017 * T) * math.sin(M_rad)
    C += 2.9818 * math.sin(2 * M_rad)
    C += 0.5255 * math.sin(3 * M_rad)

    # Mercury's heliocentric longitude
    mercury_long = L + C

    # Simplified geocentric correction (approximation)
    # Mercury's elongation from Sun
    sun_long = sun_longitude(jd)
    diff = normalize_degrees(mercury_long - sun_long)

    # Mercury orbits closer to Sun, apply correction
    if diff > 180:
        diff -= 360

    mercury_long = sun_long + diff * 0.38  # Simplified correction

    return normalize_degrees(mercury_long)


def jupiter_longitude(jd: float) -> float:
    """
    Calculate Jupiter's tropical longitude using simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Jupiter
    L = 34.351519 + 3034.9056606 * T - 0.00000085 * T * T

    # Mean anomaly of Jupiter
    M = 20.020564 + 3034.6955150 * T - 0.00000035 * T * T
    M_rad = deg_to_rad(M)

    # Equation of center
    C = (5.5549 - 0.00029 * T) * math.sin(M_rad)
    C += 0.1683 * math.sin(2 * M_rad)

    # True longitude
    jupiter_long = L + C

    return normalize_degrees(jupiter_long)


def venus_longitude(jd: float) -> float:
    """
    Calculate Venus's tropical longitude using simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Venus
    L = 181.979801 + 58517.8156760 * T + 0.00000165 * T * T

    # Mean anomaly of Venus
    M = 50.416500 + 58517.8039000 * T + 0.00000045 * T * T
    M_rad = deg_to_rad(M)

    # Equation of center
    C = (0.7758 - 0.00014 * T) * math.sin(M_rad)
    C += 0.0033 * math.sin(2 * M_rad)

    # True longitude
    venus_long = L + C

    # Simplified geocentric correction
    sun_long = sun_longitude(jd)
    diff = normalize_degrees(venus_long - sun_long)
    if diff > 180:
        diff -= 360

    venus_long = sun_long + diff * 0.72  # Simplified correction

    return normalize_degrees(venus_long)


def saturn_longitude(jd: float) -> float:
    """
    Calculate Saturn's tropical longitude using simplified algorithm.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Saturn
    L = 50.077444 + 1222.1138488 * T + 0.00021004 * T * T

    # Mean anomaly of Saturn
    M = 317.020670 + 1222.1138488 * T - 0.00000452 * T * T
    M_rad = deg_to_rad(M)

    # Equation of center
    C = (6.4062 - 0.00013 * T) * math.sin(M_rad)
    C += 0.2621 * math.sin(2 * M_rad)
    C += 0.0145 * math.sin(3 * M_rad)

    # True longitude
    saturn_long = L + C

    return normalize_degrees(saturn_long)


def rahu_longitude(jd: float) -> float:
    """
    Calculate Rahu's (Mean North Lunar Node) longitude.
    Rahu moves retrograde at about 19.3° per year.
    Returns longitude in degrees (0-360).
    """
    T = julian_centuries(jd)

    # Mean longitude of Rahu (North Node)
    # Rahu moves retrograde, hence the negative coefficient
    rahu = 125.0446 - 1934.1362 * T + 0.0020708 * T * T

    return normalize_degrees(rahu)


def ketu_longitude(jd: float) -> float:
    """
    Calculate Ketu's (Mean South Lunar Node) longitude.
    Ketu is always exactly opposite to Rahu.
    """
    rahu = rahu_longitude(jd)
    ketu = rahu + 180
    return normalize_degrees(ketu)


def get_all_planet_longitudes(jd: float) -> Dict:
    """
    Get sidereal longitudes of all 9 Vedic planets (Navagraha).

    Returns:
        Dictionary with planet names and their sidereal longitudes
    """
    ayanamsa = get_ayanamsa(jd)

    planets = {
        "sun": normalize_degrees(sun_longitude(jd) - ayanamsa),
        "moon": normalize_degrees(moon_longitude(jd) - ayanamsa),
        "mars": normalize_degrees(mars_longitude(jd) - ayanamsa),
        "mercury": normalize_degrees(mercury_longitude(jd) - ayanamsa),
        "jupiter": normalize_degrees(jupiter_longitude(jd) - ayanamsa),
        "venus": normalize_degrees(venus_longitude(jd) - ayanamsa),
        "saturn": normalize_degrees(saturn_longitude(jd) - ayanamsa),
        "rahu": normalize_degrees(rahu_longitude(jd) - ayanamsa),
        "ketu": normalize_degrees(ketu_longitude(jd) - ayanamsa)
    }

    return planets


def is_planet_retrograde(planet: str, jd: float) -> bool:
    """
    Check if a planet is retrograde (Vakri) at the given time.
    Compares position 12 hours before and after.

    Sun and Moon are never retrograde.
    Rahu and Ketu are always retrograde (mean nodes).
    """
    if planet in ["sun", "moon"]:
        return False
    if planet in ["rahu", "ketu"]:
        return True  # Always retrograde (traditionally)

    # Get position 12 hours before and after
    jd_before = jd - 0.5
    jd_after = jd + 0.5

    planet_funcs = {
        "mars": mars_longitude,
        "mercury": mercury_longitude,
        "jupiter": jupiter_longitude,
        "venus": venus_longitude,
        "saturn": saturn_longitude
    }

    if planet not in planet_funcs:
        return False

    long_before = planet_funcs[planet](jd_before)
    long_after = planet_funcs[planet](jd_after)

    # Handle wraparound at 360°
    diff = long_after - long_before
    if diff > 180:
        diff -= 360
    if diff < -180:
        diff += 360

    # Retrograde if moving backwards (diff < 0)
    return diff < 0


def is_planet_combust(planet: str, sun_long: float, planet_long: float) -> bool:
    """
    Check if a planet is combust (Asta) - too close to the Sun.

    Combustion degrees (approximate):
    - Moon: 12°
    - Mars: 17°
    - Mercury: 14° (12° when retrograde)
    - Jupiter: 11°
    - Venus: 10° (8° when retrograde)
    - Saturn: 15°
    """
    if planet in ["sun", "rahu", "ketu"]:
        return False  # Sun can't be combust, nodes are shadow planets

    combust_degrees = {
        "moon": 12,
        "mars": 17,
        "mercury": 14,
        "jupiter": 11,
        "venus": 10,
        "saturn": 15
    }

    if planet not in combust_degrees:
        return False

    # Calculate angular distance from Sun
    diff = abs(planet_long - sun_long)
    if diff > 180:
        diff = 360 - diff

    return diff <= combust_degrees[planet]


# ============================================================================
# LAGNA (ASCENDANT) CALCULATION
# ============================================================================

def calculate_lagna(jd: float, lat: float, lon: float) -> float:
    """
    Calculate the Lagna (Ascendant) - the rising sign at the given time and location.

    The Lagna is the zodiac sign rising on the eastern horizon at a specific time
    and place. It's the starting point (1st house cusp) of the Kundali.

    Args:
        jd: Julian Day
        lat: Latitude in degrees
        lon: Longitude in degrees

    Returns:
        Sidereal longitude of the Ascendant in degrees (0-360)
    """
    T = julian_centuries(jd)

    # Calculate Local Sidereal Time (LST)
    # Greenwich Mean Sidereal Time at 0h UT
    gmst_0h = 280.46061837 + 360.98564736629 * (jd - 2451545.0)
    gmst_0h += 0.000387933 * T * T - T * T * T / 38710000

    # Convert to hours and add longitude correction
    gmst = normalize_degrees(gmst_0h)
    lst = normalize_degrees(gmst + lon)  # Local Sidereal Time in degrees

    # Convert LST to radians
    lst_rad = deg_to_rad(lst)
    lat_rad = deg_to_rad(lat)

    # Obliquity of the ecliptic
    epsilon = 23.4392911 - 0.0130042 * T - 0.00000164 * T * T
    epsilon_rad = deg_to_rad(epsilon)

    # Calculate the Ascendant using the formula:
    # tan(Asc) = cos(LST) / (-sin(LST) * cos(ε) - tan(φ) * sin(ε))
    # where ε = obliquity, φ = latitude, LST = local sidereal time

    sin_lst = math.sin(lst_rad)
    cos_lst = math.cos(lst_rad)
    sin_eps = math.sin(epsilon_rad)
    cos_eps = math.cos(epsilon_rad)
    tan_lat = math.tan(lat_rad)

    # Numerator and denominator
    y = cos_lst
    x = -sin_lst * cos_eps - tan_lat * sin_eps

    # Calculate Ascendant (tropical)
    asc_tropical = rad_to_deg(math.atan2(y, x))

    # Adjust quadrant
    if asc_tropical < 0:
        asc_tropical += 360

    # Convert to sidereal
    ayanamsa = get_ayanamsa(jd)
    asc_sidereal = normalize_degrees(asc_tropical - ayanamsa)

    return asc_sidereal


def get_house_from_longitude(longitude: float, lagna: float) -> int:
    """
    Determine which house a planet occupies based on its longitude and Lagna.

    In Vedic astrology (equal house system):
    - House 1 starts at Lagna
    - Each house spans 30 degrees

    Args:
        longitude: Planet's sidereal longitude (0-360)
        lagna: Lagna (Ascendant) sidereal longitude (0-360)

    Returns:
        House number (1-12)
    """
    # Calculate the difference from Lagna
    diff = longitude - lagna
    if diff < 0:
        diff += 360

    # Each house is 30 degrees
    house = int(diff / 30) + 1

    if house > 12:
        house -= 12

    return house


def get_rashi_from_longitude(longitude: float) -> Tuple[int, str]:
    """
    Get the Rashi (zodiac sign) from longitude.

    Args:
        longitude: Sidereal longitude (0-360)

    Returns:
        Tuple of (rashi_index 0-11, rashi_name)
    """
    rashi_idx = int(longitude / 30)
    return rashi_idx, RASHI_NAMES[rashi_idx]


def calculate_lagna_kundali(jd: float, lat: float, lon: float) -> Dict:
    """
    Calculate the complete Lagna Kundali (birth chart) data.

    Args:
        jd: Julian Day for the chart
        lat: Latitude
        lon: Longitude

    Returns:
        Dictionary containing Lagna, planets, houses, and chart data
    """
    # Get Lagna (Ascendant)
    lagna = calculate_lagna(jd, lat, lon)
    lagna_rashi_idx, lagna_rashi = get_rashi_from_longitude(lagna)

    # Get all planetary positions
    planets = get_all_planet_longitudes(jd)

    # Sun longitude for combust calculation
    sun_long = planets["sun"]

    # Calculate house placements and planet details
    planet_details = {}
    houses = {i: [] for i in range(1, 13)}  # Initialize empty houses

    for planet, longitude in planets.items():
        # Get house placement
        house = get_house_from_longitude(longitude, lagna)

        # Get rashi
        rashi_idx, rashi = get_rashi_from_longitude(longitude)

        # Check retrograde status
        is_retro = is_planet_retrograde(planet, jd)

        # Check combust status
        is_comb = is_planet_combust(planet, sun_long, longitude)

        planet_details[planet] = {
            "longitude": longitude,
            "rashi": rashi,
            "rashi_index": rashi_idx,
            "house": house,
            "retrograde": is_retro,
            "combust": is_comb,
            "status": "Vakri" if is_retro else "Margi",
            "visibility": "Asta" if is_comb else "Udita"
        }

        # Add to house
        houses[house].append(planet)

    return {
        "lagna": {
            "longitude": lagna,
            "rashi": lagna_rashi,
            "rashi_index": lagna_rashi_idx
        },
        "planets": planet_details,
        "houses": houses
    }


def draw_north_indian_chart(kundali: Dict) -> str:
    """
    Draw a North Indian style Kundali chart in ASCII format.

    North Indian chart layout:
    - Diamond shape with 12 houses
    - House 1 (Lagna) is always at the top center
    - Houses are numbered counter-clockwise
    - Fixed house positions, signs rotate based on Lagna

    Layout (house numbers):
              _______________
             |\\  12  /\\  1  /|
             | \\    /  \\    / |
             |  \\  /    \\  /  |
             |11 \\/  As  \\/ 2 |
             |   /\\      /\\   |
             |  /  \\    /  \\  |
             | /    \\  /    \\ |
             |/ 10   \\/   3  \\|
             |\\      /\\      /|
             | \\    /  \\    / |
             |  \\  /    \\  /  |
             | 9 \\/  4   \\/ 4 |
             |   /\\      /\\   |
             |  /  \\    /  \\  |
             | /    \\  /    \\ |
             |/  8   \\/   5  \\|
             |___7___||___6___|

    Returns:
        Multi-line string representation of the chart
    """
    houses = kundali["houses"]
    lagna_rashi = kundali["lagna"]["rashi"]

    # Get planet abbreviations for each house
    def get_house_planets(house_num: int) -> str:
        planets_in_house = houses.get(house_num, [])
        if not planets_in_house:
            return ""
        abbrevs = [PLANET_ABBREV.get(p, p[:2].title()) for p in planets_in_house]
        return " ".join(abbrevs)

    # Build chart strings for each house
    h = {}
    for i in range(1, 13):
        h[i] = get_house_planets(i)

    # Pad house contents for alignment (max 8 chars per house cell)
    for i in range(1, 13):
        if len(h[i]) > 8:
            h[i] = h[i][:8]
        h[i] = h[i].center(8)

    # Create the North Indian chart ASCII art
    # Using a simplified rectangular representation with diagonal lines
    chart = f"""
┌─────────────────────────────────────────────────────┐
│           ╲    12    ╱           ╲     1    ╱       │
│            ╲ {h[12]} ╱             ╲{h[1]} ╱        │
│             ╲       ╱               ╲      ╱         │
│    11        ╲     ╱                 ╲    ╱    2     │
│  {h[11]}   ╲   ╱       As        ╲  ╱  {h[2]}   │
│               ╲ ╱     ({lagna_rashi[:4]})    ╱ ╲               │
│                ╳                     ╳                │
│               ╱ ╲                   ╱ ╲               │
│   10        ╱   ╲                 ╱   ╲       3      │
│  {h[10]}  ╱     ╲               ╱     ╲ {h[3]}   │
│            ╱       ╲           ╱       ╲             │
│           ╱    9    ╲         ╱    4    ╲            │
│          ╱ {h[9]}  ╲       ╱ {h[4]}  ╲           │
│          ╲          ╱         ╲          ╱           │
│           ╲   8    ╱           ╲    5   ╱            │
│            ╲{h[8]} ╱             ╲{h[5]} ╱             │
│             ╲     ╱               ╲    ╱              │
│              ╲   ╱        7        ╲  ╱               │
│               ╲ ╱     {h[7]}    ╱ ╲               │
│                ╳         6         ╳                 │
│               ╱ ╲    {h[6]}   ╱ ╲               │
└─────────────────────────────────────────────────────┘
    Lagna: {kundali['lagna']['rashi']} ({kundali['lagna']['longitude']:.2f}°)
"""

    return chart


def draw_north_indian_chart_simple(kundali: Dict) -> str:
    """
    Draw a simplified North Indian style Kundali chart.

    This is a cleaner ASCII representation that's easier to read.
    """
    houses = kundali["houses"]
    lagna_rashi = kundali["lagna"]["rashi"]
    lagna_idx = kundali["lagna"]["rashi_index"]

    # Get planet abbreviations for each house
    def get_house_planets(house_num: int) -> str:
        planets_in_house = houses.get(house_num, [])
        if not planets_in_house:
            return ""
        abbrevs = [PLANET_ABBREV.get(p, p[:2].title()) for p in planets_in_house]
        return ",".join(abbrevs)

    # Get rashi name for each house
    def get_house_rashi(house_num: int) -> str:
        rashi_idx = (lagna_idx + house_num - 1) % 12
        return RASHI_NAMES[rashi_idx][:3]

    # Build content for each house
    h = {}
    r = {}  # Rashi abbreviations
    for i in range(1, 13):
        h[i] = get_house_planets(i) if get_house_planets(i) else "---"
        r[i] = get_house_rashi(i)

    # Create a clean tabular representation
    chart = f"""
    ╔════════════════════════════════════════════════════════════════╗
    ║                     LAGNA KUNDALI                              ║
    ║                  (North Indian Style)                          ║
    ╠════════════════════════════════════════════════════════════════╣
    ║                                                                ║
    ║         ┌────────────┬────────────┬────────────┐               ║
    ║         │    12      │     1      │     2      │               ║
    ║         │   {r[12]:^3}     │    {r[1]:^3}    │    {r[2]:^3}     │               ║
    ║         │  {h[12]:^8}  │  {h[1]:^8}  │  {h[2]:^8}  │               ║
    ║         ├────────────┼────────────┼────────────┤               ║
    ║         │    11      │   LAGNA    │     3      │               ║
    ║         │   {r[11]:^3}     │  {lagna_rashi[:5]:^5}   │    {r[3]:^3}     │               ║
    ║         │  {h[11]:^8}  │  ({lagna_idx+1:2})     │  {h[3]:^8}  │               ║
    ║         ├────────────┼────────────┼────────────┤               ║
    ║         │    10      │     9      │     4      │               ║
    ║         │   {r[10]:^3}     │    {r[9]:^3}    │    {r[4]:^3}     │               ║
    ║         │  {h[10]:^8}  │  {h[9]:^8}  │  {h[4]:^8}  │               ║
    ║         ├────────────┼────────────┼────────────┤               ║
    ║         │     9      │     8      │     5      │               ║
    ║         │   {r[9]:^3}     │    {r[8]:^3}    │    {r[5]:^3}     │               ║
    ║         │  {h[9]:^8}  │  {h[8]:^8}  │  {h[5]:^8}  │               ║
    ║         ├────────────┼────────────┼────────────┤               ║
    ║         │     8      │     7      │     6      │               ║
    ║         │   {r[8]:^3}     │    {r[7]:^3}    │    {r[6]:^3}     │               ║
    ║         │  {h[8]:^8}  │  {h[7]:^8}  │  {h[6]:^8}  │               ║
    ║         └────────────┴────────────┴────────────┘               ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
"""

    return chart


def draw_north_indian_diamond(kundali: Dict) -> str:
    """
    Draw a North Indian style Kundali chart with diamond pattern.

    This matches the traditional North Indian Kundali appearance
    with the characteristic diamond-shaped houses.
    """
    houses = kundali["houses"]
    lagna_rashi = kundali["lagna"]["rashi"]
    lagna_idx = kundali["lagna"]["rashi_index"]

    # Get planet abbreviations for each house
    def get_house_planets(house_num: int) -> str:
        planets_in_house = houses.get(house_num, [])
        if not planets_in_house:
            return ""
        abbrevs = [PLANET_ABBREV.get(p, p[:2].title()) for p in planets_in_house]
        return " ".join(abbrevs)

    # Build house contents
    h = {}
    for i in range(1, 13):
        content = get_house_planets(i)
        h[i] = content if content else ""

    # Pad or truncate to fit cell
    for i in range(1, 13):
        h[i] = h[i][:6].center(6)

    chart = f"""
    ┌───────────────────────────────────────────┐
    │              ╱╲          ╱╲              │
    │    12       ╱  ╲   1    ╱  ╲      2      │
    │  {h[12]}  ╱    ╲{h[1]} ╱    ╲  {h[2]}   │
    │          ╱      ╲      ╱      ╲          │
    │         ╱        ╲    ╱        ╲         │
    │        ╱          ╲  ╱          ╲        │
    │ 11    ╱            ╲╱            ╲    3  │
    │{h[11]}╱      As       ╲{h[3]}│
    │      ╲    ({lagna_rashi[:4]})    ╱             │
    │       ╲              ╱              ╲     │
    │  10    ╲            ╱╲            ╱  4   │
    │ {h[10]} ╲          ╱  ╲          ╱{h[4]} │
    │          ╲        ╱    ╲        ╱        │
    │           ╲      ╱  9   ╲      ╱         │
    │    9       ╲    ╱{h[9]} ╲    ╱    5      │
    │  {h[9]}   ╲  ╱        ╲  ╱  {h[5]}   │
    │            ╲╱          ╲╱            │
    │      8     ╱╲    7     ╱╲     6      │
    │   {h[8]}  ╱  ╲ {h[7]} ╱  ╲ {h[6]}    │
    │          ╱    ╲      ╱    ╲          │
    └───────────────────────────────────────────┘
          Lagna: {kundali['lagna']['rashi']} ({kundali['lagna']['longitude']:.2f}°)
"""

    return chart


def get_north_indian_chart_text(kundali: Dict) -> str:
    """
    Generate a text-based North Indian style Kundali chart with diamond pattern.
    This matches the traditional Drik Panchang North Indian chart layout.
    """
    houses = kundali["houses"]
    lagna = kundali["lagna"]

    # Get planets per house - return abbreviated names
    def hp(n, width=10):
        ps = houses.get(n, [])
        if not ps:
            return " " * width
        abbrevs = [PLANET_ABBREV[p] for p in ps]
        result = " ".join(abbrevs)
        if len(result) > width:
            result = ",".join(abbrevs)[:width]
        return result.center(width)

    # Build a proper North Indian diamond chart
    chart = f"""
╔════════════════════════════════════════════════════════════════════════════════╗
║                              LAGNA KUNDALI                                     ║
║                           (North Indian Style)                                 ║
║                      Lagna: {lagna['rashi']:<12} ({lagna['longitude']:>7.2f}°)                      ║
╚════════════════════════════════════════════════════════════════════════════════╝

        ┌───────────────────────────────────────────────────────────────────┐
        │ ╲                      ╱   ╲                       ╱              │
        │   ╲        12        ╱       ╲         1         ╱                │
        │     ╲  {hp(12,10)} ╱           ╲   {hp(1,10)}  ╱                  │
        │       ╲            ╱               ╲            ╱                  │
        │         ╲        ╱                   ╲        ╱                    │
        │           ╲    ╱                       ╲    ╱                      │
        │             ╲╱                           ╲╱                        │
        │  11        ╱  ╲                        ╱  ╲         2             │
        │{hp(11,10)}╱     ╲                    ╱     ╲ {hp(2,10)}          │
        │          ╱        ╲                ╱        ╲                     │
        │        ╱            ╲            ╱            ╲                   │
        │      ╱                ╲   AS   ╱                ╲                 │
        │    ╱                   ╲{lagna['rashi'][:5]:^5}╱                   ╲                │
        │  ╱        10            ╲    ╱          3         ╲              │
        │╱       {hp(10,10)}      ╲╱        {hp(3,10)}      ╲            │
        │╲                         ╱╲                         ╱            │
        │  ╲         9           ╱    ╲         4           ╱              │
        │    ╲    {hp(9,10)}   ╱        ╲   {hp(4,10)}    ╱                │
        │      ╲              ╱            ╲              ╱                 │
        │        ╲          ╱                ╲          ╱                   │
        │          ╲      ╱                    ╲      ╱                     │
        │            ╲  ╱                        ╲  ╱                       │
        │  8          ╲╱                          ╲╱           5            │
        │{hp(8,10)} ╱  ╲                        ╱  ╲  {hp(5,10)}          │
        │          ╱     ╲                    ╱     ╲                       │
        │        ╱         ╲                ╱         ╲                     │
        │      ╱             ╲            ╱             ╲                   │
        │    ╱        7        ╲        ╱        6        ╲                 │
        │  ╱      {hp(7,10)}    ╲    ╱     {hp(6,10)}     ╲               │
        │╱                        ╲╱                         ╲              │
        └───────────────────────────────────────────────────────────────────┘
"""
    return chart


# ============================================================================
# SUNRISE/SUNSET CALCULATIONS
# ============================================================================

def calculate_sunrise_sunset(jd: float, lat: float, lon: float, timezone_offset: float = 0) -> Tuple[float, float]:
    """
    Calculate sunrise and sunset times for a given location.
    Returns times as fractional hours in local time.

    Args:
        jd: Julian Day at 0h UT
        lat: Latitude in degrees (positive North)
        lon: Longitude in degrees (positive East)
        timezone_offset: Hours ahead of UTC

    Returns:
        Tuple of (sunrise_hour, sunset_hour) in local time
    """
    T = julian_centuries(jd)

    # Solar coordinates
    # Mean longitude of the Sun
    L0 = normalize_degrees(280.46646 + 36000.76983 * T)

    # Mean anomaly
    M = normalize_degrees(357.52911 + 35999.05029 * T)
    M_rad = deg_to_rad(M)

    # Equation of center
    C = (1.914602 - 0.004817 * T) * math.sin(M_rad)
    C += 0.019993 * math.sin(2 * M_rad)

    # Sun's true longitude
    sun_long = L0 + C

    # Obliquity of ecliptic
    epsilon = 23.439 - 0.00000036 * (jd - 2451545.0)
    epsilon_rad = deg_to_rad(epsilon)

    # Sun's right ascension and declination
    sun_long_rad = deg_to_rad(sun_long)
    sin_dec = math.sin(epsilon_rad) * math.sin(sun_long_rad)
    dec = math.asin(sin_dec)

    # Hour angle at sunrise/sunset
    lat_rad = deg_to_rad(lat)

    # Standard altitude for sunrise/sunset (-0.833 degrees for atmospheric refraction)
    h0 = deg_to_rad(-0.833)

    cos_H = (math.sin(h0) - math.sin(lat_rad) * math.sin(dec)) / (math.cos(lat_rad) * math.cos(dec))

    # Check for polar day/night
    if cos_H > 1:
        # Sun never rises (polar night)
        return None, None
    elif cos_H < -1:
        # Sun never sets (midnight sun)
        return 0, 24

    H = math.acos(cos_H)
    H_deg = rad_to_deg(H)

    # Equation of time (approximate)
    B = 360 * (jd - 2451545) / 365.25
    B_rad = deg_to_rad(B)
    EoT = 229.18 * (0.000075 + 0.001868 * math.cos(B_rad) - 0.032077 * math.sin(B_rad)
                    - 0.014615 * math.cos(2 * B_rad) - 0.040849 * math.sin(2 * B_rad))

    # Solar noon in local time
    solar_noon = 12 - lon / 15 + timezone_offset - EoT / 60

    # Sunrise and sunset
    sunrise = solar_noon - H_deg / 15
    sunset = solar_noon + H_deg / 15

    return sunrise, sunset


# ============================================================================
# MOONRISE/MOONSET CALCULATIONS
# ============================================================================

def moon_declination(jd: float) -> float:
    """Calculate Moon's declination in degrees"""
    T = julian_centuries(jd)

    # Moon's mean longitude
    Lp = 218.3164477 + 481267.88123421 * T

    # Moon's mean elongation
    D = 297.8501921 + 445267.1114034 * T

    # Moon's mean anomaly
    Mp = 134.9633964 + 477198.8675055 * T

    # Moon's argument of latitude
    F = 93.2720950 + 483202.0175233 * T

    # Convert to radians
    D_rad = deg_to_rad(D)
    Mp_rad = deg_to_rad(Mp)
    F_rad = deg_to_rad(F)

    # Latitude corrections (simplified)
    dB = 5128122 * math.sin(F_rad)
    dB += 280602 * math.sin(Mp_rad + F_rad)
    dB += 277693 * math.sin(Mp_rad - F_rad)
    dB += 173237 * math.sin(2 * D_rad - F_rad)

    # Moon's latitude
    beta = dB / 1000000

    # Obliquity of ecliptic
    epsilon = 23.439 - 0.00000036 * (jd - 2451545.0)
    epsilon_rad = deg_to_rad(epsilon)

    # Moon's longitude
    moon_long = normalize_degrees(moon_longitude(jd))
    moon_long_rad = deg_to_rad(moon_long)
    beta_rad = deg_to_rad(beta)

    # Declination
    sin_dec = math.sin(beta_rad) * math.cos(epsilon_rad) + \
              math.cos(beta_rad) * math.sin(epsilon_rad) * math.sin(moon_long_rad)

    dec = rad_to_deg(math.asin(sin_dec))
    return dec


def moon_right_ascension(jd: float) -> float:
    """Calculate Moon's right ascension in degrees"""
    T = julian_centuries(jd)

    # Moon's mean longitude
    Lp = 218.3164477 + 481267.88123421 * T

    # Moon's mean elongation
    D = 297.8501921 + 445267.1114034 * T

    # Moon's mean anomaly
    Mp = 134.9633964 + 477198.8675055 * T

    # Moon's argument of latitude
    F = 93.2720950 + 483202.0175233 * T

    # Convert to radians
    D_rad = deg_to_rad(D)
    Mp_rad = deg_to_rad(Mp)
    F_rad = deg_to_rad(F)

    # Longitude corrections
    dL = 6288774 * math.sin(Mp_rad)
    dL += 1274027 * math.sin(2 * D_rad - Mp_rad)
    dL += 658314 * math.sin(2 * D_rad)
    dL += 213618 * math.sin(2 * Mp_rad)

    moon_long = normalize_degrees(Lp + dL / 1000000)

    # Latitude (simplified)
    dB = 5128122 * math.sin(F_rad)
    beta = dB / 1000000

    # Obliquity
    epsilon = 23.439 - 0.00000036 * (jd - 2451545.0)
    epsilon_rad = deg_to_rad(epsilon)

    moon_long_rad = deg_to_rad(moon_long)
    beta_rad = deg_to_rad(beta)

    # Right ascension
    y = math.sin(moon_long_rad) * math.cos(epsilon_rad) - math.tan(beta_rad) * math.sin(epsilon_rad)
    x = math.cos(moon_long_rad)
    ra = rad_to_deg(math.atan2(y, x))

    return normalize_degrees(ra)


def calculate_moonrise_moonset(jd: float, lat: float, lon: float, timezone_offset: float, day: int, month: int, sunrise_hour: float = None) -> Tuple[Optional[float], Optional[float], bool, bool]:
    """
    Calculate moonrise and moonset times for a given location and date.

    Following Drik Panchang convention:
    - Moonrise: First moonrise AFTER sunrise (if before sunrise, use next day's moonrise)
    - Moonset: First moonset after local midnight

    The jd parameter should be Julian Day at 0h UT for the date.

    Returns:
        Tuple of (moonrise_hour, moonset_hour, moonrise_next_day, moonset_next_day)
        Times are in local time (0-24). Boolean flags indicate if event is on next day.
    """
    lat_rad = deg_to_rad(lat)

    # Standard altitude for moonrise/moonset
    # Moon's horizontal parallax (~57') is larger than refraction (~34'),
    # so the Moon appears to rise when its center is slightly above the geometric horizon
    # Typical value: about +0.125 degrees
    h0 = deg_to_rad(0.125)

    # Collect all moonrise and moonset events in the 48-hour window
    all_moonrises = []
    all_moonsets = []

    # Scan in 5-minute intervals for better accuracy
    prev_alt = None
    prev_ut_hour = None

    for minutes in range(0, 48 * 60, 5):  # Check 48 hours in 5-min intervals
        # Hours from 0h UT of the given date
        ut_hour = minutes / 60.0
        jd_check = jd + ut_hour / 24.0

        # Get moon's position
        dec = moon_declination(jd_check)
        dec_rad = deg_to_rad(dec)
        ra = moon_right_ascension(jd_check)

        # Greenwich Mean Sidereal Time
        gmst = 280.46061837 + 360.98564736629 * (jd_check - 2451545.0)
        gmst = normalize_degrees(gmst)

        # Local Sidereal Time
        lst = normalize_degrees(gmst + lon)

        # Hour angle
        ha = lst - ra
        if ha > 180:
            ha -= 360
        if ha < -180:
            ha += 360
        ha_rad = deg_to_rad(ha)

        # Altitude
        sin_alt = math.sin(lat_rad) * math.sin(dec_rad) + \
                  math.cos(lat_rad) * math.cos(dec_rad) * math.cos(ha_rad)
        sin_alt = max(-1, min(1, sin_alt))
        alt = math.asin(sin_alt)

        # Check for rise/set (crossing h0)
        if prev_alt is not None:
            # Note: jd passed to this function is already at local midnight (jd_midnight_ut - tz_offset/24)
            # So ut_hour from this point is actually hours from local midnight
            # We DON'T add timezone_offset again - that would double-count it
            prev_local_raw = prev_ut_hour  # Already local time since jd is at local midnight

            # Moonrise: altitude crosses h0 going up
            if prev_alt < h0 and alt >= h0:
                frac = (h0 - prev_alt) / (alt - prev_alt)
                rise_local_raw = prev_local_raw + frac * (5.0 / 60.0)
                if rise_local_raw >= 0:  # Skip events before midnight
                    all_moonrises.append(rise_local_raw)

            # Moonset: altitude crosses h0 going down
            elif prev_alt >= h0 and alt < h0:
                frac = (h0 - prev_alt) / (alt - prev_alt)
                set_local_raw = prev_local_raw + frac * (5.0 / 60.0)
                if set_local_raw >= 0:  # Skip events before midnight
                    all_moonsets.append(set_local_raw)

        prev_alt = alt
        prev_ut_hour = ut_hour

    # Determine moonrise to report (following Drik Panchang convention)
    # Use first moonrise that occurs AFTER sunrise
    moonrise = None
    moonrise_next_day = False

    # Default sunrise to 6 AM if not provided
    ref_sunrise = sunrise_hour if sunrise_hour is not None else 6.0

    for rise in all_moonrises:
        # Check if this moonrise is after sunrise
        if rise >= ref_sunrise:
            if rise >= 24:
                moonrise = rise - 24
                moonrise_next_day = True
            else:
                moonrise = rise
                moonrise_next_day = False
            break

    # Determine moonset
    # Drik Panchang convention: Show the first moonset that occurs during the calendar day
    # (from 00:00 to 23:59 local time), regardless of when moonrise occurs.
    # This means moonset can be BEFORE moonrise in the display.
    moonset = None
    moonset_next_day = False

    for set_time in all_moonsets:
        # Find the first moonset that occurs during the day (0-24 hours from midnight)
        if 0 <= set_time < 24:
            moonset = set_time
            moonset_next_day = False
            break
        elif 24 <= set_time < 48:
            # Only use next day moonset if no same-day moonset exists
            if moonset is None:
                moonset = set_time - 24
                moonset_next_day = True
            break

    return moonrise, moonset, moonrise_next_day, moonset_next_day


# ============================================================================
# VIKRAM SAMVAT CALCULATION
# ============================================================================

def calculate_vikram_samvat(year: int, month: int, sun_longitude: float, tithi_idx: int = None) -> Dict:
    """
    Calculate Vikram Samvat year, Samvatsara name, and Hindu month.

    Vikram Samvat is ~57 years ahead of Gregorian calendar.
    The year changes at different times depending on regional tradition:
    - North India (Purnimant): Year changes on Chaitra Shukla Pratipada
    - Gujarat: Year changes on Kartik Shukla Pratipada (Diwali)
    - South India uses Shalivahana Shaka instead

    Hindu month in Purnimant system:
    The month is named for the nakshatra where Purnima falls.
    Formula: month = (sun_rashi_at_purnima + 1) % 12

    Since Sun moves ~1° per day:
    - Shukla Paksha: estimate Sun position at upcoming Purnima
    - Krishna Paksha: use Sun position at recent Purnima

    Verified against Drik Panchang 2025-2026:
    - Oct 6, 2025 Purnima: Sun in Kanya (5) -> Ashwin (6) ✓
    - Nov 5, 2025 Purnima: Sun in Tula (6) -> Kartik (7) ✓
    - Dec 4, 2025 Purnima: Sun in Vrischika (7) -> Margashirsha (8) ✓
    - Feb 1, 2026 Purnima: Sun in Makara (9) -> Magha (10) ✓
    - Apr 1, 2026 Purnima: Sun in Meena (11) -> Chaitra (0) ✓

    Args:
        year: Gregorian year
        month: Gregorian month
        sun_longitude: Sidereal Sun longitude
        tithi_idx: Tithi index (0-29) for Purnimant month calculation
    """
    # Calculate Hindu month using Purnimant system (North India)
    # Month is named for the Purnima that ENDS it
    # Month begins AFTER the previous Purnima, ends AT the next Purnima
    # Order: Krishna Paksha (tithi 15-29) FIRST, then Shukla Paksha (tithi 0-14)
    # So for ALL tithis, use the UPCOMING Purnima that ends this month
    if tithi_idx is not None:
        if tithi_idx <= 14:  # Shukla Paksha - Purnima coming soon
            days_to_purnima = 14 - tithi_idx
        else:  # Krishna Paksha - at start of month, Purnima is further away
            days_to_purnima = (30 - tithi_idx) + 14

        sun_at_purnima = (sun_longitude + days_to_purnima) % 360
        sun_rashi_at_purnima = int(sun_at_purnima / 30)
        degree_in_rashi_at_purnima = sun_at_purnima % 30

        # Due to lunar/solar month drift:
        # - Sun in early degrees (< 15°) at Purnima: month = sun_rashi
        # - Sun in late degrees (>= 15°) at Purnima: month = sun_rashi + 1
        if degree_in_rashi_at_purnima < 15:
            lunar_month_index = sun_rashi_at_purnima
        else:
            lunar_month_index = (sun_rashi_at_purnima + 1) % 12
    else:
        # Fallback without tithi info - use current Sun position
        sun_rashi = int(sun_longitude / 30)
        degree_in_rashi = sun_longitude % 30
        if degree_in_rashi < 15:
            lunar_month_index = sun_rashi
        else:
            lunar_month_index = (sun_rashi + 1) % 12

    # Vikram Samvat year
    # New year starts on Chaitra Shukla Pratipada (March/April)
    # The year changes when:
    # 1. We are in Chaitra month (lunar_month_index == 0) AND
    # 2. We are in Shukla Paksha (tithi_idx < 15)
    # OR we are past Chaitra (lunar_month_index > 0 and < 6 for first half of year)

    # Base calculation: VS = Gregorian year + 57 for dates after Chaitra Shukla Pratipada
    # VS = Gregorian year + 56 for dates before Chaitra Shukla Pratipada

    # Check if we're past the new year boundary
    # Hindu year goes: Chaitra(0) -> Vaishakha(1) -> ... -> Phalguna(11) -> [NEW YEAR]
    # New year starts on Chaitra Shukla Pratipada (usually in March/April)
    # 
    # IMPORTANT: For Gregorian months Jan-Mar, we're typically BEFORE the Hindu new year
    # So even though the lunar month might be Margashirsha or Pausha (months 8-9),
    # if it's January of Gregorian year X, it's still part of the Hindu year
    # that started in Chaitra of Gregorian year X-1
    #
    # Examples:
    # - Dec 25, 2026 (Margashirsha) -> VS 2083 (new year started Chaitra 2026)
    # - Jan 1, 2027 (Pausha/Margashirsha) -> VS 2083 (same Hindu year as above)
    # - Apr 1, 2027 (Chaitra) -> VS 2084 (new Hindu year started)
    
    is_new_year = False
    if month >= 4:  # April onwards - Hindu new year has started in this Gregorian year
        is_new_year = True
    elif month <= 3:  # January to March - still in previous Hindu year
        is_new_year = False

    if is_new_year:
        vs_year = year + 57
    else:
        vs_year = year + 56

    # Samvatsara (60-year Jupiter cycle)
    # Reference: 2000 AD = Vikram Samvat 2057 = Samvatsara "Pingala" (index 50)
    # 2026 = VS 2082/2083
    # Samvatsara index = (VS year - 1) % 60
    # For VS 2082: (2082 - 1) % 60 = 2081 % 60 = 41 = "Plavanga"
    # But Drik Panchang shows "Kalayukta" for 2082
    # Adjusting: Kalayukta is index 51
    # So formula: (VS year + 9) % 60
    samvatsara_index = (vs_year + 9) % 60
    samvatsara_name = SAMVATSARA_NAMES[samvatsara_index]

    # Calculate Amanta month
    # In Amanta system, Krishna Paksha belongs to the PREVIOUS month compared to Purnimant
    # Purnimant: Krishna Paksha of Phalguna -> Amanta: Krishna Paksha of Magha
    # So for Krishna Paksha (tithi >= 15), Amanta month = Purnimant month - 1
    if tithi_idx is not None and tithi_idx >= 15:  # Krishna Paksha
        amanta_month_index = (lunar_month_index - 1) % 12
    else:  # Shukla Paksha - same month in both systems
        amanta_month_index = lunar_month_index

    return {
        "year": vs_year,
        "samvatsara": samvatsara_name,
        "month": HINDU_MONTHS[amanta_month_index],  # Primary month (Amanta - matches Drik Panchang header)
        "month_amanta": HINDU_MONTHS[amanta_month_index],
        "month_purnimant": HINDU_MONTHS[lunar_month_index],
        "month_index": amanta_month_index + 1,  # 1-based index for Amanta month
        "month_index_purnimant": lunar_month_index + 1
    }


# ============================================================================
# AMRIT KALAM CALCULATION
# ============================================================================

def calculate_amrit_kalam(nakshatra_idx: int, nakshatra_start: float, nakshatra_end: float,
                          sunrise: float, sunset: float) -> Tuple[Optional[float], Optional[float], bool, bool]:
    """
    Calculate Amrit Kalam - an auspicious time period based on Nakshatra.

    Amrit Kalam is calculated based on Varjyam (inauspicious time).
    According to traditional texts:
    - Each nakshatra has a specific Varjyam starting ghatika
    - Varjyam lasts 4 ghatikas
    - Amrit Kalam starts immediately after Varjyam ends (Varjyam_start + 4)
    - Amrit Kalam also lasts 4 ghatikas

    1 Ghatika = nakshatra_duration / 60 (each nakshatra has 60 ghatikas)
    4 Ghatikas = approximately 1 hour 20-40 minutes depending on nakshatra duration

    Args:
        nakshatra_idx: Index of the nakshatra (0-26)
        nakshatra_start: Start time of nakshatra (fractional hours from midnight)
        nakshatra_end: End time of nakshatra (fractional hours from midnight)
        sunrise: Sunrise time (fractional hours)
        sunset: Sunset time (fractional hours)

    Returns:
        Tuple of (amrit_start, amrit_end, start_next_day, end_next_day)
    """
    # Amrit Kalam ghatika values for each nakshatra
    # Source: Prashnamarga - Table 5.6 from Wisdomlib
    # Reference: https://www.wisdomlib.org/hinduism/essay/significance-of-the-moon-in-ancient-civilizations/d/doc1187665.html
    #
    # These are the authoritative Prashnamarga Amrit Ghatika start values.
    # Drik Panchang follows this convention.
    # Amrit Kalam lasts 4 ghatikas (approx 96-108 minutes depending on nakshatra duration).
    #
    # Formula: Amrit_Start = Nakshatra_Start + (ghatika_value / 60) * nakshatra_duration
    #
    # Verified against Drik Panchang for multiple dates and locations.
    amrit_ghatika_start_values = {
        0: 42,   # Ashwini (Prashnamarga: 42-46)
        1: 48,   # Bharani (Prashnamarga: 48-52)
        2: 54,   # Krittika (Prashnamarga: 54-58)
        3: 52,   # Rohini (Prashnamarga: 52-56)
        4: 38,   # Mrigashira (Prashnamarga: 38-42)
        5: 35,   # Ardra (Prashnamarga: 35-39)
        6: 54,   # Punarvasu (Prashnamarga: 54-58)
        7: 44,   # Pushya (Prashnamarga: 44-48)
        8: 56,   # Ashlesha (Prashnamarga: 56-60)
        9: 54,   # Magha (Prashnamarga: 54-58)
        10: 44,  # Purva Phalguni (Prashnamarga: 44-48)
        11: 42,  # Uttara Phalguni (Prashnamarga: 42-46)
        12: 45,  # Hasta (Prashnamarga: 45-49)
        13: 44,  # Chitra (Prashnamarga: 44-48)
        14: 38,  # Swati (Prashnamarga: 38-42)
        15: 38,  # Vishakha (Prashnamarga: 38-42)
        16: 28,  # Anuradha (Prashnamarga: 28-32)
        17: 38,  # Jyeshtha (Prashnamarga: 38-42)
        18: 44,  # Moola (Prashnamarga: 44-48)
        19: 48,  # Purva Ashadha (Prashnamarga: 48-52)
        20: 44,  # Uttara Ashadha (Prashnamarga: 44-48)
        21: 34,  # Shravana (Prashnamarga: 34-38)
        22: 34,  # Dhanishta (Prashnamarga: 34-38)
        23: 42,  # Shatabhisha (Prashnamarga: 42-46)
        24: 40,  # Purva Bhadrapada (Prashnamarga: 40-44)
        25: 48,  # Uttara Bhadrapada (Prashnamarga: 48-52)
        26: 54,  # Revati (Prashnamarga: 54-58)
    }

    amrit_ghatika_start = amrit_ghatika_start_values.get(nakshatra_idx, 52)

    # Calculate nakshatra duration
    nakshatra_duration = nakshatra_end - nakshatra_start
    if nakshatra_duration < 0:
        nakshatra_duration += 24  # Handle day wrap
    if nakshatra_duration > 30:  # Nakshatra started previous day
        nakshatra_duration = nakshatra_duration - 24 if nakshatra_duration > 36 else nakshatra_duration

    # Each nakshatra has 60 ghatikas total
    ghatika_duration = nakshatra_duration / 60  # Duration of 1 ghatika in hours

    # Amrit Kalam lasts 4 ghatikas
    amrit_duration = 4 * ghatika_duration

    # Calculate Amrit Kalam start time
    amrit_start = nakshatra_start + (amrit_ghatika_start * ghatika_duration)

    # Track if start is next day (before normalizing)
    start_next_day = amrit_start >= 24

    # Handle day wrap for start
    while amrit_start >= 24:
        amrit_start -= 24

    amrit_end = amrit_start + amrit_duration

    # Track if end is next day (either start was next day, or end crosses midnight)
    end_next_day = start_next_day or amrit_end >= 24

    while amrit_end >= 24:
        amrit_end -= 24

    return amrit_start, amrit_end, start_next_day, end_next_day


# ============================================================================
# PANCHANG ELEMENT CALCULATIONS
# ============================================================================

def calculate_tithi(sun_long: float, moon_long: float) -> Tuple[int, float]:
    """
    Calculate Tithi from Sun and Moon longitudes.

    Tithi = (Moon - Sun) / 12 degrees
    Each tithi spans 12 degrees of Moon-Sun separation.

    Returns:
        Tuple of (tithi_index 0-29, degrees_remaining_in_tithi)
    """
    diff = moon_long - sun_long
    if diff < 0:
        diff += 360

    tithi_index = int(diff / 12)
    degrees_elapsed = diff % 12
    degrees_remaining = 12 - degrees_elapsed

    return tithi_index, degrees_remaining


def calculate_nakshatra(moon_long: float) -> Tuple[int, float]:
    """
    Calculate Nakshatra from Moon's sidereal longitude.

    Each nakshatra spans 13°20' (13.333... degrees).

    Returns:
        Tuple of (nakshatra_index 0-26, degrees_remaining_in_nakshatra)
    """
    nakshatra_span = 360 / 27  # 13.333... degrees

    nakshatra_index = int(moon_long / nakshatra_span)
    degrees_elapsed = moon_long % nakshatra_span
    degrees_remaining = nakshatra_span - degrees_elapsed

    return nakshatra_index % 27, degrees_remaining


def find_nakshatra_end_time(jd_start: float, nakshatra_idx: int, max_hours: float = 48) -> float:
    """
    Find the precise JD when the current nakshatra ends using bisection.

    Args:
        jd_start: Julian Day to start searching from
        nakshatra_idx: Current nakshatra index (0-26)
        max_hours: Maximum hours to search forward

    Returns:
        Julian Day when nakshatra changes
    """
    nakshatra_span = 360 / 27
    target_boundary = (nakshatra_idx + 1) * nakshatra_span
    if target_boundary >= 360:
        target_boundary -= 360

    # Binary search for the transition point
    jd_low = jd_start
    jd_high = jd_start + max_hours / 24

    for _ in range(50):  # 50 iterations gives precision of ~0.05 seconds
        jd_mid = (jd_low + jd_high) / 2
        moon_long = get_moon_sidereal(jd_mid)
        current_idx = int(moon_long / nakshatra_span) % 27

        if current_idx == nakshatra_idx:
            jd_low = jd_mid
        else:
            jd_high = jd_mid

    return (jd_low + jd_high) / 2


def find_tithi_end_time(jd_start: float, tithi_idx: int, max_hours: float = 48) -> float:
    """
    Find the precise JD when the current tithi ends using bisection.

    Args:
        jd_start: Julian Day to start searching from
        tithi_idx: Current tithi index (0-29)
        max_hours: Maximum hours to search forward

    Returns:
        Julian Day when tithi changes
    """
    # Binary search for the transition point
    jd_low = jd_start
    jd_high = jd_start + max_hours / 24

    for _ in range(50):  # 50 iterations gives precision of ~0.05 seconds
        jd_mid = (jd_low + jd_high) / 2
        moon_long = get_moon_sidereal(jd_mid)
        sun_long = get_sun_sidereal(jd_mid)
        current_idx, _ = calculate_tithi(sun_long, moon_long)

        if current_idx == tithi_idx:
            jd_low = jd_mid
        else:
            jd_high = jd_mid

    return (jd_low + jd_high) / 2


def find_yoga_end_time(jd_start: float, yoga_idx: int, max_hours: float = 48) -> float:
    """
    Find the precise JD when the current yoga ends using bisection.

    Args:
        jd_start: Julian Day to start searching from
        yoga_idx: Current yoga index (0-26)
        max_hours: Maximum hours to search forward

    Returns:
        Julian Day when yoga changes
    """
    # Binary search for the transition point
    jd_low = jd_start
    jd_high = jd_start + max_hours / 24

    for _ in range(50):  # 50 iterations gives precision of ~0.05 seconds
        jd_mid = (jd_low + jd_high) / 2
        moon_long = get_moon_sidereal(jd_mid)
        sun_long = get_sun_sidereal(jd_mid)
        current_idx, _ = calculate_yoga(sun_long, moon_long)

        if current_idx == yoga_idx:
            jd_low = jd_mid
        else:
            jd_high = jd_mid

    return (jd_low + jd_high) / 2


def calculate_yoga(sun_long: float, moon_long: float) -> Tuple[int, float]:
    """
    Calculate Yoga from Sun and Moon longitudes.

    Yoga = (Sun + Moon) / 13°20'

    Returns:
        Tuple of (yoga_index 0-26, degrees_remaining_in_yoga)
    """
    yoga_span = 360 / 27  # 13.333... degrees

    total = sun_long + moon_long
    if total >= 360:
        total -= 360

    yoga_index = int(total / yoga_span)
    degrees_elapsed = total % yoga_span
    degrees_remaining = yoga_span - degrees_elapsed

    return yoga_index % 27, degrees_remaining


def calculate_karana(tithi_index: int, degrees_in_tithi: float) -> Tuple[int, str]:
    """
    Calculate Karana from Tithi.

    Each tithi has 2 karanas (each karana = 6 degrees).
    The first karana of Shukla Pratipada is Kimstughna (fixed).

    Returns:
        Tuple of (karana_index, karana_name)
    """
    # Calculate which half of tithi we're in
    # First half: 0-6 degrees elapsed, Second half: 6-12 degrees
    tithi_degrees_elapsed = 12 - degrees_in_tithi  # Convert remaining to elapsed

    karana_number = tithi_index * 2
    if tithi_degrees_elapsed >= 6:
        karana_number += 1

    # There are 60 karanas in a lunar month
    # First karana of Shukla Pratipada (tithi 0) = Kimstughna (index 10)
    # Karanas 0-6 (Bava to Vishti) repeat 8 times
    # Karanas 7-10 (Shakuni, Chatushpada, Nagava, Kimstughna) are fixed

    if karana_number == 0:
        return 10, KARANA_NAMES[10]  # Kimstughna
    elif karana_number == 57:
        return 7, KARANA_NAMES[7]   # Shakuni
    elif karana_number == 58:
        return 8, KARANA_NAMES[8]   # Chatushpada
    elif karana_number == 59:
        return 9, KARANA_NAMES[9]   # Nagava
    else:
        # Repeating karanas (0-6)
        index = ((karana_number - 1) % 7)
        return index, KARANA_NAMES[index]


def calculate_paksha(tithi_index: int) -> str:
    """Determine Paksha (lunar fortnight) from Tithi index"""
    if tithi_index < 15:
        return PAKSHA_NAMES[0]  # Shukla Paksha
    else:
        return PAKSHA_NAMES[1]  # Krishna Paksha


def calculate_two_karanas(tithi_index: int, tithi_remaining: float, tithi_rate: float, sunrise: float) -> Dict:
    """
    Calculate both karanas for the day with their end times.

    Each tithi has 2 karanas (each karana = 6 degrees of Moon-Sun separation).

    Returns:
        Dictionary with first_karana, second_karana, their end times, and third karana
    """
    tithi_degrees_elapsed = 12 - tithi_remaining

    # Determine current karana number (0-59 in the lunar month)
    karana_number = tithi_index * 2
    if tithi_degrees_elapsed >= 6:
        karana_number += 1

    def get_karana_name(kn: int) -> str:
        """Get karana name from karana number (0-59)"""
        if kn == 0:
            return KARANA_NAMES[10]  # Kimstughna
        elif kn == 57:
            return KARANA_NAMES[7]   # Shakuni
        elif kn == 58:
            return KARANA_NAMES[8]   # Chatushpada
        elif kn == 59:
            return KARANA_NAMES[9]   # Nagava
        else:
            return KARANA_NAMES[(kn - 1) % 7]

    first_karana = get_karana_name(karana_number)
    second_karana = get_karana_name((karana_number + 1) % 60)
    third_karana = get_karana_name((karana_number + 2) % 60)

    # Calculate end times
    # First karana ends when 6 degrees are completed in current half-tithi
    if tithi_degrees_elapsed < 6:
        # We're in first half of tithi
        first_karana_remaining = 6 - tithi_degrees_elapsed
    else:
        # We're in second half
        first_karana_remaining = 12 - tithi_degrees_elapsed

    first_karana_end_hours = (first_karana_remaining / tithi_rate) * 24 if tithi_rate > 0 else 12
    first_karana_end_time = sunrise + first_karana_end_hours

    # Second karana is always 6 degrees = half a tithi
    karana_duration_hours = (6 / tithi_rate) * 24 if tithi_rate > 0 else 12
    second_karana_end_time = first_karana_end_time + karana_duration_hours
    
    # Third karana also lasts 6 degrees
    third_karana_end_time = second_karana_end_time + karana_duration_hours

    return {
        "first": first_karana,
        "first_end_time": first_karana_end_time,
        "second": second_karana,
        "second_end_time": second_karana_end_time,
        "third": third_karana,
        "third_end_time": third_karana_end_time
    }


def calculate_shaka_samvat(year: int, month: int, lunar_month_index: int = None, tithi_idx: int = None) -> Dict:
    """
    Calculate Shaka Samvat year and associated Samvatsara.

    Shaka Samvat = Gregorian year - 78
    New year starts on Chaitra Shukla Pratipada (March/April)

    Args:
        year: Gregorian year
        month: Gregorian month (1-12)
        lunar_month_index: Hindu lunar month (0 = Chaitra) - not used in simplified logic
        tithi_idx: Tithi index (0-29, 0-14 = Shukla Paksha) - not used in simplified logic
    """
    # Shaka Samvat year
    # New year starts on Chaitra Shukla Pratipada (usually March/April)
    # 
    # IMPORTANT: For Gregorian months Jan-Mar, we're typically BEFORE the Hindu new year
    # So even though the lunar month might be Margashirsha or Pausha,
    # if it's January of Gregorian year X, it's still part of the Shaka year
    # that started in Chaitra of Gregorian year X-1
    #
    # Examples:
    # - Dec 25, 2026 -> Shaka 1948 (new year started Chaitra 2026)
    # - Jan 1, 2027 -> Shaka 1948 (same Shaka year as above)
    # - Apr 1, 2027 -> Shaka 1949 (new Shaka year started)
    
    is_new_year = False
    if month >= 4:  # April onwards - Hindu new year has started in this Gregorian year
        is_new_year = True
    elif month <= 3:  # January to March - still in previous Hindu year
        is_new_year = False

    if is_new_year:
        shaka_year = year - 78
    else:
        shaka_year = year - 79

    # Samvatsara for Shaka
    # Shaka Samvat uses same Samvatsara cycle as Vikram Samvat
    # For 2026: Shaka 1948 should be "Parabhava" (index 39)
    # Reference: Shaka 1947 = Vishvavasu (index 38)
    # Offset calculation: (shaka_year + 11) % 60
    # Verification: (1948 + 11) % 60 = 39 = Parabhava ✓
    # Verification: (1947 + 11) % 60 = 38 = Vishvavasu ✓
    samvatsara_index = (shaka_year + 11) % 60
    samvatsara_name = SAMVATSARA_NAMES[samvatsara_index]

    return {
        "year": shaka_year,
        "samvatsara": samvatsara_name
    }


def calculate_surya_nakshatra(sun_longitude: float) -> Tuple[int, str]:
    """
    Calculate Sun's nakshatra from its sidereal longitude.

    Returns:
        Tuple of (nakshatra_index 0-26, nakshatra_name)
    """
    nakshatra_span = 360 / 27  # 13.333... degrees
    nakshatra_index = int(sun_longitude / nakshatra_span) % 27
    return nakshatra_index, NAKSHATRA_NAMES[nakshatra_index]


def is_ganda_moola(nakshatra_index: int) -> bool:
    """Check if the nakshatra is a Ganda Moola nakshatra"""
    return nakshatra_index in GANDA_MOOLA_NAKSHATRAS


def calculate_ganda_moola(nakshatra_idx: int, nakshatra_end_time: float, sunrise: float, next_sunrise: float = None) -> Optional[Dict]:
    """
    Calculate Ganda Moola timing if applicable.

    Ganda Moola occurs when Moon is in: Ashwini, Ashlesha, Magha, Jyeshtha, Moola, or Revati

    Returns:
        Dictionary with start and end time, or None if no Ganda Moola
    """
    if not is_ganda_moola(nakshatra_idx):
        return None

    # Ganda Moola runs from sunrise until nakshatra ends
    return {
        "start": sunrise,
        "end": nakshatra_end_time,
        "nakshatra": NAKSHATRA_NAMES[nakshatra_idx]
    }


def calculate_bhadra(karana_data: Dict, sunrise: float, tithi_end_time: float = None, tithi_rate: float = None) -> Optional[Dict]:
    """
    Calculate Bhadra (Vishti Karana) timing.

    Bhadra occurs during Vishti Karana, which is the 7th karana in the repeating cycle.
    It's considered inauspicious.

    Args:
        karana_data: Dictionary with karana info and end times
        sunrise: Sunrise time in fractional hours
        tithi_end_time: End time of current tithi (for third karana calculation)
        tithi_rate: Rate of tithi progression in degrees/day

    Returns:
        Dictionary with start and end time, or None if no Bhadra
    """
    bhadra_start = None
    bhadra_end = None

    # Check if any of the karanas is Vishti
    if karana_data["first"] == "Vishti":
        bhadra_start = sunrise
        bhadra_end = karana_data["first_end_time"]
    elif karana_data["second"] == "Vishti":
        bhadra_start = karana_data["first_end_time"]
        bhadra_end = karana_data["second_end_time"]
    elif karana_data["third"] == "Vishti":
        # Vishti as third karana means it's the FIRST karana of the NEXT tithi
        # It starts approximately when the second karana ends
        bhadra_start = karana_data["second_end_time"]
        
        # For Bhadra duration, use the first karana duration as reference
        # This is more accurate since the first karana duration reflects
        # the moon's speed during the early part of the day, which is closer
        # to overnight conditions when the third karana (Vishti) occurs
        first_karana_end = karana_data.get("first_end_time", sunrise + 6)
        first_karana_duration = first_karana_end - sunrise
        
        # Sanity check: karana should be 4-8 hours typically
        if first_karana_duration < 4:
            first_karana_duration = 5.5
        elif first_karana_duration > 8:
            first_karana_duration = 6
            
        bhadra_end = bhadra_start + first_karana_duration

    if bhadra_start is not None:
        return {
            "start": bhadra_start,
            "end": bhadra_end
        }
    return None


def calculate_rashi(longitude: float) -> Tuple[int, str]:
    """Calculate Rashi (zodiac sign) from longitude"""
    rashi_index = int(longitude / 30)
    return rashi_index, RASHI_NAMES[rashi_index]


def get_lunar_month(sun_long: float, moon_long: float, tithi_idx: int = None) -> int:
    """
    Calculate the lunar month (Purnimant system).

    In the Purnimant system (North India):
    - Month is named for the Purnima that ENDS it
    - Month begins the day AFTER the previous Purnima
    - Month ends AT the next Purnima (inclusive)
    - Order within month: Krishna Paksha (tithi 15-29) FIRST, then Shukla Paksha (tithi 0-14)

    So for ALL tithis, we look at the UPCOMING Purnima that will end this month:
    - Shukla Paksha (tithi 0-14): Purnima is 14 - tithi days away
    - Krishna Paksha (tithi 15-29): Purnima is (30 - tithi) + 14 days away

    The formula: month is determined by Sun's position at the upcoming Purnima
    - When Sun is in early degrees (< 15°) at Purnima: month = sun_rashi
    - When Sun is in late degrees (>= 15°) at Purnima: month = sun_rashi + 1

    Verified against Drik Panchang 2025-2026.

    Args:
        sun_long: Sidereal Sun longitude (0-360)
        moon_long: Sidereal Moon longitude (0-360)
        tithi_idx: Tithi index (0-29) for Purnimant month calculation

    Returns:
        Lunar month index (0-11): 0=Chaitra, 1=Vaishakha, etc.
    """
    if tithi_idx is not None:
        # In Purnimant system, ALWAYS use the UPCOMING Purnima that ends this month
        if tithi_idx <= 14:  # Shukla Paksha - Purnima coming soon
            days_to_purnima = 14 - tithi_idx
        else:  # Krishna Paksha - at start of month, Purnima is further away
            days_to_purnima = (30 - tithi_idx) + 14

        sun_at_purnima = (sun_long + days_to_purnima) % 360
        sun_rashi_at_purnima = int(sun_at_purnima / 30)
        degree_in_rashi_at_purnima = sun_at_purnima % 30

        # The Hindu month is named based on Sun's position at Purnima
        # Due to the ~29.5-day lunar month vs ~30-day solar month drift:
        # - When Sun is in early degrees (< 15°) at Purnima: month = sun_rashi
        # - When Sun is in late degrees (>= 15°) at Purnima: month = sun_rashi + 1
        if degree_in_rashi_at_purnima < 15:
            return sun_rashi_at_purnima
        else:
            return (sun_rashi_at_purnima + 1) % 12
    else:
        # Fallback without tithi info - use current Sun position
        sun_rashi = int(sun_long / 30)
        degree_in_rashi = sun_long % 30
        if degree_in_rashi < 15:
            return sun_rashi
        else:
            return (sun_rashi + 1) % 12


def get_festivals_algorithmic(tithi_idx: int, nakshatra_idx: int, paksha: str,
                               sun_long: float, moon_long: float, weekday: int,
                               prev_sun_long: float = None,
                               lunar_month_name_override: str = None,
                               tithi_end_hour: float = None,
                               next_tithi_idx: int = None) -> list:
    """
    Calculate festivals algorithmically based on Panchang elements.

    This function determines festivals based on:
    1. Tithi (lunar day)
    2. Nakshatra (lunar mansion)
    3. Paksha (lunar fortnight)
    4. Lunar month
    5. Solar position (for Sankranti)
    6. Weekday
    7. Tithi timing (for festivals based on muhurta-specific tithi)

    Args:
        tithi_idx: Tithi index (0-29)
        nakshatra_idx: Nakshatra index (0-26)
        paksha: "Shukla" or "Krishna"
        sun_long: Sidereal Sun longitude
        moon_long: Sidereal Moon longitude
        weekday: Day of week (0=Sunday, 6=Saturday)
        prev_sun_long: Previous day's Sun longitude (for Sankranti detection)
        lunar_month_name_override: Optional lunar month name from Vikram Samvat calculation
        tithi_end_hour: Hour (from midnight) when current tithi ends (for muhurta-based festivals)
        next_tithi_idx: Index of next tithi (for muhurta-based festivals)

    Returns:
        List of festival names
    """
    festivals = []

    # Use Vikram Samvat lunar month if provided, otherwise calculate from Sun position
    if lunar_month_name_override:
        lunar_month_name = lunar_month_name_override
        # Map month name to index
        try:
            lunar_month = LUNAR_MONTHS.index(lunar_month_name)
        except ValueError:
            lunar_month = get_lunar_month(sun_long, moon_long)
            lunar_month_name = LUNAR_MONTHS[lunar_month]
    else:
        lunar_month = get_lunar_month(sun_long, moon_long)
        lunar_month_name = LUNAR_MONTHS[lunar_month]
    is_shukla = paksha == "Shukla Paksha"
    paksha_idx = 0 if is_shukla else 1

    # For festival calculations (especially Ekadashi), use Amant month system
    # Amant system: Month starts/ends with New Moon
    # Purnimant system: Month starts/ends with Full Moon
    # During Krishna Paksha, Amant month = Purnimant month - 1
    # Most Ekadashi mappings in EKADASHI_NAMES use Amant convention
    amant_lunar_month = lunar_month
    if not is_shukla:  # Krishna Paksha
        amant_lunar_month = (lunar_month - 1) % 12
    amant_lunar_month_name = LUNAR_MONTHS[amant_lunar_month]

    # Tithi names for reference
    tithi_in_paksha = tithi_idx % 15  # 0-14 within each paksha

    # =========================================================================
    # 1. TITHI-BASED FESTIVALS (occur every month)
    # =========================================================================

    # Purnima (Full Moon) - Tithi 14 of Shukla Paksha
    if tithi_in_paksha == 14 and is_shukla:
        festivals.append(f"{lunar_month_name} Purnima")

    # Amavasya (New Moon) - Tithi 14 of Krishna Paksha (index 29)
    if tithi_idx == 29:
        festivals.append(f"{lunar_month_name} Amavasya")
        festivals.append("Darsha Amavasya")

    # Ekadashi - 11th tithi in each paksha
    if tithi_in_paksha == 10:  # 0-indexed, so 10 = Ekadashi
        # Check for duplicate Ekadashi spanning two sunrises
        # If Ekadashi ends early next morning (24-32 hrs), skip today to avoid duplicate
        add_ekadashi = True
        if tithi_end_hour is not None and 24 <= tithi_end_hour <= 32:
            add_ekadashi = False  # Will be added on the next day instead

        if add_ekadashi:
            # Use Amant lunar month for Ekadashi lookup
            ekadashi_key = (amant_lunar_month, paksha_idx)
            if ekadashi_key in EKADASHI_NAMES:
                festivals.append(EKADASHI_NAMES[ekadashi_key])
            else:
                festivals.append("Ekadashi Vrat")

    # Pradosh Vrat - Trayodashi (13th tithi)
    if tithi_in_paksha == 12:  # 0-indexed, so 12 = Trayodashi
        # Add weekday prefix for special Pradosh
        weekday_names = ["Ravi", "Som", "Mangal", "Budh", "Guru", "Shukra", "Shani"]
        festivals.append(f"{weekday_names[weekday]} Pradosh Vrat")

    # Masik Shivaratri - Chaturdashi of Krishna Paksha
    if tithi_in_paksha == 13 and not is_shukla:
        festivals.append("Masik Shivaratri")

    # Chaturthi - Sankashti Chaturthi (Krishna Paksha) / Sankarshana Chaturthi (Shukla Paksha)
    # Note: Vinayaka/Ganesh Chaturthi is ONLY in Bhadrapada Shukla Chaturthi (handled separately)
    if tithi_in_paksha == 3:  # 0-indexed, so 3 = Chaturthi
        if not is_shukla:
            festivals.append("Sankashti Chaturthi")
        else:
            # Shukla Chaturthi is Sankarshana Chaturthi (monthly)
            # Vinayaka/Ganesh Chaturthi only in Bhadrapada month
            festivals.append("Sankarshana Chaturthi")

    # Ashtami - 8th tithi
    if tithi_in_paksha == 7:  # 0-indexed, so 7 = Ashtami
        if not is_shukla:
            festivals.append("Masik Krishna Janmashtami")
        else:
            festivals.append("Masik Durgashtami")

    # =========================================================================
    # 2. LUNAR MONTH + TITHI SPECIFIC FESTIVALS
    # =========================================================================

    # CHAITRA (0) - Hindu New Year month
    if lunar_month == 0:
        if is_shukla and tithi_in_paksha == 0:  # Pratipada
            festivals.append("Ugadi")
            festivals.append("Gudi Padwa")
            festivals.append("Chaitra Navratri Begins")
            festivals.append("Hindu New Year")
        # Ram Navami - Chaitra Shukla Navami
        # Observed when Navami prevails during Madhyahna (noon: ~11 AM - 2 PM)
        if is_shukla and tithi_in_paksha == 8:  # Navami at sunrise
            # Only if Navami lasts until Madhyahna (ends after 11:00)
            if tithi_end_hour is None or tithi_end_hour >= 11:
                festivals.append("Rama Navami")
        elif is_shukla and tithi_in_paksha == 7:  # Ashtami at sunrise
            # Check if Navami starts before Madhyahna and will prevail
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 8:  # Next is Navami
                    # If Ashtami ends before 2 PM, Navami will prevail during Madhyahna
                    if tithi_end_hour is not None and tithi_end_hour < 14:
                        festivals.append("Rama Navami")
        # Hanuman Jayanti - Chaitra Purnima
        # Celebrated when Purnima prevails at sunrise
        # Chaitra Purnima occurs when Sun is in late Meena (330-360°) or early Mesha (0-30°)
        # In years with Adhik Chaitra (two Chaitra months), only celebrate in Nija Chaitra
        # Nija Chaitra has Sun in Mesha (0°-30°), Adhik Chaitra has Sun in Meena (330°-360°)
        # But in normal years (no Adhik), Chaitra Purnima can have Sun in late Meena
        # To handle Adhik years: only add if Sun is in Mesha, OR if Sun is in Meena but past 345°
        # This excludes early Meena (Adhik Chaitra) while including late Meena (normal Chaitra)
        sun_rashi = int(sun_long / 30)
        # For Adhik Chaitra detection: Sun in Mesha (0) is always Nija Chaitra
        # Sun in late Meena (340-360°) is typically Nija in normal years
        # Sun in early-mid Meena (<340°) in a Chaitra month indicates Adhik Chaitra
        # The vernal equinox occurs when Sun is at 0° (Mesha), so:
        # - Sun at 340-360° (late Meena) = ~20 days before equinox = normal Chaitra
        # - Sun at 330-340° (mid Meena) = could be Adhik Chaitra if there's another later
        is_nija_chaitra = sun_rashi == 0  # Sun in Mesha = definitely Nija Chaitra
        # Also accept late Meena (>= 345°) - about 15 days before equinox
        if sun_rashi == 11 and sun_long >= 345:
            is_nija_chaitra = True

        if is_nija_chaitra and is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Hanuman Jayanti")
        # Handle Kshaya Purnima (when Purnima doesn't exist at any sunrise)
        # Kshaya Purnima occurs when Chaturdashi ends early morning (before ~12 PM)
        # and Purnima starts and completes the same day without reaching next sunrise
        elif is_nija_chaitra and is_shukla and tithi_in_paksha == 13:  # Chaturdashi at sunrise
            # Check if Chaturdashi ends early same day - Purnima will occur during day
            if tithi_end_hour is not None and tithi_end_hour < 12:
                # Chaturdashi ends before noon - Purnima occurs during this day
                # This is Kshaya Purnima - observe Hanuman Jayanti today
                festivals.append("Hanuman Jayanti")

    # VAISHAKHA (1)
    if lunar_month == 1:
        # Akshaya Tritiya - Vaishakha Shukla Tritiya
        # Observed when Tritiya prevails during a significant portion of the day
        if is_shukla and tithi_in_paksha == 2:  # Tritiya at sunrise
            # Only if Tritiya lasts for a reasonable time (ends after 9:00 AM)
            if tithi_end_hour is None or tithi_end_hour >= 9:
                festivals.append("Akshaya Tritiya")
        elif is_shukla and tithi_in_paksha == 1:  # Dwitiya at sunrise
            # Check if Tritiya starts before noon and will prevail
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 2:  # Next is Tritiya
                    if tithi_end_hour is not None and tithi_end_hour < 12:
                        festivals.append("Akshaya Tritiya")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Buddha Purnima")
            festivals.append("Vaishakha Purnima")

    # JYESHTHA (2)
    if lunar_month == 2:
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Nirjala Ekadashi")  # Most important Ekadashi
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            # Vat Purnima Vrat - only on Nija (regular) Jyeshtha Purnima, not Adhik
            # For real Jyeshtha Purnima, Sun should be in Mithuna (60°-90°)
            # If Sun is in Vrishabha (30°-60°), it's Adhik Jyeshtha
            sun_rashi = int(sun_long / 30)
            if sun_rashi >= 2:  # Sun in Mithuna (2) or later - not Adhik month
                festivals.append("Vat Purnima Vrat")  # Maharashtra/South India tradition
        if tithi_idx == 29:  # Amavasya
            festivals.append("Vat Savitri Vrat")  # North India tradition (Jyeshtha Amavasya)

    # ASHADHA (3)
    if lunar_month == 3:
        # Jagannath Rath Yatra - Ashadha Shukla Dwitiya
        # Celebrated when Dwitiya prevails during the day
        if is_shukla and tithi_in_paksha == 1:  # Dwitiya at sunrise
            festivals.append("Jagannath Rath Yatra")
        elif is_shukla and tithi_in_paksha == 0:  # Pratipada at sunrise
            # Check if Dwitiya starts during the day AND won't be at sunrise tomorrow
            # This handles "Kshaya Tithi" cases where Dwitiya doesn't exist at sunrise
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 1:  # Next is Dwitiya
                    # If Pratipada ends very early (before ~8 AM), Dwitiya may end before
                    # tomorrow's sunrise, so observe today
                    if tithi_end_hour is not None and tithi_end_hour < 8:
                        festivals.append("Jagannath Rath Yatra")
        # Devshayani Ekadashi is already handled by the general EKADASHI_NAMES lookup
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Guru Purnima")

    # SHRAVANA (4)
    if lunar_month == 4:
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Nag Panchami")
        if is_shukla and tithi_in_paksha == 14:  # Purnima (Shravana Purnima)
            festivals.append("Raksha Bandhan")
            festivals.append("Rakhi")
            festivals.append("Gayatri Jayanti")
            festivals.append("Yajurveda Upakarma")
            festivals.append("Narali Purnima")
            festivals.append("Hayagriva Jayanti")
            festivals.append("Sanskrit Diwas")
            festivals.append("Shravana Purnima Vrat")
        if is_shukla and tithi_in_paksha == 13:  # Chaturdashi (day before Purnima)
            festivals.append("Anvadhan")
        # Janmashtami - Shravana Krishna Ashtami (Amanta) / Bhadrapada Krishna Ashtami (Purnimant)
        # Drik Panchang uses Amanta system, so it falls in Shravana month
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami
            festivals.append("Krishna Janmashtami")
            festivals.append("Janmashtami")

    # BHADRAPADA (5)
    if lunar_month == 5:
        if is_shukla and tithi_in_paksha == 3:  # Shukla Chaturthi
            festivals.append("Ganesh Chaturthi")
        if is_shukla and tithi_in_paksha == 13:  # Shukla Chaturdashi
            festivals.append("Anant Chaturdashi")

    # ASHWIN (6)
    if lunar_month == 6:
        if is_shukla and tithi_in_paksha == 0:  # Pratipada
            festivals.append("Shardiya Navratri Begins")
        if is_shukla and tithi_in_paksha == 7:  # Ashtami
            festivals.append("Durga Ashtami")
            festivals.append("Mahashtami")
        if is_shukla and tithi_in_paksha == 8:  # Navami
            festivals.append("Maha Navami")
        # Dussehra / Vijayadashami - Ashwin Shukla Dashami
        # Observed when Dashami prevails during Aparahna (afternoon)
        if is_shukla and tithi_in_paksha == 9:  # Dashami at sunrise
            # Only if Dashami lasts through the afternoon
            if tithi_end_hour is None or tithi_end_hour >= 12 or tithi_end_hour > 24:
                festivals.append("Dussehra")
                festivals.append("Vijayadashami")
        elif is_shukla and tithi_in_paksha == 8:  # Navami at sunrise
            # Check if Dashami starts before afternoon and prevails
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 9:  # Next is Dashami
                    # If Navami ends before noon, Dashami prevails during Aparahna
                    if tithi_end_hour is not None and tithi_end_hour < 12:
                        festivals.append("Dussehra")
                        festivals.append("Vijayadashami")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Sharad Purnima")

    # ASHWIN (6) - Diwali month in Amanta system
    # Note: In Amanta system (used by Drik Panchang), Diwali falls in Ashwin month
    # In Purnimant system, it falls in Kartik month
    if lunar_month == 6:
        # Karwa Chauth - Ashwin Krishna Chaturthi (Amanta) / Kartik Krishna Chaturthi (Purnimant)
        if not is_shukla and tithi_in_paksha == 3:  # Krishna Chaturthi
            festivals.append("Karwa Chauth")
        # Dhanteras - Krishna Trayodashi
        # Observed when Trayodashi prevails during Pradosh Kaal (evening, ~17:00-20:00)
        if not is_shukla and tithi_in_paksha == 12:  # Trayodashi at sunrise
            # Only if Trayodashi lasts through Pradosh Kaal (ends after 17:00)
            if tithi_end_hour is None or tithi_end_hour >= 17:
                festivals.append("Dhanteras")
                festivals.append("Dhanvantari Jayanti")
        elif not is_shukla and tithi_in_paksha == 11:  # Dwadashi at sunrise
            # Check if Trayodashi starts before Pradosh Kaal (before 17:00)
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 12:  # Next is Trayodashi
                    if tithi_end_hour is not None and tithi_end_hour < 17:
                        festivals.append("Dhanteras")
                        festivals.append("Dhanvantari Jayanti")

        # Naraka Chaturdashi / Kali Chaudas / Chhoti Diwali - Krishna Chaturdashi
        # Observed on the day when Chaturdashi prevails
        # Also known as Kali Chaudas (Kali Puja) and includes Hanuman Puja
        # This is the day BEFORE Diwali (Amavasya)
        if not is_shukla and tithi_in_paksha == 13:  # Chaturdashi at sunrise
            # Narak Chaturdashi is observed when Chaturdashi is present at sunrise
            # Regardless of when it ends (it's a separate day from Diwali)
            festivals.append("Narak Chaturdashi")
            festivals.append("Kali Chaudas")
            festivals.append("Hanuman Puja")
            festivals.append("Chhoti Diwali")

        # Diwali / Lakshmi Puja - Amavasya
        # Observed when Amavasya prevails during Pradosh Kaal (evening)
        if tithi_idx == 29 or (tithi_idx == 30 and tithi_in_paksha == 14):  # Amavasya at sunrise
            # Note: Amavasya can be index 29 or 30 depending on calculation
            # Only if Amavasya lasts through Pradosh Kaal
            if tithi_end_hour is None or tithi_end_hour >= 17:
                festivals.append("Diwali")
                festivals.append("Lakshmi Puja")
        elif not is_shukla and tithi_in_paksha == 13:  # Chaturdashi at sunrise
            # Check if Amavasya starts before Pradosh Kaal
            if next_tithi_idx is not None and (next_tithi_idx == 29 or next_tithi_idx % 15 == 14):
                if tithi_end_hour is not None and tithi_end_hour < 17:
                    festivals.append("Diwali")
                    festivals.append("Lakshmi Puja")
        # Govardhan Puja / Annakut - Kartik Shukla Pratipada (day after Diwali)
        # Observed when Pratipada prevails during the main part of the day
        if is_shukla and tithi_in_paksha == 0:  # Shukla Pratipada
            add_govardhan = True
            if tithi_end_hour is not None:
                # Skip if Pratipada ends very late next day (past noon, > 36 hrs)
                # In this case, it will be added on the second day
                if tithi_end_hour > 36:
                    add_govardhan = False
                # Skip if Pratipada ends very early same morning (before 10 AM)
                # This means we're on the second day of a spanning Pratipada
                elif tithi_end_hour < 10:
                    add_govardhan = False  # Was already added yesterday
                # If Pratipada ends anytime from 10 AM same day to 36 hrs (noon next day),
                # celebrate Govardhan Puja today as Pratipada prevails during the day
            if add_govardhan:
                festivals.append("Govardhan Puja")
                festivals.append("Annakut")
        # Bhai Dooj / Yama Dwitiya - Kartik Shukla Dwitiya
        # Observed when Dwitiya prevails during a significant part of the day
        if is_shukla and tithi_in_paksha == 1:  # Dwitiya at sunrise
            # Add Bhai Dooj if Dwitiya lasts through at least late morning (~12:00 PM)
            if tithi_end_hour is None or tithi_end_hour >= 12 or tithi_end_hour > 24:
                festivals.append("Bhai Dooj")
                festivals.append("Yama Dwitiya")
        elif is_shukla and tithi_in_paksha == 0:  # Pratipada at sunrise
            # Check if Dwitiya starts before Aparahna and prevails
            # But only if Govardhan Puja is NOT being celebrated today
            # (i.e., Pratipada ends very early, before 10 AM)
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 1:  # Next is Dwitiya
                    # Only add Bhai Dooj if Pratipada ends before 10 AM
                    # This ensures Govardhan Puja and Bhai Dooj are on different days
                    if tithi_end_hour is not None and tithi_end_hour < 10:
                        festivals.append("Bhai Dooj")
                        festivals.append("Yama Dwitiya")
        if is_shukla and tithi_in_paksha == 14:  # Purnima (this would be Ashwin Purnima)
            pass  # Ashwin Purnima festivals if any

    # KARTIK (7) - Chhath Puja and Kartik festivals
    if lunar_month == 7:
        if is_shukla and tithi_in_paksha == 5:  # Shukla Shashthi
            festivals.append("Chhath Puja")
            festivals.append("Surya Shashthi")
            festivals.append("Skanda Sashti")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Kartik Purnima")
            festivals.append("Dev Deepawali")

    # MARGASHIRSHA (8)
    if lunar_month == 8:
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Mokshada Ekadashi")
            festivals.append("Gita Jayanti")

    # PAUSHA (9)
    if lunar_month == 9:
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Pausha Purnima")
            festivals.append("Shakambhari Purnima")

    # MAGHA (10) - includes Maha Shivaratri in Amanta system
    if lunar_month == 10:
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Vasant Panchami")
            festivals.append("Saraswati Puja")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Ratha Saptami")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Magha Purnima")
        if tithi_idx == 29:  # Amavasya
            festivals.append("Mauni Amavasya")

        # Maha Shivaratri - Magha Krishna Chaturdashi (Amanta) / Phalguna Krishna Chaturdashi (Purnimant)
        # Observed when Chaturdashi prevails during Nishita Kaal (midnight)
        # Drik Panchang uses Amanta system, so it falls in Magha month
        if not is_shukla and tithi_in_paksha == 13:  # Chaturdashi at sunrise
            # Only if Chaturdashi lasts until midnight (Nishita Kaal)
            if tithi_end_hour is None or tithi_end_hour >= 24:
                festivals.append("Maha Shivaratri")
        elif not is_shukla and tithi_in_paksha == 12:  # Trayodashi at sunrise
            # Check if Chaturdashi starts before midnight and will prevail during Nishita Kaal
            if next_tithi_idx is not None:
                next_in_paksha = next_tithi_idx % 15
                if next_in_paksha == 13:  # Next is Chaturdashi
                    # If Trayodashi ends before midnight, Chaturdashi will prevail at midnight
                    if tithi_end_hour is not None and tithi_end_hour < 24:
                        festivals.append("Maha Shivaratri")

    # PHALGUNA (11) - Holi month
    if lunar_month == 11:
        # Check for Adhik Phalguna - only observe festivals in Nija (regular) Phalguna
        # For Nija Phalguna, Sun should be in Kumbha (10) or later, not Makara (9) or earlier
        sun_rashi = int(sun_long / 30)
        is_nija_phalguna = sun_rashi >= 10  # Sun in Kumbha (10) or Meena (11)

        # Note: Maha Shivaratri is now in MAGHA section (Amanta system)

        # Holi - only in Nija Phalguna
        # If Purnima spans two sunrises, observe Holi on the first day only
        if is_nija_phalguna and is_shukla and tithi_in_paksha == 14:  # Purnima
            add_holi = True
            # Skip if Purnima ends early next morning (24-32 hrs) - means it spans two days
            # In that case, only add on first day (when tithi_end_hour > 24)
            if tithi_end_hour is not None and tithi_end_hour < 10:
                add_holi = False  # This is the second day of spanning Purnima
            if add_holi:
                festivals.append("Holi")
                festivals.append("Holika Dahan")
                festivals.append("Phalguna Purnima")

    # Rangwali Holi / Dhulandi - Day after Phalguna Purnima (Holi)
    # In Amanta system (Drik Panchang): Phalguna Krishna Pratipada
    # In Purnimant system: Chaitra Krishna Pratipada
    if lunar_month == 11 and not is_shukla and tithi_in_paksha == 0:  # Phalguna Krishna Pratipada (Amanta)
        festivals.append("Dhulandi")
        festivals.append("Rangwali Holi")

    # =========================================================================
    # 3. NAKSHATRA-BASED FESTIVALS
    # =========================================================================

    # Rohini Vrat - when Moon is in Rohini nakshatra
    if nakshatra_idx == 3:  # Rohini
        festivals.append("Rohini Vrat")

    # Pushya Nakshatra - auspicious for beginning ventures
    if nakshatra_idx == 7:  # Pushya
        if weekday == 4:  # Thursday
            festivals.append("Guru Pushya Yoga")
        if weekday == 0:  # Sunday
            festivals.append("Ravi Pushya Yoga")

    # =========================================================================
    # 4. SANKRANTI (Solar Ingress) - When Sun enters new Rashi during the day
    # =========================================================================
    # Sankranti occurs on the day when Sun ENTERS a new rashi, not the next day.
    # We check if there's a rashi boundary between sunrise today and sunrise tomorrow.
    # Sun moves ~1 degree per day, so next_sun_long = sun_long + 1.0

    if prev_sun_long is not None:
        # Calculate Sun longitude at end of day (approximately sunrise + 1 degree)
        next_sun_long = (sun_long + 1.0) % 360

        current_rashi = int(sun_long / 30)
        next_rashi = int(next_sun_long / 30)

        # Check if Sun will cross into a new rashi during today
        # This handles the case where Sankranti happens mid-day
        if current_rashi != next_rashi:
            # The Sun will enter next_rashi during today
            target_rashi = next_rashi
            if target_rashi in SANKRANTI_NAMES:
                festivals.append(SANKRANTI_NAMES[target_rashi])

                # Special Sankranti additions
                if target_rashi == 9:  # Makara Sankranti
                    festivals.append("Pongal")
                    festivals.append("Uttarayana Begins")
                    festivals.append("Magh Bihu")
                elif target_rashi == 0:  # Mesha Sankranti
                    festivals.append("Tamil New Year")
                    festivals.append("Vishu")
                    festivals.append("Baisakhi")
                elif target_rashi == 3:  # Karka Sankranti
                    festivals.append("Dakshinayana Begins")

    # =========================================================================
    # 5. WEEKDAY-BASED OBSERVANCES
    # =========================================================================

    # Monday (Somvar) - Shiva worship
    if weekday == 1:
        if lunar_month == 4:  # Shravana
            festivals.append("Shravana Somvar Vrat")
        festivals.append("Somvar Vrat")

    # Tuesday (Mangalvar) - Hanuman worship
    if weekday == 2:
        festivals.append("Mangalvar Vrat")

    # Thursday (Guruvar) - Vishnu/Brihaspati worship
    if weekday == 4:
        festivals.append("Guruvar Vrat")

    # Friday (Shukravar) - Santoshi Mata/Lakshmi worship
    if weekday == 5:
        festivals.append("Shukravar Vrat")

    # Saturday (Shanivar) - Shani worship
    if weekday == 6:
        festivals.append("Shanivar Vrat")

    # =========================================================================
    # 6. ADDITIONAL MONTHLY FESTIVALS
    # =========================================================================
    
    # Saptami (7th tithi) festivals
    if tithi_in_paksha == 6:  # 0-indexed, so 6 = Saptami
        if is_shukla:
            festivals.append("Shukla Saptami")
        
    # Navami (9th tithi) festivals
    if tithi_in_paksha == 8:  # 0-indexed, so 8 = Navami
        if not is_shukla:
            festivals.append("Masik Krishna Navami")
    
    # Dashami (10th tithi) festivals
    if tithi_in_paksha == 9:  # 0-indexed, so 9 = Dashami
        pass  # Major festivals handled in month-specific section
    
    # Dwadashi (12th tithi) festivals
    if tithi_in_paksha == 11:  # 0-indexed, so 11 = Dwadashi
        festivals.append("Dwadashi Vrat")
        if is_shukla:
            festivals.append("Pradosh Dwadashi")
    
    # =========================================================================
    # 7. ADDITIONAL YEARLY FESTIVALS BY MONTH
    # =========================================================================
    
    # CHAITRA (0) - Additional festivals
    if lunar_month == 0:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Gangaur Teej")
            festivals.append("Saubhagya Teej")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Skanda Shashthi")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Chaitra Saptami")
        # Note: Chaitra Purnima and Hanuman Jayanti are handled in the main Purnima section above
        if not is_shukla and tithi_in_paksha == 0:  # Krishna Pratipada
            festivals.append("Chaitra Navratri Ends")
    
    # VAISHAKHA (1) - Additional festivals
    if lunar_month == 1:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Akshaya Tritiya")
            festivals.append("Parashurama Jayanti")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Ganga Saptami")
            festivals.append("Jahnu Saptami")
        if is_shukla and tithi_in_paksha == 9:  # Dashami
            festivals.append("Ganga Dussehra")  # Note: Also celebrated in Jyeshtha
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Mohini Ekadashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Buddha Purnima")
            festivals.append("Vaishakha Purnima")
            festivals.append("Kurma Jayanti")
        if not is_shukla and tithi_in_paksha == 13:  # Chaturdashi
            festivals.append("Narasimha Jayanti")
    
    # JYESHTHA (2) - Additional festivals
    if lunar_month == 2:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Rambha Tritiya")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Aranya Shashthi")
        if is_shukla and tithi_in_paksha == 9:  # Dashami
            festivals.append("Ganga Dussehra")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Nirjala Ekadashi")
            festivals.append("Bhimseni Ekadashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Jyeshtha Purnima")
            festivals.append("Vat Purnima Vrat")
            festivals.append("Vat Savitri Vrat")
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami
            festivals.append("Sheetala Ashtami")
    
    # ASHADHA (3) - Additional festivals
    if lunar_month == 3:
        if is_shukla and tithi_in_paksha == 1:  # Dwitiya
            festivals.append("Jagannath Rath Yatra")
        if is_shukla and tithi_in_paksha == 3:  # Chaturthi
            festivals.append("Vinayaka Chaturthi")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Devshayani Ekadashi")
            festivals.append("Hari Shayani Ekadashi")
            festivals.append("Chaturmas Begins")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Guru Purnima")
            festivals.append("Vyasa Purnima")
            festivals.append("Ashadha Purnima")
        if not is_shukla and tithi_in_paksha == 0:  # Krishna Pratipada
            festivals.append("Jagannath Bahuda Yatra")
    
    # SHRAVANA (4) - Additional festivals
    if lunar_month == 4:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Hariyali Teej")
            festivals.append("Kajari Teej")
        if is_shukla and tithi_in_paksha == 3:  # Chaturthi
            festivals.append("Bahula Chaturthi")
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Nag Panchami")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Lunthana Shashthi")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Putrada Ekadashi")
            festivals.append("Pavitropana Ekadashi")
        if is_shukla and tithi_in_paksha == 11:  # Dwadashi
            festivals.append("Damodar Dwadashi")
        if not is_shukla and tithi_in_paksha == 5:  # Krishna Shashthi
            festivals.append("Hal Shashthi")
        if not is_shukla and tithi_in_paksha == 6:  # Krishna Saptami
            festivals.append("Sheetala Saptami")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Aja Ekadashi")
            festivals.append("Annada Ekadashi")
        if not is_shukla and tithi_in_paksha == 11:  # Krishna Dwadashi
            festivals.append("Gajendra Moksha")
    
    # BHADRAPADA (5) - Additional festivals
    if lunar_month == 5:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Hartalika Teej")
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Rishi Panchami")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Surya Shashthi")
            festivals.append("Lolark Shashthi")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Lalita Saptami")
        if is_shukla and tithi_in_paksha == 7:  # Ashtami
            festivals.append("Radha Ashtami")
        if is_shukla and tithi_in_paksha == 9:  # Dashami
            festivals.append("Ganesh Visarjan (Some regions)")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Parivartini Ekadashi")
            festivals.append("Parsva Ekadashi")
        if is_shukla and tithi_in_paksha == 11:  # Dwadashi
            festivals.append("Vamana Jayanti")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Bhadrapada Purnima")
            festivals.append("Onam (in some regions)")
        if not is_shukla and tithi_in_paksha == 3:  # Krishna Chaturthi
            festivals.append("Kalashtami Begins")
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami
            festivals.append("Kalashtami")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Indira Ekadashi")
    
    # ASHWIN (6) - Additional festivals
    if lunar_month == 6:
        if is_shukla and tithi_in_paksha == 2:  # Tritiya
            festivals.append("Shardiya Navratri (Day 3)")
        if is_shukla and tithi_in_paksha == 3:  # Chaturthi
            festivals.append("Shardiya Navratri (Day 4)")
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Lalita Panchami")
            festivals.append("Shardiya Navratri (Day 5)")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Saraswati Avahan")
            festivals.append("Shardiya Navratri (Day 6)")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Saraswati Puja")
            festivals.append("Shardiya Navratri (Day 7)")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Papankusha Ekadashi")
        if not is_shukla and tithi_in_paksha == 0:  # Krishna Pratipada
            festivals.append("Sharad Navratri Ends")
        # Ahoi Ashtami - Krishna Ashtami of Kartik (Purnimant) / Ashwin (Amanta)
        # Observed when Ashtami prevails during Pradosh Kaal (evening ~17:30-20:00)
        # If Saptami at sunrise but Ashtami starts before evening -> Ahoi Ashtami today
        # If Ashtami at sunrise but ends before evening -> NOT Ahoi Ashtami today
        if not is_shukla and tithi_in_paksha == 6:  # Krishna Saptami at sunrise
            # Check if Ashtami will prevail during Pradosh Kaal
            # Saptami ends = Ashtami starts. If Saptami ends before ~17:30, Ashtami is in evening
            if tithi_end_hour is not None and tithi_end_hour < 17.5:
                # Ashtami starts before Pradosh and continues into evening
                festivals.append("Ahoi Ashtami")
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami at sunrise
            # Check if Ashtami continues into Pradosh Kaal (evening)
            # If Ashtami ends after ~17:30, it prevails during Pradosh
            if tithi_end_hour is None or tithi_end_hour >= 17.5 or tithi_end_hour > 24:
                festivals.append("Ahoi Ashtami")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Rama Ekadashi")
    
    # KARTIK (7) - Additional festivals
    if lunar_month == 7:
        if is_shukla and tithi_in_paksha == 0:  # Pratipada
            festivals.append("Govardhan Puja")
            festivals.append("Annakut")
        if is_shukla and tithi_in_paksha == 1:  # Dwitiya
            festivals.append("Bhai Dooj")
            festivals.append("Yama Dwitiya")
        if is_shukla and tithi_in_paksha == 3:  # Chaturthi
            festivals.append("Karwa Chauth (Some regions)")
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Labh Panchami")
        if is_shukla and tithi_in_paksha == 7:  # Ashtami
            festivals.append("Gopashtami")
            festivals.append("Gau Puja")
        if is_shukla and tithi_in_paksha == 8:  # Navami
            festivals.append("Akshay Navami")
            festivals.append("Amla Navami")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Devuthani Ekadashi")
            festivals.append("Prabodhini Ekadashi")
            festivals.append("Chaturmas Ends")
        if is_shukla and tithi_in_paksha == 11:  # Dwadashi
            festivals.append("Tulsi Vivah")
        if is_shukla and tithi_in_paksha == 13:  # Chaturdashi
            festivals.append("Vaikuntha Chaturdashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Kartik Purnima")
            festivals.append("Dev Deepawali")
            festivals.append("Guru Nanak Jayanti")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Utpanna Ekadashi")
    
    # MARGASHIRSHA (8) - Additional festivals
    if lunar_month == 8:
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Vivah Panchami")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Mokshada Ekadashi")
            festivals.append("Gita Jayanti")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Margashirsha Purnima")
            festivals.append("Dattatreya Jayanti")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Saphala Ekadashi")
    
    # PAUSHA (9) - Additional festivals
    if lunar_month == 9:
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Pausha Putrada Ekadashi")
            festivals.append("Vaikuntha Ekadashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Pausha Purnima")
            festivals.append("Shakambhari Purnima")
        if not is_shukla and tithi_in_paksha == 3:  # Krishna Chaturthi
            festivals.append("Til Chaturthi")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Shattila Ekadashi")
    
    # MAGHA (10) - Additional festivals
    if lunar_month == 10:
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Vasant Panchami")
            festivals.append("Saraswati Puja")
        if is_shukla and tithi_in_paksha == 5:  # Shashthi
            festivals.append("Sitala Shashthi")
        if is_shukla and tithi_in_paksha == 6:  # Saptami
            festivals.append("Ratha Saptami")
            festivals.append("Achala Saptami")
            festivals.append("Surya Jayanti")
        if is_shukla and tithi_in_paksha == 7:  # Ashtami
            festivals.append("Bhishma Ashtami")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Jaya Ekadashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Magha Purnima")
            festivals.append("Maghi Purnima")
        if not is_shukla and tithi_in_paksha == 0:  # Krishna Pratipada
            festivals.append("Kumbha Sankranti")
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami
            festivals.append("Bhairava Ashtami")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Vijaya Ekadashi")
        if not is_shukla and tithi_in_paksha == 13:  # Krishna Chaturdashi
            festivals.append("Maha Shivaratri")
    
    # PHALGUNA (11) - Additional festivals
    if lunar_month == 11:
        if is_shukla and tithi_in_paksha == 4:  # Panchami
            festivals.append("Rang Panchami")
        if is_shukla and tithi_in_paksha == 10:  # Ekadashi
            festivals.append("Amalaki Ekadashi")
        if is_shukla and tithi_in_paksha == 14:  # Purnima
            festivals.append("Phalguna Purnima")
            festivals.append("Holi")
            festivals.append("Holika Dahan")
            festivals.append("Chhoti Holi")
        if not is_shukla and tithi_in_paksha == 0:  # Krishna Pratipada
            festivals.append("Dhulandi")
            festivals.append("Rangwali Holi")
        if not is_shukla and tithi_in_paksha == 7:  # Krishna Ashtami
            festivals.append("Sheetala Ashtami")
        if not is_shukla and tithi_in_paksha == 10:  # Krishna Ekadashi
            festivals.append("Papamochani Ekadashi")
    
    # =========================================================================
    # 8. JAYANTI (Birth Anniversaries)
    # =========================================================================
    
    # Tulsidas Jayanti - Shravana Shukla Saptami
    if lunar_month == 4 and is_shukla and tithi_in_paksha == 6:
        festivals.append("Tulsidas Jayanti")
    
    # Valmiki Jayanti - Ashwin Purnima
    if lunar_month == 6 and is_shukla and tithi_in_paksha == 14:
        festivals.append("Valmiki Jayanti")
    
    # Chaitanya Mahaprabhu Jayanti - Phalguna Purnima
    if lunar_month == 11 and is_shukla and tithi_in_paksha == 14:
        festivals.append("Chaitanya Mahaprabhu Jayanti")
    
    # Shankaracharya Jayanti - Vaishakha Shukla Panchami
    if lunar_month == 1 and is_shukla and tithi_in_paksha == 4:
        festivals.append("Shankaracharya Jayanti")
    
    # Kabir Jayanti - Jyeshtha Purnima
    if lunar_month == 2 and is_shukla and tithi_in_paksha == 14:
        festivals.append("Kabir Jayanti")
    
    # Mahavir Jayanti - Chaitra Shukla Trayodashi
    if lunar_month == 0 and is_shukla and tithi_in_paksha == 12:
        festivals.append("Mahavir Jayanti")
    
    # =========================================================================
    # 9. REGIONAL FESTIVALS
    # =========================================================================
    
    # Onam - Shravana Nakshatra in Bhadrapada (simplified)
    if lunar_month == 5 and nakshatra_idx == 21:  # Shravana nakshatra
        festivals.append("Thiruvonam (Onam)")
    
    # Puthandu (Tamil New Year) - Mesha Sankranti
    # Already covered in Sankranti section
    
    # Ugadi - Already covered in Chaitra Pratipada
    
    # Bihu - Already covered in Mesha Sankranti
    
    # Lohri - Day before Makar Sankranti (handled separately)
    
    # =========================================================================
    # 10. SPECIAL YOGA-BASED FESTIVALS
    # =========================================================================
    
    # Amrit Siddhi Yoga - When Pushya nakshatra falls on Thursday
    if nakshatra_idx == 7 and weekday == 4:  # Pushya on Thursday
        festivals.append("Amrit Siddhi Yoga")
    
    # Sarvartha Siddhi Yoga - handled in main panchang calculation
    
    # Dwipushkar Yoga - When Dwitiya falls on certain days
    if tithi_in_paksha == 1:  # Dwitiya
        if weekday in [0, 1, 2, 3]:  # Sun, Mon, Tue, Wed
            if nakshatra_idx in [4, 7, 12, 21, 23]:  # Mrigashira, Pushya, Hasta, Shravana, Dhanishta
                festivals.append("Dwipushkar Yoga")
    
    # Tripushkar Yoga - When Tritiya falls on certain days
    if tithi_in_paksha == 2:  # Tritiya
        if weekday in [0, 2, 6]:  # Sun, Tue, Sat
            if nakshatra_idx in [2, 7, 9, 18, 25]:  # Krittika, Pushya, Magha, Moola, Uttara Bhadrapada
                festivals.append("Tripushkar Yoga")

    return festivals


# =============================================================================
# BANK HOLIDAYS DATABASE
# =============================================================================

def get_easter_date(year: int) -> Tuple[int, int]:
    """
    Calculate Easter Sunday date using the Anonymous Gregorian algorithm.
    Returns (month, day) tuple.
    """
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return (month, day)


def get_nth_weekday_of_month(year: int, month: int, weekday: int, n: int) -> int:
    """
    Get the nth occurrence of a weekday in a month.
    weekday: 0=Monday, 6=Sunday
    n: 1=first, 2=second, -1=last
    Returns the day of the month.
    """
    import calendar
    if n > 0:
        # First day of month
        first_day = date(year, month, 1)
        # Days until first occurrence of weekday
        days_until = (weekday - first_day.weekday()) % 7
        first_occurrence = 1 + days_until
        # nth occurrence
        return first_occurrence + (n - 1) * 7
    else:
        # Last occurrence
        last_day = calendar.monthrange(year, month)[1]
        last_date = date(year, month, last_day)
        days_since = (last_date.weekday() - weekday) % 7
        return last_day - days_since


def get_bank_holidays(day: int, month: int, year: int, country: str, city: str = None) -> list:
    """
    Get bank holidays for a specific date and country/city.
    
    Supported countries:
    - UK (England, Wales, Scotland, Northern Ireland)
    - US (Federal holidays)
    - India (National and state-specific)
    - Canada
    - Australia
    - Singapore
    - UAE
    - Germany
    - France
    
    Returns list of bank holiday names.
    """
    holidays = []
    country = country.upper()
    city_lower = city.lower() if city else ""
    
    # Determine region from city
    region = None
    if city_lower:
        # UK regions
        if city_lower in ["london", "birmingham", "manchester", "liverpool", "leeds", "bristol", "nottingham", "sheffield", "leicester", "coventry", "brighton", "portsmouth", "southampton", "oxford", "cambridge", "norwich", "exeter", "plymouth"]:
            country = "UK"
            region = "ENGLAND"
        elif city_lower in ["edinburgh", "glasgow", "aberdeen", "dundee", "inverness", "stirling"]:
            country = "UK"
            region = "SCOTLAND"
        elif city_lower in ["cardiff", "swansea", "newport", "bangor"]:
            country = "UK"
            region = "WALES"
        elif city_lower in ["belfast", "derry", "londonderry", "lisburn", "newry"]:
            country = "UK"
            region = "NORTHERN_IRELAND"
        # US cities
        elif city_lower in ["new york", "los angeles", "chicago", "houston", "phoenix", "philadelphia", "san antonio", "san diego", "dallas", "san jose", "austin", "jacksonville", "san francisco", "seattle", "denver", "boston", "washington", "miami", "atlanta"]:
            country = "US"
        # India cities
        elif city_lower in ["mumbai", "delhi", "bangalore", "bengaluru", "hyderabad", "chennai", "kolkata", "pune", "ahmedabad", "jaipur", "lucknow", "kanpur", "nagpur", "indore", "bhopal", "patna", "vadodara", "ghaziabad", "ludhiana", "agra", "varanasi", "new delhi"]:
            country = "IN"
        # Australia cities
        elif city_lower in ["sydney", "melbourne", "brisbane", "perth", "adelaide", "gold coast", "canberra", "hobart", "darwin"]:
            country = "AU"
        # Canada cities
        elif city_lower in ["toronto", "montreal", "vancouver", "calgary", "edmonton", "ottawa", "winnipeg", "quebec city", "hamilton"]:
            country = "CA"
        # Singapore
        elif city_lower == "singapore":
            country = "SG"
        # UAE cities
        elif city_lower in ["dubai", "abu dhabi", "sharjah", "ajman"]:
            country = "AE"
        # Germany cities
        elif city_lower in ["berlin", "munich", "frankfurt", "hamburg", "cologne", "dusseldorf", "stuttgart"]:
            country = "DE"
        # France cities
        elif city_lower in ["paris", "marseille", "lyon", "toulouse", "nice", "nantes", "strasbourg", "bordeaux"]:
            country = "FR"
    
    # =========================================================================
    # UK BANK HOLIDAYS
    # =========================================================================
    if country == "UK":
        # New Year's Day (or substitute)
        if month == 1:
            if day == 1:
                holidays.append("New Year's Day")
            elif day == 2 and date(year, 1, 1).weekday() == 6:  # Jan 1 is Sunday
                holidays.append("New Year's Day (Substitute)")
            elif day == 3 and date(year, 1, 1).weekday() == 5:  # Jan 1 is Saturday
                holidays.append("New Year's Day (Substitute)")
        
        # 2nd January - Scotland only
        if region == "SCOTLAND" and month == 1:
            if day == 2:
                holidays.append("2nd January (Scotland)")
            elif day == 3 and date(year, 1, 2).weekday() == 6:
                holidays.append("2nd January (Substitute)")
            elif day == 4 and date(year, 1, 2).weekday() == 5:
                holidays.append("2nd January (Substitute)")
        
        # St Patrick's Day - Northern Ireland only (March 17)
        if region == "NORTHERN_IRELAND" and month == 3:
            if day == 17:
                holidays.append("St Patrick's Day (NI)")
            elif day == 18 and date(year, 3, 17).weekday() == 6:
                holidays.append("St Patrick's Day (Substitute)")
            elif day == 19 and date(year, 3, 17).weekday() == 5:
                holidays.append("St Patrick's Day (Substitute)")
        
        # Easter (Good Friday and Easter Monday)
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        good_friday = easter_date - timedelta(days=2)
        easter_monday = easter_date + timedelta(days=1)
        
        if month == good_friday.month and day == good_friday.day:
            holidays.append("Good Friday")
        if month == easter_monday.month and day == easter_monday.day:
            holidays.append("Easter Monday")
        
        # Early May Bank Holiday (First Monday of May)
        if month == 5:
            early_may = get_nth_weekday_of_month(year, 5, 0, 1)  # First Monday
            if day == early_may:
                holidays.append("Early May Bank Holiday")
        
        # Spring Bank Holiday (Last Monday of May)
        if month == 5:
            spring_bank = get_nth_weekday_of_month(year, 5, 0, -1)  # Last Monday
            if day == spring_bank:
                holidays.append("Spring Bank Holiday")
        
        # Battle of the Boyne - Northern Ireland only (July 12)
        if region == "NORTHERN_IRELAND" and month == 7:
            if day == 12:
                holidays.append("Battle of the Boyne (NI)")
            elif day == 13 and date(year, 7, 12).weekday() == 6:
                holidays.append("Battle of the Boyne (Substitute)")
        
        # Summer Bank Holiday
        # Scotland: First Monday of August
        # England/Wales/NI: Last Monday of August
        if month == 8:
            if region == "SCOTLAND":
                summer_bank = get_nth_weekday_of_month(year, 8, 0, 1)  # First Monday
            else:
                summer_bank = get_nth_weekday_of_month(year, 8, 0, -1)  # Last Monday
            if day == summer_bank:
                holidays.append("Summer Bank Holiday")
        
        # St Andrew's Day - Scotland only (November 30)
        if region == "SCOTLAND" and month == 11:
            if day == 30:
                holidays.append("St Andrew's Day (Scotland)")
            # If falls on weekend, substitute on following Monday
            elif date(year, 11, 30).weekday() == 5 and day == 2 and month == 12:  # Saturday -> Monday
                holidays.append("St Andrew's Day (Substitute)")
            elif date(year, 11, 30).weekday() == 6 and day == 1 and month == 12:  # Sunday -> Monday
                holidays.append("St Andrew's Day (Substitute)")
        
        # Christmas Day
        if month == 12:
            if day == 25:
                holidays.append("Christmas Day")
            elif day == 27 and date(year, 12, 25).weekday() == 6:  # Christmas on Sunday
                holidays.append("Christmas Day (Substitute)")
            elif day == 27 and date(year, 12, 25).weekday() == 5:  # Christmas on Saturday
                holidays.append("Christmas Day (Substitute)")
        
        # Boxing Day
        if month == 12:
            if day == 26:
                holidays.append("Boxing Day")
            elif day == 28 and date(year, 12, 26).weekday() == 6:  # Boxing Day on Sunday
                holidays.append("Boxing Day (Substitute)")
            elif day == 28 and date(year, 12, 26).weekday() == 5:  # Boxing Day on Saturday
                holidays.append("Boxing Day (Substitute)")
    
    # =========================================================================
    # US FEDERAL HOLIDAYS
    # =========================================================================
    elif country == "US":
        # New Year's Day (January 1)
        if month == 1:
            if day == 1:
                holidays.append("New Year's Day")
            elif day == 2 and date(year, 1, 1).weekday() == 6:
                holidays.append("New Year's Day (Observed)")
        if month == 12 and day == 31 and date(year, 1, 1).weekday() == 5:
            holidays.append("New Year's Day (Observed)")
        
        # Martin Luther King Jr. Day (Third Monday of January)
        if month == 1:
            mlk_day = get_nth_weekday_of_month(year, 1, 0, 3)
            if day == mlk_day:
                holidays.append("Martin Luther King Jr. Day")
        
        # Presidents' Day (Third Monday of February)
        if month == 2:
            presidents_day = get_nth_weekday_of_month(year, 2, 0, 3)
            if day == presidents_day:
                holidays.append("Presidents' Day")
        
        # Memorial Day (Last Monday of May)
        if month == 5:
            memorial_day = get_nth_weekday_of_month(year, 5, 0, -1)
            if day == memorial_day:
                holidays.append("Memorial Day")
        
        # Juneteenth (June 19)
        if month == 6:
            if day == 19:
                holidays.append("Juneteenth")
            elif day == 20 and date(year, 6, 19).weekday() == 6:
                holidays.append("Juneteenth (Observed)")
            elif day == 18 and date(year, 6, 19).weekday() == 5:
                holidays.append("Juneteenth (Observed)")
        
        # Independence Day (July 4)
        if month == 7:
            if day == 4:
                holidays.append("Independence Day")
            elif day == 5 and date(year, 7, 4).weekday() == 6:
                holidays.append("Independence Day (Observed)")
            elif day == 3 and date(year, 7, 4).weekday() == 5:
                holidays.append("Independence Day (Observed)")
        
        # Labor Day (First Monday of September)
        if month == 9:
            labor_day = get_nth_weekday_of_month(year, 9, 0, 1)
            if day == labor_day:
                holidays.append("Labor Day")
        
        # Columbus Day (Second Monday of October)
        if month == 10:
            columbus_day = get_nth_weekday_of_month(year, 10, 0, 2)
            if day == columbus_day:
                holidays.append("Columbus Day")
        
        # Veterans Day (November 11)
        if month == 11:
            if day == 11:
                holidays.append("Veterans Day")
            elif day == 12 and date(year, 11, 11).weekday() == 6:
                holidays.append("Veterans Day (Observed)")
            elif day == 10 and date(year, 11, 11).weekday() == 5:
                holidays.append("Veterans Day (Observed)")
        
        # Thanksgiving Day (Fourth Thursday of November)
        if month == 11:
            thanksgiving = get_nth_weekday_of_month(year, 11, 3, 4)  # 3 = Thursday
            if day == thanksgiving:
                holidays.append("Thanksgiving Day")
        
        # Christmas Day (December 25)
        if month == 12:
            if day == 25:
                holidays.append("Christmas Day")
            elif day == 26 and date(year, 12, 25).weekday() == 6:
                holidays.append("Christmas Day (Observed)")
            elif day == 24 and date(year, 12, 25).weekday() == 5:
                holidays.append("Christmas Day (Observed)")
    
    # =========================================================================
    # INDIA NATIONAL HOLIDAYS
    # =========================================================================
    elif country == "IN":
        # Republic Day (January 26)
        if month == 1 and day == 26:
            holidays.append("Republic Day")
        
        # Independence Day (August 15)
        if month == 8 and day == 15:
            holidays.append("Independence Day")
        
        # Gandhi Jayanti (October 2)
        if month == 10 and day == 2:
            holidays.append("Gandhi Jayanti")
        
        # Note: Diwali, Holi, Eid etc. are already covered in Hindu festivals
        # and are regional bank holidays
    
    # =========================================================================
    # CANADA HOLIDAYS
    # =========================================================================
    elif country == "CA":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("New Year's Day")
        
        # Good Friday
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        good_friday = easter_date - timedelta(days=2)
        if month == good_friday.month and day == good_friday.day:
            holidays.append("Good Friday")
        
        # Victoria Day (Monday before May 25)
        if month == 5:
            # Last Monday on or before May 24
            may24 = date(year, 5, 24)
            days_since_monday = (may24.weekday()) % 7
            victoria_day = 24 - days_since_monday
            if day == victoria_day:
                holidays.append("Victoria Day")
        
        # Canada Day (July 1)
        if month == 7:
            if day == 1:
                holidays.append("Canada Day")
            elif day == 2 and date(year, 7, 1).weekday() == 6:
                holidays.append("Canada Day (Observed)")
        
        # Labour Day (First Monday of September)
        if month == 9:
            labour_day = get_nth_weekday_of_month(year, 9, 0, 1)
            if day == labour_day:
                holidays.append("Labour Day")
        
        # Thanksgiving (Second Monday of October)
        if month == 10:
            thanksgiving = get_nth_weekday_of_month(year, 10, 0, 2)
            if day == thanksgiving:
                holidays.append("Thanksgiving Day")
        
        # Remembrance Day (November 11)
        if month == 11 and day == 11:
            holidays.append("Remembrance Day")
        
        # Christmas Day
        if month == 12 and day == 25:
            holidays.append("Christmas Day")
        
        # Boxing Day
        if month == 12 and day == 26:
            holidays.append("Boxing Day")
    
    # =========================================================================
    # AUSTRALIA HOLIDAYS
    # =========================================================================
    elif country == "AU":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("New Year's Day")
        
        # Australia Day (January 26)
        if month == 1:
            if day == 26:
                holidays.append("Australia Day")
            elif day == 27 and date(year, 1, 26).weekday() == 6:
                holidays.append("Australia Day (Observed)")
            elif day == 28 and date(year, 1, 26).weekday() == 5:
                holidays.append("Australia Day (Observed)")
        
        # Good Friday & Easter Monday
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        good_friday = easter_date - timedelta(days=2)
        easter_saturday = easter_date - timedelta(days=1)
        easter_monday = easter_date + timedelta(days=1)
        
        if month == good_friday.month and day == good_friday.day:
            holidays.append("Good Friday")
        if month == easter_saturday.month and day == easter_saturday.day:
            holidays.append("Easter Saturday")
        if month == easter_monday.month and day == easter_monday.day:
            holidays.append("Easter Monday")
        
        # Anzac Day (April 25)
        if month == 4 and day == 25:
            holidays.append("Anzac Day")
        
        # Queen's Birthday (varies by state, using June second Monday as common)
        if month == 6:
            queens_bday = get_nth_weekday_of_month(year, 6, 0, 2)
            if day == queens_bday:
                holidays.append("Queen's Birthday")
        
        # Christmas Day
        if month == 12 and day == 25:
            holidays.append("Christmas Day")
        
        # Boxing Day
        if month == 12 and day == 26:
            holidays.append("Boxing Day")
    
    # =========================================================================
    # SINGAPORE HOLIDAYS
    # =========================================================================
    elif country == "SG":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("New Year's Day")
        
        # Chinese New Year (variable - approximate)
        # Note: Actual dates depend on lunar calendar
        
        # Good Friday
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        good_friday = easter_date - timedelta(days=2)
        if month == good_friday.month and day == good_friday.day:
            holidays.append("Good Friday")
        
        # Labour Day (May 1)
        if month == 5 and day == 1:
            holidays.append("Labour Day")
        
        # Vesak Day (variable - full moon of May)
        
        # National Day (August 9)
        if month == 8 and day == 9:
            holidays.append("National Day")
        
        # Christmas Day
        if month == 12 and day == 25:
            holidays.append("Christmas Day")
    
    # =========================================================================
    # UAE HOLIDAYS
    # =========================================================================
    elif country == "AE":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("New Year's Day")
        
        # Commemoration Day (November 30)
        if month == 11 and day == 30:
            holidays.append("Commemoration Day")
        
        # National Day (December 2-3)
        if month == 12 and day == 2:
            holidays.append("UAE National Day")
        if month == 12 and day == 3:
            holidays.append("UAE National Day Holiday")
    
    # =========================================================================
    # GERMANY HOLIDAYS
    # =========================================================================
    elif country == "DE":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("Neujahrstag (New Year)")
        
        # Good Friday & Easter Monday
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        good_friday = easter_date - timedelta(days=2)
        easter_monday = easter_date + timedelta(days=1)
        
        if month == good_friday.month and day == good_friday.day:
            holidays.append("Karfreitag (Good Friday)")
        if month == easter_monday.month and day == easter_monday.day:
            holidays.append("Ostermontag (Easter Monday)")
        
        # Labour Day (May 1)
        if month == 5 and day == 1:
            holidays.append("Tag der Arbeit (Labour Day)")
        
        # Ascension Day (39 days after Easter)
        ascension = easter_date + timedelta(days=39)
        if month == ascension.month and day == ascension.day:
            holidays.append("Christi Himmelfahrt (Ascension)")
        
        # Whit Monday (50 days after Easter)
        whit_monday = easter_date + timedelta(days=50)
        if month == whit_monday.month and day == whit_monday.day:
            holidays.append("Pfingstmontag (Whit Monday)")
        
        # German Unity Day (October 3)
        if month == 10 and day == 3:
            holidays.append("Tag der Deutschen Einheit")
        
        # Christmas
        if month == 12 and day == 25:
            holidays.append("1. Weihnachtstag (Christmas Day)")
        if month == 12 and day == 26:
            holidays.append("2. Weihnachtstag (Boxing Day)")
    
    # =========================================================================
    # FRANCE HOLIDAYS
    # =========================================================================
    elif country == "FR":
        # New Year's Day
        if month == 1 and day == 1:
            holidays.append("Jour de l'An (New Year)")
        
        # Easter Monday
        easter_month, easter_day = get_easter_date(year)
        easter_date = date(year, easter_month, easter_day)
        easter_monday = easter_date + timedelta(days=1)
        if month == easter_monday.month and day == easter_monday.day:
            holidays.append("Lundi de Pâques (Easter Monday)")
        
        # Labour Day (May 1)
        if month == 5 and day == 1:
            holidays.append("Fête du Travail (Labour Day)")
        
        # Victory Day (May 8)
        if month == 5 and day == 8:
            holidays.append("Victoire 1945 (Victory Day)")
        
        # Ascension Day
        ascension = easter_date + timedelta(days=39)
        if month == ascension.month and day == ascension.day:
            holidays.append("Ascension")
        
        # Whit Monday
        whit_monday = easter_date + timedelta(days=50)
        if month == whit_monday.month and day == whit_monday.day:
            holidays.append("Lundi de Pentecôte (Whit Monday)")
        
        # Bastille Day (July 14)
        if month == 7 and day == 14:
            holidays.append("Fête Nationale (Bastille Day)")
        
        # Assumption (August 15)
        if month == 8 and day == 15:
            holidays.append("Assomption (Assumption)")
        
        # All Saints' Day (November 1)
        if month == 11 and day == 1:
            holidays.append("Toussaint (All Saints)")
        
        # Armistice Day (November 11)
        if month == 11 and day == 11:
            holidays.append("Armistice (Veterans Day)")
        
        # Christmas
        if month == 12 and day == 25:
            holidays.append("Noël (Christmas)")
    
    return holidays


def get_festivals(day: int, month: int, year: int, panchang_data: dict = None) -> list:
    """
    Get list of festivals for the given date.

    This function uses algorithmic calculation based on Panchang elements
    to determine festivals. Works for any year without hardcoded dates.

    Args:
        day: Day of month (1-31)
        month: Month (1-12)
        year: Year (e.g., 2026)
        panchang_data: Optional dict with tithi, nakshatra, etc.
                      If not provided, returns empty list

    Returns:
        List of festival names for this date
    """
    if panchang_data is None:
        return []

    # Extract required data from panchang
    tithi_data = panchang_data.get('tithi', {})
    tithi_idx = tithi_data.get('index', 0)
    nakshatra_idx = panchang_data.get('nakshatra', {}).get('index', 0)
    paksha = panchang_data.get('paksha', 'Shukla Paksha')
    sun_long = panchang_data.get('astronomical', {}).get('sun_longitude_sidereal', 0)
    moon_long = panchang_data.get('astronomical', {}).get('moon_longitude_sidereal', 0)
    lunar_month_name = panchang_data.get('lunar_month', None)

    # Extract tithi end time for muhurta-based festival detection
    tithi_end_time_str = tithi_data.get('end_time', None)
    tithi_end_hour = None
    if tithi_end_time_str:
        # Parse end time like "11:52 AM" or "04:54 AM, Nov 6" to hour from midnight
        # If end time includes a different date (next day), add 24 hours
        try:
            # Check if the end time is on the next day (contains month name like "Nov", "Dec", etc.)
            is_next_day = any(month in tithi_end_time_str for month in
                            ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                             'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])

            parts = tithi_end_time_str.replace(':', ' ').replace(',', ' ').split()
            hour = int(parts[0])
            minute = int(parts[1]) if len(parts) > 1 else 0
            # Find AM/PM in the parts
            am_pm = 'AM'
            for part in parts:
                if part.upper() in ['AM', 'PM']:
                    am_pm = part.upper()
                    break
            if am_pm == 'PM' and hour != 12:
                hour += 12
            elif am_pm == 'AM' and hour == 12:
                hour = 0
            tithi_end_hour = hour + minute / 60

            # If tithi ends on the next day, add 24 hours
            if is_next_day:
                tithi_end_hour += 24
        except (ValueError, IndexError):
            tithi_end_hour = None

    # Get next tithi index
    next_tithi_name = tithi_data.get('next_tithi', None)
    next_tithi_idx = None
    if next_tithi_name:
        # Simply calculate next_tithi_idx as current tithi_idx + 1
        # Handle wrap-around: after Amavasya (29), comes Pratipada (0)
        next_tithi_idx = (tithi_idx + 1) % 30

    # Get weekday (0=Sunday, 6=Saturday)
    from datetime import date
    d = date(year, month, day)
    weekday = (d.weekday() + 1) % 7  # Convert Monday=0 to Sunday=0

    # Calculate previous day's sun longitude for Sankranti detection
    prev_sun_long = sun_long - 1.0  # Approximate (Sun moves ~1 degree/day)

    return get_festivals_algorithmic(
        tithi_idx, nakshatra_idx, paksha,
        sun_long, moon_long, weekday, prev_sun_long, lunar_month_name,
        tithi_end_hour, next_tithi_idx
    )


def degrees_to_time(degrees: float, daily_motion: float) -> str:
    """
    Convert degrees remaining to approximate time.

    Args:
        degrees: Degrees remaining in the current element
        daily_motion: Average daily motion in degrees

    Returns:
        Time string in HH:MM format
    """
    hours = (degrees / daily_motion) * 24
    h = int(hours)
    m = int((hours - h) * 60)
    return f"{h:02d}:{m:02d}"


# ============================================================================
# MUHURTA CALCULATIONS
# ============================================================================

def calculate_rahukalam(sunrise: float, sunset: float, weekday: int) -> Tuple[float, float]:
    """
    Calculate Rahu Kalam for the day.

    Rahu Kalam is an inauspicious period that varies by weekday.
    Day is divided into 8 equal parts from sunrise to sunset.

    Weekday order for Rahu Kalam:
    Sunday: 8th part, Monday: 2nd, Tuesday: 7th, Wednesday: 5th,
    Thursday: 6th, Friday: 4th, Saturday: 3rd
    """
    rahu_order = [8, 2, 7, 5, 6, 4, 3]  # Sun=0 to Sat=6

    day_duration = sunset - sunrise
    part_duration = day_duration / 8

    part_number = rahu_order[weekday] - 1
    rahu_start = sunrise + part_number * part_duration
    rahu_end = rahu_start + part_duration

    return rahu_start, rahu_end


def calculate_yamaganda(sunrise: float, sunset: float, weekday: int) -> Tuple[float, float]:
    """
    Calculate Yamaganda Kalam for the day.

    Yamaganda order:
    Sunday: 5th part, Monday: 4th, Tuesday: 3rd, Wednesday: 2nd,
    Thursday: 1st, Friday: 7th, Saturday: 6th
    """
    yama_order = [5, 4, 3, 2, 1, 7, 6]

    day_duration = sunset - sunrise
    part_duration = day_duration / 8

    part_number = yama_order[weekday] - 1
    yama_start = sunrise + part_number * part_duration
    yama_end = yama_start + part_duration

    return yama_start, yama_end


def calculate_gulika(sunrise: float, sunset: float, weekday: int) -> Tuple[float, float]:
    """
    Calculate Gulika Kalam for the day.

    Gulika order:
    Sunday: 7th part, Monday: 6th, Tuesday: 5th, Wednesday: 4th,
    Thursday: 3rd, Friday: 2nd, Saturday: 1st
    """
    gulika_order = [7, 6, 5, 4, 3, 2, 1]

    day_duration = sunset - sunrise
    part_duration = day_duration / 8

    part_number = gulika_order[weekday] - 1
    gulika_start = sunrise + part_number * part_duration
    gulika_end = gulika_start + part_duration

    return gulika_start, gulika_end


def calculate_abhijit_muhurta(sunrise: float, sunset: float) -> Tuple[float, float]:
    """
    Calculate Abhijit Muhurta - the most auspicious time of the day.
    It's the 8th muhurta of the day, spanning around local noon.

    Day is divided into 15 muhurtas.
    """
    day_duration = sunset - sunrise
    muhurta_duration = day_duration / 15

    # Abhijit is the 8th muhurta (index 7)
    abhijit_start = sunrise + 7 * muhurta_duration
    abhijit_end = abhijit_start + muhurta_duration

    return abhijit_start, abhijit_end


def calculate_vijaya_muhurta(sunrise: float, sunset: float) -> Tuple[float, float]:
    """
    Calculate Vijaya Muhurta - auspicious time for success in endeavors.

    Vijaya Muhurta is the 11th muhurta of the day (index 10).
    It falls in the afternoon and is considered good for starting journeys
    and important tasks.

    Day is divided into 15 muhurtas.
    """
    day_duration = sunset - sunrise
    muhurta_duration = day_duration / 15

    # Vijaya is the 11th muhurta (index 10)
    vijaya_start = sunrise + 10 * muhurta_duration
    vijaya_end = vijaya_start + muhurta_duration

    return vijaya_start, vijaya_end


def calculate_godhuli_muhurta(sunset: float) -> Tuple[float, float]:
    """
    Calculate Godhuli Muhurta - the auspicious twilight period.

    Godhuli literally means "cow dust" - the time when cows return home
    raising dust, around sunset. It's approximately 24 minutes before
    and 24 minutes after sunset (total ~48 minutes centered on sunset),
    but traditionally defined as 4 ghatis before to 8 ghatis after sunset.

    1 ghati = 24 minutes

    In practice, it's often simplified to around 30 minutes around sunset.
    Drik Panchang shows it as starting ~4 minutes before sunset.
    """
    # Based on Drik Panchang: approximately 04:18 PM to 04:50 PM for sunset at 04:22 PM
    # That's about 4 minutes before sunset to 28 minutes after
    godhuli_start = sunset - 4/60  # 4 minutes before sunset
    godhuli_end = sunset + 28/60    # 28 minutes after sunset

    return godhuli_start, godhuli_end


def calculate_brahma_muhurta(sunrise: float, sunset_prev: float) -> Tuple[float, float]:
    """
    Calculate Brahma Muhurta - the most auspicious pre-dawn time.

    Brahma Muhurta is the 14th muhurta of the night (counting from previous sunset).
    Night is divided into 15 muhurtas from sunset to sunrise.
    Brahma Muhurta is the 14th muhurta (index 13).

    Args:
        sunrise: Current day's sunrise in hours
        sunset_prev: Previous day's sunset in hours (will be negative or use +24 offset)
    """
    # Night from previous sunset to current sunrise
    # sunset_prev should be given as negative hours before midnight or adjusted
    # For simplicity, we calculate night duration and work backwards from sunrise

    # Night duration (from previous sunset to current sunrise)
    # Previous sunset is approximately at the same time as current sunset
    # So we use: night = 24 - day_duration, then divide into 15 muhurtas

    # Brahma Muhurta: 2nd to last muhurta of night (14th out of 15)
    # This means it starts at 13/15 of night and ends at 14/15 of night
    # Or in terms of time before sunrise: 2/15 to 1/15 of night before sunrise

    # Approximate night duration (assuming ~16 hours for winter in London)
    # But better to calculate from sunset_prev
    night_duration = sunrise + (24 - sunset_prev) if sunset_prev > 12 else sunrise - sunset_prev

    muhurta_duration = night_duration / 15

    # Brahma Muhurta is 14th muhurta (2nd from last)
    # Ends 1 muhurta before sunrise, starts 2 muhurtas before sunrise
    brahma_end = sunrise - muhurta_duration      # 1 muhurta before sunrise
    brahma_start = sunrise - 2 * muhurta_duration  # 2 muhurtas before sunrise

    return brahma_start, brahma_end


def calculate_nishita_muhurta(sunset: float, sunrise_next: float) -> Tuple[float, float]:
    """
    Calculate Nishita Muhurta - the midnight muhurta.

    Nishita Muhurta is at true local midnight (the middle of the night).
    Night is from sunset to next day's sunrise.
    Nishita is the 8th muhurta of the night (15 muhurtas in night).

    Args:
        sunset: Sunset time in hours
        sunrise_next: Next day's sunrise in hours (add 24 if needed)
    """
    # Night duration
    night_duration = sunrise_next - sunset
    muhurta_duration = night_duration / 15

    # Nishita is the 8th muhurta of the night (index 7)
    nishita_start = sunset + 7 * muhurta_duration
    nishita_end = nishita_start + muhurta_duration

    return nishita_start, nishita_end


def calculate_madhyahna(sunrise: float, sunset: float) -> float:
    """
    Calculate Madhyahna - the exact midday time (local apparent noon).

    Madhyahna is the midpoint between sunrise and sunset, representing
    the moment when the Sun is at its highest point in the sky.

    Returns a single time value (not a range).
    """
    # Madhyahna is simply the midpoint of the day
    madhyahna = (sunrise + sunset) / 2

    return madhyahna


def calculate_dinamana_ratrimana(sunrise: float, sunset: float) -> Dict:
    """
    Calculate Dinamana (day duration) and Ratrimana (night duration).

    Returns duration in hours, minutes, seconds and also in ghatikas/palas.
    1 Ghatika (Ghati) = 24 minutes
    1 Pala = 24 seconds
    """
    day_duration_hours = sunset - sunrise
    night_duration_hours = 24 - day_duration_hours

    # Convert to hours, minutes, seconds
    def hours_to_hms(h):
        hours = int(h)
        minutes = int((h - hours) * 60)
        seconds = int(((h - hours) * 60 - minutes) * 60)
        return hours, minutes, seconds

    # Convert to Ghatikas and Palas
    # 1 day = 60 Ghatikas, 1 Ghatika = 24 minutes = 60 Palas
    def hours_to_ghatika_pala(h):
        total_ghatikas = h * 2.5  # 1 hour = 2.5 ghatikas
        ghatikas = int(total_ghatikas)
        palas = int((total_ghatikas - ghatikas) * 60)
        return ghatikas, palas

    day_h, day_m, day_s = hours_to_hms(day_duration_hours)
    night_h, night_m, night_s = hours_to_hms(night_duration_hours)
    day_gh, day_pa = hours_to_ghatika_pala(day_duration_hours)
    night_gh, night_pa = hours_to_ghatika_pala(night_duration_hours)

    return {
        "dinamana": {
            "hours": day_h,
            "minutes": day_m,
            "seconds": day_s,
            "formatted": f"{day_h:02d}:{day_m:02d}:{day_s:02d}",
            "ghatikas": day_gh,
            "palas": day_pa
        },
        "ratrimana": {
            "hours": night_h,
            "minutes": night_m,
            "seconds": night_s,
            "formatted": f"{night_h:02d}:{night_m:02d}:{night_s:02d}",
            "ghatikas": night_gh,
            "palas": night_pa
        }
    }


def get_vedic_ritu(month: int, day: int) -> Dict:
    """
    Calculate Vedic Ritu (Season) based on solar month.

    Hindu calendar has 6 Ritus (seasons):
    1. Vasanta (Spring) - Chaitra-Vaishakha (Mid-March to Mid-May)
    2. Grishma (Summer) - Jyeshtha-Ashadha (Mid-May to Mid-July)
    3. Varsha (Monsoon) - Shravana-Bhadrapada (Mid-July to Mid-September)
    4. Sharad (Autumn) - Ashwin-Kartik (Mid-September to Mid-November)
    5. Hemant (Prewinter) - Margashirsha-Pausha (Mid-November to Mid-January)
    6. Shishir (Winter) - Magha-Phalguna (Mid-January to Mid-March)

    Based on solar position - when Sun enters particular rashis.
    """
    # Approximate mapping based on Gregorian dates
    # Each ritu is approximately 2 months
    ritu_data = [
        # (start_month, start_day, end_month, end_day, name, sanskrit)
        (1, 14, 3, 14, "Shishir", "शिशिर", "Winter"),
        (3, 15, 5, 14, "Vasanta", "वसन्त", "Spring"),
        (5, 15, 7, 15, "Grishma", "ग्रीष्म", "Summer"),
        (7, 16, 9, 16, "Varsha", "वर्षा", "Monsoon"),
        (9, 17, 11, 15, "Sharad", "शरद्", "Autumn"),
        (11, 16, 1, 13, "Hemant", "हेमन्त", "Prewinter")
    ]

    for start_m, start_d, end_m, end_d, name, sanskrit, english in ritu_data:
        if start_m <= end_m:
            # Same year range
            if (month > start_m or (month == start_m and day >= start_d)) and \
               (month < end_m or (month == end_m and day <= end_d)):
                return {"name": name, "sanskrit": sanskrit, "english": english}
        else:
            # Crosses year boundary (Hemant: Nov 16 to Jan 13)
            if (month > start_m or (month == start_m and day >= start_d)) or \
               (month < end_m or (month == end_m and day <= end_d)):
                return {"name": name, "sanskrit": sanskrit, "english": english}

    # Default to Hemant if no match found (shouldn't happen)
    return {"name": "Hemant", "sanskrit": "हेमन्त", "english": "Prewinter"}


def get_disha_shool(weekday_idx: int) -> Dict:
    """
    Calculate Disha Shool (Inauspicious Direction) based on weekday.

    Disha Shool indicates the direction that should be avoided for travel
    on a particular day of the week.

    Args:
        weekday_idx: 0=Sunday, 1=Monday, ..., 6=Saturday
    """
    # Weekday to Disha Shool mapping
    # Format: (direction_english, direction_sanskrit, remedial_direction)
    disha_shool_map = {
        0: ("West", "पश्चिम", "Paschim"),      # Sunday - West
        1: ("East", "पूर्व", "Purva"),          # Monday - East
        2: ("North", "उत्तर", "Uttar"),        # Tuesday - North
        3: ("North", "उत्तर", "Uttar"),        # Wednesday - North
        4: ("South", "दक्षिण", "Dakshin"),      # Thursday - South
        5: ("West", "पश्चिम", "Paschim"),      # Friday - West
        6: ("East", "पूर्व", "Purva")          # Saturday - East
    }

    direction, sanskrit, hindi = disha_shool_map[weekday_idx]

    return {
        "direction": direction,
        "sanskrit": sanskrit,
        "hindi": hindi
    }


def get_chandra_vasa(moon_rashi_idx: int, moon_sid: float, moon_daily_motion: float, sunrise: float) -> Dict:
    """
    Calculate Chandra Vasa (Moon's dwelling direction) with timing.

    Chandra Vasa indicates the direction where Moon resides based on
    the Moon's current rashi (zodiac sign). When Moon changes rashi during
    the day, we show both directions with timing.

    Args:
        moon_rashi_idx: 0=Mesha, 1=Vrishabha, ..., 11=Meena
        moon_sid: Moon's sidereal longitude at sunrise
        moon_daily_motion: Moon's daily motion in degrees
        sunrise: Sunrise time in hours
    """
    # Rashi to direction mapping (based on rashi element and nature)
    # East: Mesha, Simha, Dhanu (Fire signs)
    # South: Vrishabha, Kanya, Makara (Earth signs)
    # West: Mithuna, Tula, Kumbha (Air signs)
    # North: Karka, Vrishchika, Meena (Water signs)

    rashi_direction_map = {
        0: "East",     # Mesha (Aries) - Fire
        1: "South",    # Vrishabha (Taurus) - Earth
        2: "West",     # Mithuna (Gemini) - Air
        3: "North",    # Karka (Cancer) - Water
        4: "East",     # Simha (Leo) - Fire
        5: "South",    # Kanya (Virgo) - Earth
        6: "West",     # Tula (Libra) - Air
        7: "North",    # Vrishchika (Scorpio) - Water
        8: "East",     # Dhanu (Sagittarius) - Fire
        9: "South",    # Makara (Capricorn) - Earth
        10: "West",    # Kumbha (Aquarius) - Air
        11: "North"    # Meena (Pisces) - Water
    }

    current_direction = rashi_direction_map[moon_rashi_idx]

    # Calculate when Moon will change rashi (if within 24 hours)
    # Each rashi is 30 degrees
    rashi_start = moon_rashi_idx * 30
    rashi_end = rashi_start + 30
    degrees_remaining = rashi_end - moon_sid

    # Handle wraparound
    if degrees_remaining < 0:
        degrees_remaining += 360
    if degrees_remaining > 30:
        degrees_remaining = moon_sid % 30
        degrees_remaining = 30 - degrees_remaining

    # Time until rashi change (in hours from sunrise)
    hours_until_change = (degrees_remaining / moon_daily_motion) * 24

    # If rashi changes within 24 hours, calculate next direction
    if hours_until_change < 24:
        next_rashi_idx = (moon_rashi_idx + 1) % 12
        next_direction = rashi_direction_map[next_rashi_idx]
        change_time = sunrise + hours_until_change

        return {
            "direction": current_direction,
            "end_time": change_time,
            "next_direction": next_direction,
            "changes": True
        }
    else:
        return {
            "direction": current_direction,
            "end_time": None,
            "next_direction": None,
            "changes": False
        }


def get_rahu_vasa(weekday_idx: int) -> Dict:
    """
    Calculate Rahu Vasa (Rahu's dwelling direction).

    Rahu Vasa indicates the direction where Rahu resides on a given weekday.
    This direction should be avoided for travel/important activities.

    The mapping is verified against Drik Panchang (Feb 2026):
    - Saturday (6): East (Feb 21, 2026)
    - Sunday (0): North (Feb 22, 2026)
    - Monday (1): North-West (Feb 23, 2026)
    - Tuesday (2): West (Feb 24, 2026)
    - Wednesday (3): South-West (Feb 25, 2026)
    - Thursday (4): South (Feb 26, 2026)
    - Friday (5): South-East (Feb 20, 2026)

    Args:
        weekday_idx: 0=Sunday, 1=Monday, ..., 6=Saturday
    """
    # Weekday to Rahu Vasa mapping (verified against Drik Panchang)
    rahu_vasa_map = {
        0: "North",        # Sunday (रविवार) - verified Feb 22, 2026
        1: "North-West",   # Monday (सोमवार) - verified Feb 23, 2026
        2: "West",         # Tuesday (मंगलवार) - verified Feb 24, 2026
        3: "South-West",   # Wednesday (बुधवार) - verified Feb 25, 2026
        4: "South",        # Thursday (गुरुवार) - verified Feb 26, 2026
        5: "South-East",   # Friday (शुक्रवार) - verified Feb 20, 2026
        6: "East"          # Saturday (शनिवार) - verified Feb 21, 2026
    }

    return {"direction": rahu_vasa_map[weekday_idx]}


def calculate_sarvartha_siddhi_yoga(weekday_idx: int, nakshatra_idx: int, nakshatra_end_time: float, 
                                     sunrise: float) -> Optional[Dict]:
    """
    Calculate Sarvartha Siddhi Yoga - an extremely auspicious combination.
    
    Sarvartha Siddhi Yoga occurs when specific Nakshatras fall on specific weekdays.
    It's considered highly favorable for starting new ventures, important tasks, etc.
    
    The combination is:
    - Sunday: Pushya, Hasta, Ashwini, Moola, Shravan, Uttarashadha
    - Monday: Rohini, Mrigashira, Pushya, Anuradha, Shravan
    - Tuesday: Ashwini, Uttara Bhadrapada, Krittika, Anuradha
    - Wednesday: Rohini, Anuradha, Hasta, Krittika, Mrigashira
    - Thursday: Revati, Anuradha, Ashwini, Punarvasu, Pushya
    - Friday: Revati, Anuradha, Ashwini, Punarvasu, Shravan
    - Saturday: Rohini, Swati, Shravan
    
    Args:
        weekday_idx: 0=Sunday, 1=Monday, ..., 6=Saturday
        nakshatra_idx: Current nakshatra index (0-26)
        nakshatra_end_time: When current nakshatra ends (hours from midnight)
        sunrise: Sunrise time (hours)
    
    Returns:
        Dict with start/end times if Sarvartha Siddhi Yoga is active, None otherwise
    """
    # Nakshatra indices: 0=Ashwini, 1=Bharani, 2=Krittika, 3=Rohini, 4=Mrigashira,
    # 5=Ardra, 6=Punarvasu, 7=Pushya, 8=Ashlesha, 9=Magha, 10=Purva Phalguni,
    # 11=Uttara Phalguni, 12=Hasta, 13=Chitra, 14=Swati, 15=Vishakha, 16=Anuradha,
    # 17=Jyeshtha, 18=Moola, 19=Purva Ashadha, 20=Uttara Ashadha, 21=Shravana,
    # 22=Dhanishta, 23=Shatabhisha, 24=Purva Bhadrapada, 25=Uttara Bhadrapada, 26=Revati
    
    sarvartha_combinations = {
        0: [7, 12, 0, 18, 21, 20],           # Sunday: Pushya(7), Hasta(12), Ashwini(0), Moola(18), Shravana(21), Uttarashadha(20)
        1: [3, 4, 7, 16, 21],                 # Monday: Rohini(3), Mrigashira(4), Pushya(7), Anuradha(16), Shravana(21)
        2: [0, 25, 2, 16],                    # Tuesday: Ashwini(0), Uttara Bhadrapada(25), Krittika(2), Anuradha(16)
        3: [3, 16, 12, 2, 4],                 # Wednesday: Rohini(3), Anuradha(16), Hasta(12), Krittika(2), Mrigashira(4)
        4: [26, 16, 0, 6, 7],                 # Thursday: Revati(26), Anuradha(16), Ashwini(0), Punarvasu(6), Pushya(7)
        5: [26, 16, 0, 6, 21],                # Friday: Revati(26), Anuradha(16), Ashwini(0), Punarvasu(6), Shravana(21)
        6: [3, 14, 21]                        # Saturday: Rohini(3), Swati(14), Shravana(21)
    }
    
    eligible_nakshatras = sarvartha_combinations.get(weekday_idx, [])
    
    if nakshatra_idx in eligible_nakshatras:
        # Sarvartha Siddhi Yoga is active
        # Start: From sunrise (or nakshatra start if after sunrise)
        # End: When nakshatra ends
        return {
            "active": True,
            "start": sunrise,  # Sarvartha Siddhi starts at sunrise
            "end": nakshatra_end_time,
            "nakshatra": NAKSHATRA_NAMES[nakshatra_idx]
        }
    
    return None


def get_hindu_date(tithi_idx: int, paksha: str, month_name: str) -> str:
    """
    Get the Hindu calendar date in format like "21 Magha" (matching Drik Panchang header).

    Drik Panchang uses Amanta system for display:
    - Day numbering: Shukla 1-15, Krishna 16-30
    - Month: Amanta system (Krishna Paksha belongs to SAME month as preceding Shukla)

    So the display format is:
    - Shukla Pratipada = day 1
    - Purnima = day 15
    - Krishna Pratipada = day 16
    - Amavasya = day 30

    Args:
        tithi_idx: 0-29 (0=Shukla Pratipada, 14=Purnima, 15=Krishna Pratipada, 29=Amavasya)
        paksha: "Shukla Paksha" or "Krishna Paksha"
        month_name: Hindu month name (Amanta system - already adjusted for Krishna Paksha)
    """
    # Day number: 1-15 for Shukla, 16-30 for Krishna
    hindu_day = tithi_idx + 1

    return f"{hindu_day}, {month_name}"


def calculate_kaliyuga(year: int, month: int, day: int) -> Dict:
    """
    Calculate Kaliyuga year and elapsed time.

    Kaliyuga started on February 18, 3102 BCE (Julian calendar).
    This is the 4th and current age in the Hindu cosmic cycle.

    Kali Yuga duration: 432,000 years
    Started: 3102 BCE

    Kaliyuga year changes on Hindu New Year (Chaitra Shukla Pratipada),
    which typically falls in March-April.
    
    Formula: Kaliyuga Year = Gregorian Year + 3101 (after Hindu New Year)
                           = Gregorian Year + 3100 (before Hindu New Year)
    """
    # Kaliyuga epoch: 3102 BCE February 18 (Julian)
    # In astronomical year numbering: -3101 (year 0 exists)

    # Base calculation
    kali_year = year + 3101

    # Hindu New Year (Chaitra Shukla Pratipada) typically falls between March 14 - April 14
    # We need to check if we're before or after Hindu New Year
    # 
    # Approximate Hindu New Year dates:
    # 2024: April 9
    # 2025: March 30
    # 2026: March 19
    # 2027: April 7
    # 2028: March 27
    #
    # A more accurate approach: Hindu New Year is when Sun is in Pisces (Meena)
    # and it's Shukla Pratipada after the Phalguna Amavasya
    #
    # Simplified rule: Use March 22 as approximate cutoff (average date)
    # Before March 22 -> previous Kaliyuga year
    # After March 22 -> current Kaliyuga year
    
    # Even simpler: Calculate based on the month
    # January, February -> definitely before Hindu New Year -> subtract 1
    # April onwards -> definitely after Hindu New Year -> no subtraction
    # March -> depends on exact date (use 22nd as cutoff)
    
    if month < 3:  # January or February
        kali_year -= 1
    elif month == 3 and day < 22:  # March before 22nd
        kali_year -= 1
    # April onwards: no subtraction needed

    return {
        "year": kali_year,
        "samvat_name": "Kaliyuga Samvat"
    }


def gregorian_to_julian_calendar(year: int, month: int, day: int) -> str:
    """
    Convert Gregorian date to Julian Calendar date.

    The Julian Calendar differs from Gregorian by a number of days
    that increases over centuries. Gregorian is ahead of Julian.

    For years 1900-2099: difference = 13 days
    For years 2100-2199: difference = 14 days
    """
    from datetime import date, timedelta

    # Calculate the difference between Gregorian and Julian calendars
    # General formula: century = year // 100
    # diff = century - century // 4 - 2
    century = year // 100
    diff = century - century // 4 - 2  # Days that Gregorian is ahead of Julian

    # Subtract the difference to get Julian date
    gregorian_date = date(year, month, day)
    julian_date = gregorian_date - timedelta(days=diff)

    # Format as "Month Day, Year CE"
    month_names = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]

    return f"{month_names[julian_date.month - 1]} {julian_date.day}, {julian_date.year} CE"


def hours_to_time_str(hours: float) -> str:
    """Convert decimal hours to HH:MM AM/PM format"""
    if hours < 0:
        hours += 24
    if hours >= 24:
        hours -= 24

    h = int(hours)
    m = int((hours - h) * 60)

    period = "AM" if h < 12 else "PM"
    h_12 = h % 12
    if h_12 == 0:
        h_12 = 12

    return f"{h_12:02d}:{m:02d} {period}"


# ============================================================================
# MAIN PANCHANG FUNCTION
# ============================================================================

def get_panchang(date_str: str, city: str, lat: float, lon: float, timezone_offset: float) -> Dict:
    """
    Calculate complete Panchang for a given date and location.

    Args:
        date_str: Date in DD/MM/YYYY format
        city: City name
        lat: Latitude
        lon: Longitude
        timezone_offset: Hours ahead of UTC

    Returns:
        Dictionary containing all Panchang elements
    """
    # Parse date
    day, month, year = map(int, date_str.split('/'))

    # Calculate Julian Day at midnight local time
    # We need JD at 0h UT, then adjust for local timezone
    jd_midnight_ut = julian_day(year, month, day)
    # Local midnight in UT terms
    jd_midnight = jd_midnight_ut - timezone_offset / 24

    # Calculate sunrise and sunset
    sunrise, sunset = calculate_sunrise_sunset(jd_midnight, lat, lon, timezone_offset)

    if sunrise is None:
        return {"error": "Cannot calculate for this location (polar regions)"}

    # Calculate moonrise and moonset (pass sunrise hour for Drik Panchang convention)
    moonrise, moonset, moonrise_next_day, moonset_next_day = calculate_moonrise_moonset(
        jd_midnight, lat, lon, timezone_offset, day, month, sunrise
    )

    # Calculate JD at sunrise for Panchang calculations
    jd_sunrise = jd_midnight + sunrise / 24

    # Get planetary positions at sunrise
    sun_sid = get_sun_sidereal(jd_sunrise)
    moon_sid = get_moon_sidereal(jd_sunrise)

    # Calculate Panchang elements
    tithi_idx, tithi_remaining = calculate_tithi(sun_sid, moon_sid)
    nakshatra_idx, nakshatra_remaining = calculate_nakshatra(moon_sid)
    yoga_idx, yoga_remaining = calculate_yoga(sun_sid, moon_sid)
    karana_idx, karana_name = calculate_karana(tithi_idx, tithi_remaining)
    paksha = calculate_paksha(tithi_idx)

    # Calculate Rashi
    sun_rashi_idx, sun_rashi = calculate_rashi(sun_sid)
    moon_rashi_idx, moon_rashi = calculate_rashi(moon_sid)
    
    # Calculate Jupiter (Guru) sign
    ayanamsa = get_ayanamsa(jd_sunrise)
    jupiter_sid = normalize_degrees(jupiter_longitude(jd_sunrise) - ayanamsa)
    jupiter_rashi_idx, jupiter_rashi = calculate_rashi(jupiter_sid)

    # Get weekday based on local date (not JD which is in UT)
    # Using JD at local midnight + 0.5 to get correct day
    weekday_idx = int(jd_midnight_ut + 1.5) % 7  # 0 = Sunday

    # Calculate Vikram Samvat (pass tithi_idx for Purnimant month calculation)
    vikram_samvat = calculate_vikram_samvat(year, month, sun_sid, tithi_idx)

    # Calculate Shaka Samvat (pass lunar month index and tithi for accurate year transition)
    lunar_month_idx = vikram_samvat.get('month_index', 1) - 1  # Convert 1-based to 0-based
    shaka_samvat = calculate_shaka_samvat(year, month, lunar_month_idx, tithi_idx)

    # Calculate Surya (Sun's) Nakshatra
    surya_nakshatra_idx, surya_nakshatra = calculate_surya_nakshatra(sun_sid)

    # Calculate muhurtas
    rahu_start, rahu_end = calculate_rahukalam(sunrise, sunset, weekday_idx)
    yama_start, yama_end = calculate_yamaganda(sunrise, sunset, weekday_idx)
    gulika_start, gulika_end = calculate_gulika(sunrise, sunset, weekday_idx)
    abhijit_start, abhijit_end = calculate_abhijit_muhurta(sunrise, sunset)
    vijaya_start, vijaya_end = calculate_vijaya_muhurta(sunrise, sunset)
    godhuli_start, godhuli_end = calculate_godhuli_muhurta(sunset)

    # Check if Abhijit Muhurta overlaps with Rahu Kalam
    # If any part of Abhijit falls within Rahu Kalam, it's considered not available
    abhijit_available = True
    if rahu_start is not None and rahu_end is not None:
        # Check for overlap: Abhijit overlaps Rahu if NOT (abhijit ends before rahu starts OR abhijit starts after rahu ends)
        if not (abhijit_end <= rahu_start or abhijit_start >= rahu_end):
            abhijit_available = False

    # Use precise bisection method to find exact end times
    # This is more accurate than linear interpolation with average daily motion
    jd_nakshatra_end = find_nakshatra_end_time(jd_sunrise, nakshatra_idx)
    jd_tithi_end = find_tithi_end_time(jd_sunrise, tithi_idx)
    jd_yoga_end = find_yoga_end_time(jd_sunrise, yoga_idx)

    # Convert JD end times to local clock time (hours from midnight)
    nakshatra_end_time = (jd_nakshatra_end - jd_midnight) * 24
    tithi_end_time = (jd_tithi_end - jd_midnight) * 24
    yoga_end_time = (jd_yoga_end - jd_midnight) * 24

    # Also calculate moon and sun daily motion for other calculations (like Amrit Kalam)
    moon_day_after = get_moon_sidereal(jd_sunrise + 1)
    moon_day_before = get_moon_sidereal(jd_sunrise)
    sun_day_after = get_sun_sidereal(jd_sunrise + 1)
    sun_day_before = get_sun_sidereal(jd_sunrise)
    if moon_day_after < moon_day_before - 180:
        moon_day_after += 360
    if sun_day_after < sun_day_before - 180:
        sun_day_after += 360
    moon_daily_motion = moon_day_after - moon_day_before
    sun_daily_motion = sun_day_after - sun_day_before

    # Calculate nakshatra start time (needed for Amrit Kalam)
    # Nakshatra span is 13.333 degrees, find how much has elapsed
    nakshatra_span = 360 / 27
    nakshatra_elapsed_degrees = nakshatra_span - nakshatra_remaining
    # Time since nakshatra started (hours before sunrise)
    nakshatra_elapsed_hours = (nakshatra_elapsed_degrees / moon_daily_motion) * 24
    nakshatra_start_time = sunrise - nakshatra_elapsed_hours

    # Calculate Amrit Kalam
    # Drik Panchang convention: Show the Amrit Kalam that falls within the panchang day
    # (from current sunrise to next sunrise). If the current nakshatra's Amrit Kalam
    # falls before sunrise (i.e., was in the previous panchang day), use the next nakshatra.

    # First, try with current nakshatra
    amrit_nakshatra_idx = nakshatra_idx
    amrit_nakshatra_start = nakshatra_start_time
    amrit_nakshatra_end = nakshatra_end_time

    # Calculate Amrit Kalam for current nakshatra
    amrit_start, amrit_end, amrit_start_next_day, amrit_end_next_day = calculate_amrit_kalam(
        amrit_nakshatra_idx, amrit_nakshatra_start, amrit_nakshatra_end, sunrise, sunset)

    # Check if Amrit Kalam falls before sunrise (belongs to previous panchang day)
    # If start_next_day is False and amrit_start < sunrise, it means the time is before sunrise
    # We need to use next nakshatra instead
    if not amrit_start_next_day and amrit_start < sunrise:
        # Current nakshatra's Amrit Kalam is before sunrise - use next nakshatra
        amrit_nakshatra_idx = (nakshatra_idx + 1) % 27
        amrit_nakshatra_start = nakshatra_end_time
        # Calculate next nakshatra end time
        nakshatra_duration_hours = (nakshatra_span / moon_daily_motion) * 24
        amrit_nakshatra_end = amrit_nakshatra_start + nakshatra_duration_hours

        # Recalculate Amrit Kalam for next nakshatra
        amrit_start, amrit_end, amrit_start_next_day, amrit_end_next_day = calculate_amrit_kalam(
            amrit_nakshatra_idx, amrit_nakshatra_start, amrit_nakshatra_end, sunrise, sunset)

    # Get next tithi and nakshatra names
    next_tithi_idx = (tithi_idx + 1) % 30
    next_nakshatra_idx = (nakshatra_idx + 1) % 27
    next_yoga_idx = (yoga_idx + 1) % 27

    # Calculate tithi rate for karana calculations
    tithi_rate = moon_daily_motion - sun_daily_motion

    # Calculate two karanas with end times
    karana_data = calculate_two_karanas(tithi_idx, tithi_remaining, tithi_rate, sunrise)

    # Calculate Bhadra (Vishti Karana) timing
    # Pass tithi_end_time and tithi_rate for more accurate third karana calculation
    bhadra = calculate_bhadra(karana_data, sunrise, tithi_end_time, tithi_rate)

    # Calculate Ganda Moola timing
    ganda_moola = calculate_ganda_moola(nakshatra_idx, nakshatra_end_time, sunrise)

    # Calculate Sarvartha Siddhi Yoga
    sarvartha_siddhi = calculate_sarvartha_siddhi_yoga(weekday_idx, nakshatra_idx, nakshatra_end_time, sunrise)
    
    # Also check if next nakshatra creates Sarvartha Siddhi Yoga after current nakshatra ends
    next_nakshatra_idx = (nakshatra_idx + 1) % 27
    sarvartha_siddhi_next = calculate_sarvartha_siddhi_yoga(weekday_idx, next_nakshatra_idx, nakshatra_end_time + 24, nakshatra_end_time)

    # Calculate new Panchang elements
    # Brahma Muhurta (pre-dawn auspicious time)
    # Need previous day's sunset - approximate as same as current day's sunset
    brahma_start, brahma_end = calculate_brahma_muhurta(sunrise, sunset)

    # Nishita Muhurta (midnight muhurta) - need next day's sunrise
    # Approximate next day's sunrise as similar to today's
    sunrise_next = sunrise + 24
    nishita_start, nishita_end = calculate_nishita_muhurta(sunset, sunrise_next)

    # Madhyahna (midday time - single value, not a range)
    madhyahna = calculate_madhyahna(sunrise, sunset)

    # Dinamana and Ratrimana (day/night duration)
    dinamana_ratrimana = calculate_dinamana_ratrimana(sunrise, sunset)

    # Vedic Ritu (Season)
    vedic_ritu = get_vedic_ritu(month, day)

    # Disha Shool (inauspicious direction)
    disha_shool = get_disha_shool(weekday_idx)

    # Chandra Vasa (Moon's dwelling direction) - with timing
    chandra_vasa = get_chandra_vasa(moon_rashi_idx, moon_sid, moon_daily_motion, sunrise)

    # Rahu Vasa (Rahu's dwelling direction)
    rahu_vasa = get_rahu_vasa(weekday_idx)

    # Kaliyuga year
    kaliyuga = calculate_kaliyuga(year, month, day)

    # Julian Date (Julian Calendar date)
    julian_date_str = gregorian_to_julian_calendar(year, month, day)

    # Helper function for end time display
    def format_end_time(end_time_hours: float, base_day: int = day, base_month: int = month) -> str:
        """Format end time, handling next day with date"""
        if end_time_hours >= 24:
            # Calculate next day's date
            from datetime import date, timedelta
            base_date = date(year, base_month, base_day)
            next_date = base_date + timedelta(days=1)
            month_abbr = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            return f"{hours_to_time_str(end_time_hours - 24)}, {month_abbr[next_date.month - 1]} {next_date.day}"
        return hours_to_time_str(end_time_hours)

    # Helper function for moonrise/moonset with next day indication
    def format_moon_time(time_hours: Optional[float], is_next_day: bool) -> str:
        """Format moonrise/moonset time with date if next day"""
        if time_hours is None:
            return "N/A"
        from datetime import date, timedelta
        if is_next_day:
            base_date = date(year, month, day)
            next_date = base_date + timedelta(days=1)
            month_abbr = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
            return f"{hours_to_time_str(time_hours)}, {month_abbr[next_date.month - 1]} {next_date.day}"
        return hours_to_time_str(time_hours)

    # Build result dictionary
    panchang = {
        "date": date_str,
        "city": city,
        "latitude": lat,
        "longitude": lon,
        "timezone": f"UTC{'+' if timezone_offset >= 0 else ''}{timezone_offset}",

        # Hindu calendar date (like "21 Magha")
        "hindu_date": get_hindu_date(tithi_idx, paksha, vikram_samvat["month"]),

        "vikram_samvat": {
            "year": vikram_samvat["year"],
            "samvatsara": vikram_samvat["samvatsara"],
            "month": vikram_samvat["month"],  # Primary month (Amanta system - matches Drik header)
            "month_amanta": vikram_samvat["month_amanta"],
            "month_purnimant": vikram_samvat["month_purnimant"]
        },

        "shaka_samvat": {
            "year": shaka_samvat["year"],
            "samvatsara": shaka_samvat["samvatsara"]
        },

        "weekday": {
            "english": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"][weekday_idx],
            "sanskrit": ["Ravivara", "Somavara", "Mangalavara", "Budhavara", "Guruvara", "Shukravara", "Shanivara"][weekday_idx]
        },

        "paksha": paksha,

        "sunrise": hours_to_time_str(sunrise),
        "sunset": hours_to_time_str(sunset),
        "moonrise": format_moon_time(moonrise, moonrise_next_day),
        "moonset": format_moon_time(moonset, moonset_next_day),
        "day_duration": f"{int(sunset - sunrise)}h {int(((sunset - sunrise) % 1) * 60)}m",

        "tithi": {
            "name": TITHI_NAMES[tithi_idx],
            "paksha": paksha,
            "index": tithi_idx + 1,
            "end_time": format_end_time(tithi_end_time),
            "next_tithi": TITHI_NAMES[next_tithi_idx]
        },

        "nakshatra": {
            "name": NAKSHATRA_NAMES[nakshatra_idx],
            "index": nakshatra_idx + 1,
            "end_time": format_end_time(nakshatra_end_time),
            "next_nakshatra": NAKSHATRA_NAMES[next_nakshatra_idx]
        },

        "yoga": {
            "name": YOGA_NAMES[yoga_idx],
            "index": yoga_idx + 1,
            "end_time": format_end_time(yoga_end_time),
            "next_yoga": YOGA_NAMES[next_yoga_idx]
        },

        "karana": {
            "first": karana_data["first"],
            "first_end_time": format_end_time(karana_data["first_end_time"]),
            "second": karana_data["second"],
            "second_end_time": format_end_time(karana_data["second_end_time"]),
            "third": karana_data["third"]
        },

        "sun_sign": sun_rashi,
        "moon_sign": moon_rashi,
        "jupiter_sign": jupiter_rashi,
        "surya_nakshatra": surya_nakshatra,

        "inauspicious_timings": {
            "rahu_kalam": {
                "start": hours_to_time_str(rahu_start),
                "end": hours_to_time_str(rahu_end)
            },
            "yamaganda": {
                "start": hours_to_time_str(yama_start),
                "end": hours_to_time_str(yama_end)
            },
            "gulika_kalam": {
                "start": hours_to_time_str(gulika_start),
                "end": hours_to_time_str(gulika_end)
            },
            "bhadra": {
                "start": format_end_time(bhadra["start"]) if bhadra else None,
                "end": format_end_time(bhadra["end"]) if bhadra else None,
                "active": bhadra is not None
            },
            "ganda_moola": {
                "start": hours_to_time_str(ganda_moola["start"]) if ganda_moola else None,
                "end": format_end_time(ganda_moola["end"]) if ganda_moola else None,
                "nakshatra": ganda_moola["nakshatra"] if ganda_moola else None,
                "active": ganda_moola is not None
            }
        },

        "auspicious_timings": {
            "abhijit_muhurta": {
                "start": hours_to_time_str(abhijit_start),
                "end": hours_to_time_str(abhijit_end),
                "available": abhijit_available,
                "rahu_overlap": not abhijit_available  # True if overlaps with Rahu Kalam
            },
            "vijaya_muhurta": {
                "start": hours_to_time_str(vijaya_start),
                "end": hours_to_time_str(vijaya_end)
            },
            "godhuli_muhurta": {
                "start": hours_to_time_str(godhuli_start),
                "end": hours_to_time_str(godhuli_end)
            },
            "amrit_kalam": {
                "start": format_end_time(amrit_start + 24) if amrit_start_next_day else hours_to_time_str(amrit_start),
                "end": format_end_time(amrit_end + 24) if amrit_end_next_day else hours_to_time_str(amrit_end)
            },
            "brahma_muhurta": {
                "start": hours_to_time_str(brahma_start),
                "end": hours_to_time_str(brahma_end)
            },
            "nishita_muhurta": {
                "start": hours_to_time_str(nishita_start) if nishita_start < 24 else format_end_time(nishita_start),
                "end": hours_to_time_str(nishita_end) if nishita_end < 24 else format_end_time(nishita_end)
            },
            "sarvartha_siddhi_yoga": {
                "active": sarvartha_siddhi is not None or sarvartha_siddhi_next is not None,
                # Prioritize CURRENT nakshatra over next nakshatra
                "start": hours_to_time_str(sarvartha_siddhi["start"]) if sarvartha_siddhi else (format_end_time(sarvartha_siddhi_next["start"]) if sarvartha_siddhi_next else None),
                "end": format_end_time(sarvartha_siddhi["end"]) if sarvartha_siddhi else (format_end_time(sarvartha_siddhi_next["end"]) if sarvartha_siddhi_next else None),
                "nakshatra": sarvartha_siddhi["nakshatra"] if sarvartha_siddhi else (sarvartha_siddhi_next["nakshatra"] if sarvartha_siddhi_next else None)
            } if sarvartha_siddhi or sarvartha_siddhi_next else {"active": False}
        },

        "day_timings": {
            "madhyahna": hours_to_time_str(madhyahna),
            "dinamana": dinamana_ratrimana["dinamana"]["formatted"],
            "ratrimana": dinamana_ratrimana["ratrimana"]["formatted"]
        },

        "vedic_ritu": {
            "name": vedic_ritu["name"],
            "sanskrit": vedic_ritu["sanskrit"],
            "english": vedic_ritu["english"]
        },

        "disha_shool": {
            "direction": disha_shool["direction"],
            "sanskrit": disha_shool["sanskrit"]
        },

        "chandra_vasa": {
            "direction": chandra_vasa["direction"],
            "end_time": format_end_time(chandra_vasa["end_time"]) if chandra_vasa["changes"] else None,
            "next_direction": chandra_vasa["next_direction"],
            "changes": chandra_vasa["changes"]
        },

        "rahu_vasa": {
            "direction": rahu_vasa["direction"]
        },

        "kaliyuga": {
            "year": kaliyuga["year"],
            "samvat_name": kaliyuga["samvat_name"]
        },

        "julian_date": julian_date_str,

        "astronomical": {
            "sun_longitude": f"{sun_sid:.2f}°",
            "moon_longitude": f"{moon_sid:.2f}°",
            "lahiri_ayanamsha": f"{get_ayanamsa(jd_sunrise):.6f}",
            "sun_longitude_sidereal": sun_sid,
            "moon_longitude_sidereal": moon_sid
        },

        "festivals": []  # Will be populated below
    }

    # Calculate festivals algorithmically based on panchang data
    # This is done after panchang dict is created so we have all the data
    panchang_for_festivals = {
        'tithi': {
            'index': tithi_idx,
            'end_time': panchang['tithi']['end_time'],
            'next_tithi': panchang['tithi']['next_tithi']
        },
        'nakshatra': {'index': nakshatra_idx},
        'paksha': paksha,
        'astronomical': {
            'sun_longitude_sidereal': sun_sid,
            'moon_longitude_sidereal': moon_sid
        },
        'lunar_month': vikram_samvat["month"]  # Use Vikram Samvat month (Amanta) for festivals
    }
    panchang["festivals"] = get_festivals(day, month, year, panchang_for_festivals)
    
    # Add bank holidays based on city
    bank_holidays = get_bank_holidays(day, month, year, "", city)
    panchang["bank_holidays"] = bank_holidays

    # Validate output against elements registry
    if ELEMENTS_REGISTRY_AVAILABLE:
        missing = validate_panchang_output(panchang)
        if missing:
            panchang["_validation"] = {
                "status": "INCOMPLETE",
                "missing_count": len(missing),
                "missing_elements": [e["name"] for e in missing]
            }
        else:
            panchang["_validation"] = {
                "status": "COMPLETE",
                "element_count": get_element_count()
            }

    return panchang


def print_panchang(panchang: Dict):
    """Pretty print the Panchang"""
    if "error" in panchang:
        print(f"Error: {panchang['error']}")
        return

    print("=" * 70)
    print(f"                    PANCHANG FOR {panchang['date']}")
    # Hindu date at top (like Drik Panchang shows "30 Bhadrapada")
    print(f"                    {panchang['hindu_date']}")
    print(f"Location: {panchang['city']} ({panchang['latitude']:.4f}°N, {panchang['longitude']:.4f}°E)")
    print(f"Timezone: {panchang['timezone']}")
    print("=" * 70)

    # Samvats
    vs = panchang['vikram_samvat']
    ss = panchang['shaka_samvat']
    print(f"\n📆 VIKRAM SAMVAT: {vs['year']} {vs['samvatsara']}, {vs['month']}")
    print(f"📆 SHAKA SAMVAT: {ss['year']} {ss['samvatsara']}")

    print(f"\n📅 Weekday: {panchang['weekday']['english']} ({panchang['weekday']['sanskrit']})")
    print(f"🌓 Paksha: {panchang['paksha']}")

    print(f"\n🌅 Sunrise: {panchang['sunrise']}")
    print(f"🌇 Sunset: {panchang['sunset']}")
    print(f"🌙 Moonrise: {panchang['moonrise']}")
    print(f"🌑 Moonset: {panchang['moonset']}")
    print(f"⏱️  Day Duration: {panchang['day_duration']}")

    print(f"\n" + "-" * 70)
    print(f"                         PANCHANG ELEMENTS")
    print(f"-" * 70)

    print(f"\n🌙 TITHI: {panchang['tithi']['name']} upto {panchang['tithi']['end_time']}")
    print(f"   ({panchang['tithi']['paksha']})")
    print(f"   Next: {panchang['tithi']['next_tithi']}")

    print(f"\n⭐ NAKSHATRA: {panchang['nakshatra']['name']} upto {panchang['nakshatra']['end_time']}")
    print(f"   Next: {panchang['nakshatra']['next_nakshatra']}")

    print(f"\n🔮 YOGA: {panchang['yoga']['name']} upto {panchang['yoga']['end_time']}")
    print(f"   Next: {panchang['yoga']['next_yoga']}")

    karana = panchang['karana']
    print(f"\n📿 KARANA:")
    print(f"   1st: {karana['first']} upto {karana['first_end_time']}")
    print(f"   2nd: {karana['second']} upto {karana['second_end_time']}")
    print(f"   3rd: {karana['third']}")

    print(f"\n" + "-" * 70)
    print(f"                         RASHI & NAKSHATRA")
    print(f"-" * 70)

    print(f"\n♈ SUN SIGN (Surya Rashi): {panchang['sun_sign']}")
    print(f"♋ MOON SIGN (Chandra Rashi): {panchang['moon_sign']}")
    print(f"♃ JUPITER SIGN (Guru Rashi): {panchang['jupiter_sign']}")
    print(f"☀️  SURYA NAKSHATRA: {panchang['surya_nakshatra']}")

    print(f"\n" + "-" * 70)
    print(f"                       AUSPICIOUS TIMINGS")
    print(f"-" * 70)

    abhijit = panchang['auspicious_timings']['abhijit_muhurta']
    vijaya = panchang['auspicious_timings']['vijaya_muhurta']
    godhuli = panchang['auspicious_timings']['godhuli_muhurta']
    amrit = panchang['auspicious_timings']['amrit_kalam']
    brahma = panchang['auspicious_timings']['brahma_muhurta']
    nishita = panchang['auspicious_timings']['nishita_muhurta']
    sarvartha = panchang['auspicious_timings'].get('sarvartha_siddhi_yoga', {'active': False})
    
    # Abhijit Muhurta - show with warning if overlaps with Rahu Kalam
    abhijit_str = f"{abhijit['start']} - {abhijit['end']}"
    if abhijit.get('rahu_overlap'):
        abhijit_str += " (overlaps Rahu Kalam)"
    print(f"\n✨ Abhijit Muhurta: {abhijit_str}")
    print(f"🏆 Vijaya Muhurta: {vijaya['start']} - {vijaya['end']}")
    print(f"🌆 Godhuli Muhurta: {godhuli['start']} - {godhuli['end']}")
    print(f"💧 Amrit Kalam: {amrit['start']} - {amrit['end']}")
    print(f"🌄 Brahma Muhurta: {brahma['start']} - {brahma['end']}")
    print(f"🌙 Nishita Muhurta: {nishita['start']} - {nishita['end']}")
    if sarvartha.get('active'):
        print(f"🌟 Sarvartha Siddhi Yoga: {sarvartha['start']} - {sarvartha['end']} ({sarvartha['nakshatra']})")
    else:
        print(f"🌟 Sarvartha Siddhi Yoga: Not active today")


    print(f"\n" + "-" * 70)
    print(f"                      INAUSPICIOUS TIMINGS")
    print(f"-" * 70)

    rahu = panchang['inauspicious_timings']['rahu_kalam']
    yama = panchang['inauspicious_timings']['yamaganda']
    gulika = panchang['inauspicious_timings']['gulika_kalam']
    bhadra = panchang['inauspicious_timings']['bhadra']
    ganda = panchang['inauspicious_timings']['ganda_moola']

    print(f"\n⚠️  Rahu Kalam: {rahu['start']} - {rahu['end']}")
    print(f"⚠️  Yamaganda: {yama['start']} - {yama['end']}")
    print(f"⚠️  Gulika Kalam: {gulika['start']} - {gulika['end']}")

    if bhadra['active']:
        print(f"⚠️  Bhadra (Vishti): {bhadra['start']} - {bhadra['end']}")
    else:
        print(f"⚠️  Bhadra (Vishti): Not during day hours")

    if ganda['active']:
        print(f"⚠️  Ganda Moola ({ganda['nakshatra']}): {ganda['start']} - {ganda['end']}")
    else:
        print(f"⚠️  Ganda Moola: Not active")

    print(f"\n" + "-" * 70)
    print(f"                       ASTRONOMICAL DATA")
    print(f"-" * 70)

    print(f"\n🔭 Sun Longitude (Sidereal): {panchang['astronomical']['sun_longitude']}")
    print(f"🔭 Moon Longitude (Sidereal): {panchang['astronomical']['moon_longitude']}")
    print(f"🔭 Lahiri Ayanamsha: {panchang['astronomical']['lahiri_ayanamsha']}")

    print(f"\n" + "-" * 70)
    print(f"                       ADDITIONAL INFO")
    print(f"-" * 70)

    # Vedic Ritu
    ritu = panchang['vedic_ritu']
    print(f"\n🌸 Vedic Ritu: {ritu['name']} ({ritu['english']})")

    # Day Timings
    day_timings = panchang['day_timings']
    print(f"☀️  Madhyahna: {day_timings['madhyahna']}")
    print(f"📏 Dinamana (Day Duration): {day_timings['dinamana']}")
    print(f"📏 Ratrimana (Night Duration): {day_timings['ratrimana']}")

    # Directions
    print(f"\n🧭 Disha Shool: {panchang['disha_shool']['direction']} ({panchang['disha_shool']['sanskrit']})")

    # Chandra Vasa with timing
    cv = panchang['chandra_vasa']
    if cv['changes']:
        print(f"🌙 Chandra Vasa: {cv['direction']} upto {cv['end_time']}, then {cv['next_direction']}")
    else:
        print(f"🌙 Chandra Vasa: {cv['direction']}")

    print(f"☊ Rahu Vasa: {panchang['rahu_vasa']['direction']}")

    # Kaliyuga and Julian Day
    print(f"\n📅 Kaliyuga: {panchang['kaliyuga']['year']} ({panchang['kaliyuga']['samvat_name']})")
    print(f"📅 Julian Date: {panchang['julian_date']}")

    # Display festivals if any
    if panchang.get('festivals') and len(panchang['festivals']) > 0:
        print(f"\n" + "-" * 70)
        print(f"                         FESTIVALS & EVENTS")
        print(f"-" * 70)
        print()
        for festival in panchang['festivals']:
            print(f"🎉 {festival}")
    
    # Display bank holidays if any
    if panchang.get('bank_holidays') and len(panchang['bank_holidays']) > 0:
        print(f"\n" + "-" * 70)
        print(f"                         BANK HOLIDAYS")
        print(f"-" * 70)
        print()
        for holiday in panchang['bank_holidays']:
            print(f"🏛️  {holiday}")

    print("\n" + "=" * 70)


def print_panchang_beautiful(panchang: Dict):
    """Print Panchang in a beautiful formatted style with box drawing characters"""
    if "error" in panchang:
        print(f"Error: {panchang['error']}")
        return

    # Parse date for header
    date_parts = panchang['date'].split('/')
    day, month, year = int(date_parts[0]), int(date_parts[1]), int(date_parts[2])
    month_names = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    weekday = panchang['weekday']['english']
    date_str = f"{weekday}, {month_names[month-1]} {day}, {year}"

    # Header
    print()
    print('╔' + '═' * 68 + '╗')
    print('║' + ' ' * 68 + '║')
    print('║' + '🙏  DAILY PANCHANG  🙏'.center(68) + '║')
    print('║' + date_str.center(68) + '║')
    print('║' + f"📍 {panchang['city']}".center(68) + '║')
    print('║' + ' ' * 68 + '║')
    print('╚' + '═' * 68 + '╝')

    # Hindu Calendar
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  📅  HINDU CALENDAR'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    vs = panchang['vikram_samvat']
    ss = panchang['shaka_samvat']
    print(f"│    Vikram Samvat    :  {vs['year']} {vs['samvatsara']}, {vs['month']}".ljust(69) + '│')
    print(f"│    Shaka Samvat     :  {ss['year']} {ss['samvatsara']}".ljust(69) + '│')
    print(f"│    Paksha           :  {panchang['paksha']}".ljust(69) + '│')
    print(f"│    Weekday          :  {panchang['weekday']['english']} ({panchang['weekday']['sanskrit']})".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Sun & Moon Timings
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  🌅  SUN & MOON TIMINGS'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    print(f"│    ☀️  Sunrise       :  {panchang['sunrise']}".ljust(69) + '│')
    print(f"│    🌅  Sunset        :  {panchang['sunset']}".ljust(69) + '│')
    print(f"│    🌙  Moonrise      :  {panchang['moonrise']}".ljust(69) + '│')
    print(f"│    🌑  Moonset       :  {panchang['moonset']}".ljust(69) + '│')
    print(f"│    ⏱️   Day Duration  :  {panchang['day_duration']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Panchang Elements
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  ⭐  PANCHANG ELEMENTS (पंचांग)'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    tithi = panchang['tithi']
    nakshatra = panchang['nakshatra']
    yoga = panchang['yoga']
    karana = panchang['karana']
    print(f"│    🌙  Tithi         :  {tithi['name']} until {tithi['end_time']}".ljust(69) + '│')
    print(f"│                         Next: {tithi['next_tithi']}".ljust(69) + '│')
    print(f"│    ⭐  Nakshatra     :  {nakshatra['name']} until {nakshatra['end_time']}".ljust(69) + '│')
    print(f"│                         Next: {nakshatra['next_nakshatra']}".ljust(69) + '│')
    print(f"│    🔮  Yoga          :  {yoga['name']} until {yoga['end_time']}".ljust(69) + '│')
    print(f"│                         Next: {yoga['next_yoga']}".ljust(69) + '│')
    print(f"│    📿  Karana        :  {karana['first']} → {karana['second']} → {karana['third']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Rashi
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  ♈  RASHI (राशि)'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    print(f"│    ☀️  Sun Sign       :  {panchang['sun_sign']} (Surya Rashi)".ljust(69) + '│')
    print(f"│    🌙  Moon Sign      :  {panchang['moon_sign']} (Chandra Rashi)".ljust(69) + '│')
    print(f"│    ⭐  Sun Nakshatra  :  {panchang['surya_nakshatra']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Auspicious Timings
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  ✨  AUSPICIOUS TIMINGS (शुभ मुहूर्त)'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    aus = panchang['auspicious_timings']
    abhijit = aus['abhijit_muhurta']
    if abhijit.get('available', True) and abhijit['start'] is not None:
        print(f"│    ✨  Abhijit Muhurta   :  {abhijit['start']} - {abhijit['end']}".ljust(69) + '│')
    else:
        print(f"│    ✨  Abhijit Muhurta   :  None".ljust(69) + '│')
    print(f"│    🏆  Vijaya Muhurta    :  {aus['vijaya_muhurta']['start']} - {aus['vijaya_muhurta']['end']}".ljust(69) + '│')
    print(f"│    🌆  Godhuli Muhurta   :  {aus['godhuli_muhurta']['start']} - {aus['godhuli_muhurta']['end']}".ljust(69) + '│')
    print(f"│    💧  Amrit Kalam       :  {aus['amrit_kalam']['start']} - {aus['amrit_kalam']['end']}".ljust(69) + '│')
    print(f"│    🌄  Brahma Muhurta    :  {aus['brahma_muhurta']['start']} - {aus['brahma_muhurta']['end']}".ljust(69) + '│')
    print(f"│    🌙  Nishita Muhurta   :  {aus['nishita_muhurta']['start']} - {aus['nishita_muhurta']['end']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Inauspicious Timings
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  ⚠️   INAUSPICIOUS TIMINGS (अशुभ काल)'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    inaus = panchang['inauspicious_timings']
    print(f"│    🔴  Rahu Kalam     :  {inaus['rahu_kalam']['start']} - {inaus['rahu_kalam']['end']}".ljust(69) + '│')
    print(f"│    🟠  Yamaganda      :  {inaus['yamaganda']['start']} - {inaus['yamaganda']['end']}".ljust(69) + '│')
    print(f"│    🟡  Gulika Kalam   :  {inaus['gulika_kalam']['start']} - {inaus['gulika_kalam']['end']}".ljust(69) + '│')
    if inaus['bhadra']['active']:
        print(f"│    ⚫  Bhadra (Vishti) :  {inaus['bhadra']['start']} - {inaus['bhadra']['end']}".ljust(69) + '│')
    else:
        print(f"│    ⚫  Bhadra (Vishti) :  Not during day hours".ljust(69) + '│')
    if inaus['ganda_moola']['active']:
        print(f"│    🔵  Ganda Moola    :  {inaus['ganda_moola']['start']} - {inaus['ganda_moola']['end']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Festivals
    if panchang.get('festivals') and len(panchang['festivals']) > 0:
        print()
        print('┌' + '─' * 68 + '┐')
        print('│' + '  🎉  FESTIVALS & OBSERVANCES'.ljust(68) + '│')
        print('├' + '─' * 68 + '┤')
        for festival in panchang['festivals']:
            print(f"│    🪔  {festival}".ljust(69) + '│')
        print('└' + '─' * 68 + '┘')

    # Additional Info
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  🌸  ADDITIONAL INFO'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    ritu = panchang['vedic_ritu']
    day_timings = panchang['day_timings']
    print(f"│    Vedic Ritu    :  {ritu['name']} ({ritu['english']})".ljust(69) + '│')
    print(f"│    Madhyahna     :  {day_timings['madhyahna']}".ljust(69) + '│')
    print(f"│    Dinamana      :  {day_timings['dinamana']}".ljust(69) + '│')
    print(f"│    Ratrimana     :  {day_timings['ratrimana']}".ljust(69) + '│')
    print(f"│    Disha Shool   :  {panchang['disha_shool']['direction']} ({panchang['disha_shool']['sanskrit']})".ljust(69) + '│')
    cv = panchang['chandra_vasa']
    if cv['changes']:
        print(f"│    Chandra Vasa  :  {cv['direction']} upto {cv['end_time']}".ljust(69) + '│')
        print(f"│                     then {cv['next_direction']}".ljust(69) + '│')
    else:
        print(f"│    Chandra Vasa  :  {cv['direction']}".ljust(69) + '│')
    print(f"│    Rahu Vasa     :  {panchang['rahu_vasa']['direction']}".ljust(69) + '│')
    print(f"│    Kaliyuga      :  {panchang['kaliyuga']['year']}".ljust(69) + '│')
    print(f"│    Julian Date   :  {panchang['julian_date']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Astronomical Data
    print()
    print('┌' + '─' * 68 + '┐')
    print('│' + '  🔭  ASTRONOMICAL DATA'.ljust(68) + '│')
    print('├' + '─' * 68 + '┤')
    astro = panchang['astronomical']
    print(f"│    Sun Longitude (Sidereal)   :  {astro['sun_longitude']}".ljust(69) + '│')
    print(f"│    Moon Longitude (Sidereal)  :  {astro['moon_longitude']}".ljust(69) + '│')
    print(f"│    Lahiri Ayanamsha           :  {astro['lahiri_ayanamsha']}".ljust(69) + '│')
    print('└' + '─' * 68 + '┘')

    # Footer
    print()
    print('═' * 70)
    print('  🙏 ॐ शान्तिः शान्तिः शान्तिः 🙏  '.center(70))
    print('═' * 70)
    print()


# ============================================================================
# CITY DATABASE (Common cities with coordinates)
# ============================================================================

CITY_DATABASE = {
    # UK Cities (region: "europe" for DST - last Sunday March to last Sunday October)
    "london": {"lat": 51.5074, "lon": -0.1278, "tz": 0, "region": "europe"},
    "birmingham": {"lat": 52.4862, "lon": -1.8904, "tz": 0, "region": "europe"},
    "manchester": {"lat": 53.4808, "lon": -2.2426, "tz": 0, "region": "europe"},
    "leicester": {"lat": 52.6369, "lon": -1.1398, "tz": 0, "region": "europe"},
    "leeds": {"lat": 53.8008, "lon": -1.5491, "tz": 0, "region": "europe"},
    "liverpool": {"lat": 53.4084, "lon": -2.9916, "tz": 0, "region": "europe"},
    "bristol": {"lat": 51.4545, "lon": -2.5879, "tz": 0, "region": "europe"},
    "edinburgh": {"lat": 55.9533, "lon": -3.1883, "tz": 0, "region": "europe"},
    "glasgow": {"lat": 55.8642, "lon": -4.2518, "tz": 0, "region": "europe"},
    "cardiff": {"lat": 51.4816, "lon": -3.1791, "tz": 0, "region": "europe"},
    "belfast": {"lat": 54.5973, "lon": -5.9301, "tz": 0, "region": "europe"},
    "nottingham": {"lat": 52.9548, "lon": -1.1581, "tz": 0, "region": "europe"},
    "sheffield": {"lat": 53.3811, "lon": -1.4701, "tz": 0, "region": "europe"},
    "newcastle": {"lat": 54.9783, "lon": -1.6178, "tz": 0, "region": "europe"},
    "cambridge": {"lat": 52.2053, "lon": 0.1218, "tz": 0, "region": "europe"},
    "oxford": {"lat": 51.7520, "lon": -1.2577, "tz": 0, "region": "europe"},
    "coventry": {"lat": 52.4068, "lon": -1.5197, "tz": 0, "region": "europe"},
    "bradford": {"lat": 53.7960, "lon": -1.7594, "tz": 0, "region": "europe"},
    "southampton": {"lat": 50.9097, "lon": -1.4044, "tz": 0, "region": "europe"},
    "reading": {"lat": 51.4543, "lon": -0.9781, "tz": 0, "region": "europe"},
    # India Cities (region: "india" - no DST)
    "new delhi": {"lat": 28.6139, "lon": 77.2090, "tz": 5.5, "region": "india"},
    "delhi": {"lat": 28.6139, "lon": 77.2090, "tz": 5.5, "region": "india"},
    "mumbai": {"lat": 19.0760, "lon": 72.8777, "tz": 5.5, "region": "india"},
    "chennai": {"lat": 13.0827, "lon": 80.2707, "tz": 5.5, "region": "india"},
    "kolkata": {"lat": 22.5726, "lon": 88.3639, "tz": 5.5, "region": "india"},
    "bangalore": {"lat": 12.9716, "lon": 77.5946, "tz": 5.5, "region": "india"},
    "bengaluru": {"lat": 12.9716, "lon": 77.5946, "tz": 5.5, "region": "india"},
    "hyderabad": {"lat": 17.3850, "lon": 78.4867, "tz": 5.5, "region": "india"},
    "pune": {"lat": 18.5204, "lon": 73.8567, "tz": 5.5, "region": "india"},
    "ahmedabad": {"lat": 23.0225, "lon": 72.5714, "tz": 5.5, "region": "india"},
    "jaipur": {"lat": 26.9124, "lon": 75.7873, "tz": 5.5, "region": "india"},
    "lucknow": {"lat": 26.8467, "lon": 80.9462, "tz": 5.5, "region": "india"},
    "varanasi": {"lat": 25.3176, "lon": 82.9739, "tz": 5.5, "region": "india"},
    "kanpur": {"lat": 26.4499, "lon": 80.3319, "tz": 5.5, "region": "india"},
    "nagpur": {"lat": 21.1458, "lon": 79.0882, "tz": 5.5, "region": "india"},
    "indore": {"lat": 22.7196, "lon": 75.8577, "tz": 5.5, "region": "india"},
    "bhopal": {"lat": 23.2599, "lon": 77.4126, "tz": 5.5, "region": "india"},
    "patna": {"lat": 25.5941, "lon": 85.1376, "tz": 5.5, "region": "india"},
    "vadodara": {"lat": 22.3072, "lon": 73.1812, "tz": 5.5, "region": "india"},
    "ghaziabad": {"lat": 28.6692, "lon": 77.4538, "tz": 5.5, "region": "india"},
    "ludhiana": {"lat": 30.9010, "lon": 75.8573, "tz": 5.5, "region": "india"},
    "agra": {"lat": 27.1767, "lon": 78.0081, "tz": 5.5, "region": "india"},
    "surat": {"lat": 21.1702, "lon": 72.8311, "tz": 5.5, "region": "india"},
    "nashik": {"lat": 19.9975, "lon": 73.7898, "tz": 5.5, "region": "india"},
    "coimbatore": {"lat": 11.0168, "lon": 76.9558, "tz": 5.5, "region": "india"},
    "kochi": {"lat": 9.9312, "lon": 76.2673, "tz": 5.5, "region": "india"},
    "thiruvananthapuram": {"lat": 8.5241, "lon": 76.9366, "tz": 5.5, "region": "india"},
    "chandigarh": {"lat": 30.7333, "lon": 76.7794, "tz": 5.5, "region": "india"},
    "amritsar": {"lat": 31.6340, "lon": 74.8723, "tz": 5.5, "region": "india"},
    "visakhapatnam": {"lat": 17.6868, "lon": 83.2185, "tz": 5.5, "region": "india"},
    "bhubaneswar": {"lat": 20.2961, "lon": 85.8245, "tz": 5.5, "region": "india"},
    "guwahati": {"lat": 26.1445, "lon": 91.7362, "tz": 5.5, "region": "india"},
    "ranchi": {"lat": 23.3441, "lon": 85.3096, "tz": 5.5, "region": "india"},
    "raipur": {"lat": 21.2514, "lon": 81.6296, "tz": 5.5, "region": "india"},
    "dehradun": {"lat": 30.3165, "lon": 78.0322, "tz": 5.5, "region": "india"},
    "shimla": {"lat": 31.1048, "lon": 77.1734, "tz": 5.5, "region": "india"},
    "srinagar": {"lat": 34.0837, "lon": 74.7973, "tz": 5.5, "region": "india"},
    "jammu": {"lat": 32.7266, "lon": 74.8570, "tz": 5.5, "region": "india"},
    "mysore": {"lat": 12.2958, "lon": 76.6394, "tz": 5.5, "region": "india"},
    "mangalore": {"lat": 12.9141, "lon": 74.8560, "tz": 5.5, "region": "india"},
    "tiruchirappalli": {"lat": 10.7905, "lon": 78.7047, "tz": 5.5, "region": "india"},
    "madurai": {"lat": 9.9252, "lon": 78.1198, "tz": 5.5, "region": "india"},
    "vijayawada": {"lat": 16.5062, "lon": 80.6480, "tz": 5.5, "region": "india"},
    "jodhpur": {"lat": 26.2389, "lon": 73.0243, "tz": 5.5, "region": "india"},
    "udaipur": {"lat": 24.5854, "lon": 73.7125, "tz": 5.5, "region": "india"},
    "allahabad": {"lat": 25.4358, "lon": 81.8463, "tz": 5.5, "region": "india"},
    "prayagraj": {"lat": 25.4358, "lon": 81.8463, "tz": 5.5, "region": "india"},
    "mathura": {"lat": 27.4924, "lon": 77.6737, "tz": 5.5, "region": "india"},
    "vrindavan": {"lat": 27.5810, "lon": 77.6960, "tz": 5.5, "region": "india"},
    "haridwar": {"lat": 29.9457, "lon": 78.1642, "tz": 5.5, "region": "india"},
    "rishikesh": {"lat": 30.0869, "lon": 78.2676, "tz": 5.5, "region": "india"},
    "ayodhya": {"lat": 26.7922, "lon": 82.1998, "tz": 5.5, "region": "india"},
    "ujjain": {"lat": 23.1765, "lon": 75.7885, "tz": 5.5, "region": "india"},
    "tirupati": {"lat": 13.6288, "lon": 79.4192, "tz": 5.5, "region": "india"},
    "shirdi": {"lat": 19.7668, "lon": 74.4777, "tz": 5.5, "region": "india"},
    "dwarka": {"lat": 22.2442, "lon": 68.9685, "tz": 5.5, "region": "india"},
    "puri": {"lat": 19.8135, "lon": 85.8312, "tz": 5.5, "region": "india"},
    # USA Cities (region: "usa" for DST - 2nd Sunday March to 1st Sunday November)
    "new york": {"lat": 40.7128, "lon": -74.0060, "tz": -5, "region": "usa"},
    "los angeles": {"lat": 34.0522, "lon": -118.2437, "tz": -8, "region": "usa"},
    "chicago": {"lat": 41.8781, "lon": -87.6298, "tz": -6, "region": "usa"},
    "san francisco": {"lat": 37.7749, "lon": -122.4194, "tz": -8, "region": "usa"},
    "houston": {"lat": 29.7604, "lon": -95.3698, "tz": -6, "region": "usa"},
    "dallas": {"lat": 32.7767, "lon": -96.7970, "tz": -6, "region": "usa"},
    "seattle": {"lat": 47.6062, "lon": -122.3321, "tz": -8, "region": "usa"},
    "boston": {"lat": 42.3601, "lon": -71.0589, "tz": -5, "region": "usa"},
    "atlanta": {"lat": 33.7490, "lon": -84.3880, "tz": -5, "region": "usa"},
    "phoenix": {"lat": 33.4484, "lon": -112.0740, "tz": -7, "region": "none"},  # Arizona doesn't observe DST
    # Canada (same DST rules as USA)
    "toronto": {"lat": 43.6532, "lon": -79.3832, "tz": -5, "region": "usa"},
    "vancouver": {"lat": 49.2827, "lon": -123.1207, "tz": -8, "region": "usa"},
    "montreal": {"lat": 45.5017, "lon": -73.5673, "tz": -5, "region": "usa"},
    # Other International (most don't have DST for simplicity, or have different rules)
    "sydney": {"lat": -33.8688, "lon": 151.2093, "tz": 11, "region": "none"},
    "melbourne": {"lat": -37.8136, "lon": 144.9631, "tz": 11, "region": "none"},
    "singapore": {"lat": 1.3521, "lon": 103.8198, "tz": 8, "region": "none"},
    "dubai": {"lat": 25.2048, "lon": 55.2708, "tz": 4, "region": "none"},
    "tokyo": {"lat": 35.6762, "lon": 139.6503, "tz": 9, "region": "none"},
    "paris": {"lat": 48.8566, "lon": 2.3522, "tz": 1, "region": "europe"},
    "berlin": {"lat": 52.5200, "lon": 13.4050, "tz": 1, "region": "europe"},
    "amsterdam": {"lat": 52.3676, "lon": 4.9041, "tz": 1, "region": "europe"},
    "hong kong": {"lat": 22.3193, "lon": 114.1694, "tz": 8, "region": "none"},
    "kuala lumpur": {"lat": 3.1390, "lon": 101.6869, "tz": 8, "region": "none"},
}


def get_city_info(city_name: str) -> Optional[Dict]:
    """Look up city coordinates from database"""
    city_lower = city_name.lower().strip()
    return CITY_DATABASE.get(city_lower)


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

def main():
    """Main function - command line interface"""
    import sys

    print("\n" + "=" * 60)
    print("       VEDIC PANCHANG CALCULATOR")
    print("       Based on Swiss Ephemeris Algorithms")
    print("=" * 60)

    # Get input
    if len(sys.argv) >= 3:
        date_input = sys.argv[1]
        city_input = sys.argv[2]
    else:
        date_input = input("\nEnter date (DD/MM/YYYY): ").strip()
        city_input = input("Enter city name: ").strip()

    # Validate date format
    try:
        day, month, year = map(int, date_input.split('/'))
        if not (1 <= day <= 31 and 1 <= month <= 12 and 1900 <= year <= 2100):
            raise ValueError("Invalid date range")
    except:
        print("Error: Invalid date format. Please use DD/MM/YYYY")
        return

    # Look up city
    city_info = get_city_info(city_input)

    if city_info:
        lat = city_info["lat"]
        lon = city_info["lon"]
        tz_standard = city_info["tz"]
        region = city_info.get("region", "none")

        # Calculate DST offset for the given date
        dst_offset = get_dst_offset(year, month, day, region)
        tz = tz_standard + dst_offset

        print(f"\n✓ Found city: {city_input.title()}")
        print(f"  Coordinates: {lat}°N, {lon}°E")
        if dst_offset > 0:
            print(f"  Timezone: UTC{'+' if tz >= 0 else ''}{tz} (DST in effect)")
        else:
            print(f"  Timezone: UTC{'+' if tz >= 0 else ''}{tz}")
    else:
        print(f"\n⚠ City '{city_input}' not in database.")
        print("Available cities:", ", ".join(sorted(CITY_DATABASE.keys())))
        print("\nYou can enter coordinates manually:")
        try:
            lat = float(input("  Latitude (e.g., 51.5074): "))
            lon = float(input("  Longitude (e.g., -0.1278): "))
            tz = float(input("  Timezone offset from UTC (e.g., 0 for London, 5.5 for India): "))
        except:
            print("Error: Invalid coordinates")
            return

    # Calculate and display Panchang
    panchang = get_panchang(date_input, city_input.title(), lat, lon, tz)
    print_panchang(panchang)

    # Also save as JSON
    json_output = json.dumps(panchang, indent=2)
    print(f"\n📄 JSON Output saved to: panchang_output.json")
    with open("panchang_output.json", "w") as f:
        f.write(json_output)


if __name__ == "__main__":
    main()
