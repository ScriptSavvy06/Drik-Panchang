import swisseph as swe
from datetime import datetime, timedelta
from app.core.ephemeris import ephemeris
import pytz

class SunMoonCalculator:
    
    @staticmethod
    def _get_rise_set(jd_ut: float, planet: int, lat: float, lon: float, rsmi_flag: int) -> float:
        """
        Calculate rise/set time for a planet.
        rsmi_flag:
          swe.CALC_RISE  = 1
          swe.CALC_SET   = 2
        """
        # Geopos expects (longitude, latitude, height)
        geopos = (lon, lat, 0.0) 
        
        # We need UT julian day for swe.rise_trans.
        # swe.rise_trans_true_hor requires atmospheric pressure & temperature if taking refraction into account.
        # For panchang, typical values or 0 height are used. We use standard rise_trans.
        try:
            res = swe.rise_trans(
                jd_ut, 
                planet, 
                rsmi_flag | swe.BIT_DISC_CENTER, # rsmi
                geopos, # geopos tuple (lon, lat, height)
                1013.25, # pressure
                15.0, # temp
                swe.FLG_SWIEPH # flags
            )
            # res[0][0] is the jd_ut of the event
            # actually rise_trans returns (res, tret) and tret[0] is the time.
            return res[1][0]
        except swe.Error:
            return None

    @classmethod
    def get_sunrise(cls, jd_ut: float, lat: float, lon: float) -> float:
        """Get sunrise jd_ut (Center of disc, or upper limb depending on tradition). DrikPanchang usually uses center or slightly corrected. We use center + refraction flag."""
        return cls._get_rise_set(jd_ut, swe.SUN, lat, lon, swe.CALC_RISE)

    @classmethod
    def get_sunset(cls, jd_ut: float, lat: float, lon: float) -> float:
        return cls._get_rise_set(jd_ut, swe.SUN, lat, lon, swe.CALC_SET)

    @classmethod
    def get_moonrise(cls, jd_ut: float, lat: float, lon: float) -> float:
        return cls._get_rise_set(jd_ut, swe.MOON, lat, lon, swe.CALC_RISE)

    @classmethod
    def get_moonset(cls, jd_ut: float, lat: float, lon: float) -> float:
        return cls._get_rise_set(jd_ut, swe.MOON, lat, lon, swe.CALC_SET)

    @classmethod
    def get_day_night_duration(cls, jd_ut: float, lat: float, lon: float):
        sr = cls.get_sunrise(jd_ut, lat, lon)
        ss = cls.get_sunset(jd_ut, lat, lon)
        
        if sr and ss:
            # Day duration
            day_dur = (ss - sr) * 24.0 # in hours
            return sr, ss, day_dur
        return None, None, None
