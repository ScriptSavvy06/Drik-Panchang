import pytest
from datetime import datetime, date
import pytz
from app.core.ephemeris import ephemeris
from app.core.panchang import PanchangCalculator
from app.core.sun_moon import SunMoonCalculator
import swisseph as swe

# Known reference coordinates for New Delhi
LAT = 28.6139
LON = 77.2090
TZ = "Asia/Kolkata"

def test_julian_day_conversion():
    tz = pytz.timezone(TZ)
    dt = tz.localize(datetime(2025, 1, 1, 6, 0, 0)) # Jan 1, 2025, 6 AM IST
    jd_ut, jd_et = ephemeris.datetime_to_julian_day(dt, TZ)
    
    dt_back = ephemeris.julian_day_to_datetime(jd_ut, TZ)
    assert dt_back.year == dt.year
    assert dt_back.month == dt.month
    assert dt_back.day == dt.day
    assert dt_back.hour == dt.hour
    assert dt_back.minute == dt.minute

def test_sunrise_calculation():
    # Jan 1 2025 00:00:00 IST
    tz = pytz.timezone(TZ)
    dt = tz.localize(datetime(2025, 1, 1, 0, 0, 0))
    jd_ut, _ = ephemeris.datetime_to_julian_day(dt, TZ)
    
    sunrise_jd = SunMoonCalculator.get_sunrise(jd_ut, LAT, LON)
    assert sunrise_jd is not None
    
    sunrise_dt = ephemeris.julian_day_to_datetime(sunrise_jd, TZ)
    # Sunrise in winter in Delhi is roughly around 7:10 AM to 7:15 AM
    assert sunrise_dt.hour == 7
    assert 10 <= sunrise_dt.minute <= 20

def test_tithi_calculation():
    # On a known new moon (Amavasya) or full moon (Purnima).
    # e.g. let's just test the logic that difference / 12 determines Tithi
    sun_lon = 0.0 # Aries 0
    moon_lon = 12.5 # Crosses 12 degrees
    
    tithi = PanchangCalculator.calculate_tithi(sun_lon, moon_lon)
    # Diff is 12.5. 12.5 / 12.0 = 1.04 => int(1.04) + 1 = 2 (Dwitiya)
    assert tithi == 2
    
def test_nakshatra_calculation():
    moon_lon = 14.0
    nak = PanchangCalculator.calculate_nakshatra(moon_lon)
    # 13.333 is 1. so 14.0 is Nakshatra 2 (Bharani)
    assert nak == 2
    
def test_yoga_calculation():
    sun_lon = 10.0
    moon_lon = 10.0
    # Sum = 20.0
    # 20.0 / 13.333 = 1.5 => 2 (Preeti)
    yoga = PanchangCalculator.calculate_yoga(sun_lon, moon_lon)
    assert yoga == 2
