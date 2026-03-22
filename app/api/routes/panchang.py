from fastapi import APIRouter, Query, HTTPException
from datetime import date, datetime, timedelta
import pytz
from app.schemas.panchang import (
    DailyPanchangResponse, PlanetPositionsResponse, IntervalsResponse, SunMoonResponse,
    PanchangElement, PlanetPosition, TimeInterval
)
from app.core.ephemeris import ephemeris
from app.core.panchang import PanchangCalculator
from app.core.sun_moon import SunMoonCalculator
from app.core.intervals import IntervalsCalculator
import swisseph as swe

router = APIRouter()

def get_jd_ut_for_date(d: date, tz_str: str, time_str="00:00:00"):
    tz = pytz.timezone(tz_str)
    dt_str = f"{d.strftime('%Y-%m-%d')} {time_str}"
    dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
    dt = tz.localize(dt)
    jd_ut, _ = ephemeris.datetime_to_julian_day(dt, tz_str)
    return jd_ut

@router.get("/daily-panchang", response_model=DailyPanchangResponse)
def get_daily_panchang(
    date: date = Query(..., description="Date (YYYY-MM-DD)"),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    tz: str = Query("Asia/Kolkata")
):
    try:
        jd_start = get_jd_ut_for_date(date, tz)
        
        # Calculate Sunrise
        sunrise_jd = SunMoonCalculator.get_sunrise(jd_start, lat, lon)
        sunset_jd = SunMoonCalculator.get_sunset(jd_start, lat, lon)
        moonrise_jd = SunMoonCalculator.get_moonrise(jd_start, lat, lon)
        moonset_jd = SunMoonCalculator.get_moonset(jd_start, lat, lon)
        
        sunrise_dt = ephemeris.julian_day_to_datetime(sunrise_jd, tz) if sunrise_jd else None
        sunset_dt = ephemeris.julian_day_to_datetime(sunset_jd, tz) if sunset_jd else None
        moonrise_dt = ephemeris.julian_day_to_datetime(moonrise_jd, tz) if moonrise_jd else None
        moonset_dt = ephemeris.julian_day_to_datetime(moonset_jd, tz) if moonset_jd else None

        # Base calculations for panchang elements at Sunrise
        calc_jd = sunrise_jd if sunrise_jd else jd_start + 0.25 # Fallback to 6 AM approx if no sunrise

        sun_lon, moon_lon = PanchangCalculator.get_sun_moon_longitudes(calc_jd)
        
        tithi_val = PanchangCalculator.calculate_tithi(sun_lon, moon_lon)
        tithi_end_jd = PanchangCalculator.find_element_end_time(calc_jd, 'tithi', tithi_val)
        
        nak_val = PanchangCalculator.calculate_nakshatra(moon_lon)
        nak_end_jd = PanchangCalculator.find_element_end_time(calc_jd, 'nakshatra', nak_val)
        
        yoga_val = PanchangCalculator.calculate_yoga(sun_lon, moon_lon)
        yoga_end_jd = PanchangCalculator.find_element_end_time(calc_jd, 'yoga', yoga_val)
        
        karana_val = PanchangCalculator.calculate_karana(sun_lon, moon_lon)
        karana_end_jd = PanchangCalculator.find_element_end_time(calc_jd, 'karana', karana_val)

        return DailyPanchangResponse(
            date=date,
            tithi=PanchangElement(name=f"Tithi {tithi_val}", number=tithi_val, end_time=ephemeris.julian_day_to_datetime(tithi_end_jd, tz)),
            nakshatra=PanchangElement(name=f"Nakshatra {nak_val}", number=nak_val, end_time=ephemeris.julian_day_to_datetime(nak_end_jd, tz)),
            yoga=PanchangElement(name=f"Yoga {yoga_val}", number=yoga_val, end_time=ephemeris.julian_day_to_datetime(yoga_end_jd, tz)),
            karana=PanchangElement(name=f"Karana {karana_val}", number=karana_val, end_time=ephemeris.julian_day_to_datetime(karana_end_jd, tz)),
            sunrise=sunrise_dt,
            sunset=sunset_dt,
            moonrise=moonrise_dt,
            moonset=moonset_dt,
            ayanamsha=ephemeris.get_ayanamsha(calc_jd)
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/planet-positions", response_model=PlanetPositionsResponse)
def get_planet_positions(
    datetime_str: str = Query(..., alias="datetime", description="Datetime (YYYY-MM-DDTHH:MM:SS)"),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    tz: str = Query("Asia/Kolkata")
):
    try:
        dt = datetime.strptime(datetime_str, "%Y-%m-%dT%H:%M:%S")
        tz_obj = pytz.timezone(tz)
        dt = tz_obj.localize(dt)
        jd_ut, jd_et = ephemeris.datetime_to_julian_day(dt, tz)
        
        planets_to_calc = [
            ("Sun", swe.SUN), ("Moon", swe.MOON), ("Mars", swe.MARS), 
            ("Mercury", swe.MERCURY), ("Jupiter", swe.JUPITER), 
            ("Venus", swe.VENUS), ("Saturn", swe.SATURN),
            ("Rahu", swe.MEAN_NODE) # True node: swe.TRUE_NODE
        ]
        
        positions = []
        for name, p_id in planets_to_calc:
            res = ephemeris.get_planet_position(jd_ut, p_id)
            lon = res[0]
            lat_p = res[1]
            speed = res[3]
            sign = int(lon / 30.0) + 1
            
            positions.append(PlanetPosition(
                name=name,
                longitude=lon,
                latitude=lat_p,
                speed=speed,
                retrograde=speed < 0,
                sign=sign
            ))
            
            if name == "Rahu":
                # Ketu is exactly 180 degrees from Rahu
                k_lon = (lon + 180.0) % 360.0
                k_sign = int(k_lon / 30.0) + 1
                positions.append(PlanetPosition(
                    name="Ketu",
                    longitude=k_lon,
                    latitude=-lat_p,
                    speed=speed,
                    retrograde=speed < 0,
                    sign=k_sign
                ))

        return PlanetPositionsResponse(
            datetime=dt,
            ayanamsha=ephemeris.get_ayanamsha(jd_ut),
            planets=positions
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/intervals", response_model=IntervalsResponse)
def get_intervals(
    date: date = Query(..., description="Date (YYYY-MM-DD)"),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    tz: str = Query("Asia/Kolkata")
):
    try:
        jd_start = get_jd_ut_for_date(date, tz)
        jd_next = jd_start + 1.0
        
        sunrise_jd = SunMoonCalculator.get_sunrise(jd_start, lat, lon)
        sunset_jd = SunMoonCalculator.get_sunset(jd_start, lat, lon)
        next_sunrise_jd = SunMoonCalculator.get_sunrise(jd_next, lat, lon)
        
        if not (sunrise_jd and sunset_jd and next_sunrise_jd):
            raise ValueError("Could not calculate sunrise/sunset for these coordinates.")
            
        dt_obj = datetime.strptime(date.isoformat(), "%Y-%m-%d")
        weekday = dt_obj.weekday() # 0 = Monday, 6 = Sunday

        ryg = IntervalsCalculator.get_rahu_yamaganda_gulika(sunrise_jd, sunset_jd, weekday)
        abhijit = IntervalsCalculator.get_abhijit_muhurat(sunrise_jd, sunset_jd)
        choghadiya = IntervalsCalculator.get_choghadiya(sunrise_jd, sunset_jd, next_sunrise_jd, weekday)
        
        def to_ti(name, jd_tuple):
            return TimeInterval(
                name=name,
                start_time=ephemeris.julian_day_to_datetime(jd_tuple[0], tz),
                end_time=ephemeris.julian_day_to_datetime(jd_tuple[1], tz)
            )

        ch_list = []
        for ch in choghadiya["day"] + choghadiya["night"]:
            ch_list.append(TimeInterval(
                name=f"{ch['name']} ({'Day' if ch['is_day'] else 'Night'})",
                start_time=ephemeris.julian_day_to_datetime(ch['start'], tz),
                end_time=ephemeris.julian_day_to_datetime(ch['end'], tz)
            ))

        return IntervalsResponse(
            date=date,
            rahu_kaal=to_ti("Rahu Kaal", ryg["rahu_kaal"]),
            yamaganda=to_ti("Yamaganda", ryg["yamaganda"]),
            gulika=to_ti("Gulika", ryg["gulika"]),
            abhijit=to_ti("Abhijit", abhijit),
            choghadiya=ch_list
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/sun-moon", response_model=SunMoonResponse)
def get_sun_moon(
    date: date = Query(..., description="Date (YYYY-MM-DD)"),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    tz: str = Query("Asia/Kolkata")
):
    try:
        jd_start = get_jd_ut_for_date(date, tz)
        
        sunrise_jd = SunMoonCalculator.get_sunrise(jd_start, lat, lon)
        sunset_jd = SunMoonCalculator.get_sunset(jd_start, lat, lon)
        moonrise_jd = SunMoonCalculator.get_moonrise(jd_start, lat, lon)
        moonset_jd = SunMoonCalculator.get_moonset(jd_start, lat, lon)
        
        sunrise_dt = ephemeris.julian_day_to_datetime(sunrise_jd, tz) if sunrise_jd else None
        sunset_dt = ephemeris.julian_day_to_datetime(sunset_jd, tz) if sunset_jd else None
        moonrise_dt = ephemeris.julian_day_to_datetime(moonrise_jd, tz) if moonrise_jd else None
        moonset_dt = ephemeris.julian_day_to_datetime(moonset_jd, tz) if moonset_jd else None

        return SunMoonResponse(
            date=date,
            sunrise=sunrise_dt,
            sunset=sunset_dt,
            moonrise=moonrise_dt,
            moonset=moonset_dt
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
