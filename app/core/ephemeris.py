import swisseph as swe
from datetime import datetime
import pytz
from app.core.config import settings

class EphemerisError(Exception):
    pass

class EphemerisEngine:
    def __init__(self):
        # Set ephemeris path
        swe.set_ephe_path(settings.ephe_path)
        # Default Ayanamsha: Lahiri
        swe.set_sid_mode(swe.SIDM_LAHIRI)

    def set_ayanamsha(self, mode: int = swe.SIDM_LAHIRI):
        swe.set_sid_mode(mode)

    @staticmethod
    def datetime_to_julian_day(dt: datetime, tz_str: str) -> float:
        """
        Convert a datetime to Julian Day (UT) and Ephemeris Time (ET).
        Returns a tuple of (jd_ut, jd_et).
        """
        tz = pytz.timezone(tz_str)
        if dt.tzinfo is None:
            dt = tz.localize(dt)
        else:
            dt = dt.astimezone(tz)
            
        utc_dt = dt.astimezone(pytz.utc)
        year, month, day = utc_dt.year, utc_dt.month, utc_dt.day
        hour = utc_dt.hour + utc_dt.minute / 60.0 + utc_dt.second / 3600.0
        
        # julday takes (year, month, day, hour (UT), gregflag)
        # swisseph defaults to GREG_CAL which is correct for current dates
        jd_ut = swe.julday(year, month, day, hour)
        
        # Get delta-t directly
        delta_t = swe.deltat(jd_ut)
        jd_et = jd_ut + delta_t
        return jd_ut, jd_et

    @staticmethod
    def julian_day_to_datetime(jd_ut: float, tz_str: str) -> datetime:
        """
        Convert Julian Day (UT) back to a timezone-aware datetime.
        """
        year, month, day, hour_float = swe.revjul(jd_ut)
        hour = int(hour_float)
        minute_float = (hour_float - hour) * 60
        minute = int(minute_float)
        second = int((minute_float - minute) * 60)
        
        # Avoid 60 seconds edge case
        if second == 60:
            second = 59
            
        utc_dt = datetime(year, month, day, hour, minute, second, tzinfo=pytz.utc)
        tz = pytz.timezone(tz_str)
        return utc_dt.astimezone(tz)

    def get_planet_position(self, jd_ut: float, planet: int):
        """
        Get tropical position, we subtract ayanamsha to get sidereal position
        Flags: swe.FLG_SWIEPH (use swiss ephemeris files) | swe.FLG_SIDEREAL
        """
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
        try:
            res, _ = swe.calc_ut(jd_ut, planet, flags)
            return res
        except swe.Error as e:
            raise EphemerisError(f"Swiss Ephemeris error: {e}")

    def get_ayanamsha(self, jd_ut: float) -> float:
        """Get ayanamsha for a given Julian Day UT"""
        jd_et = jd_ut + swe.deltat(jd_ut)
        return swe.get_ayanamsa(jd_et)

ephemeris = EphemerisEngine()
