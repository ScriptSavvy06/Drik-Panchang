import swisseph as swe
from datetime import datetime
from app.core.ephemeris import ephemeris

class PanchangCalculator:
    
    @staticmethod
    def _normalize_angle(angle: float) -> float:
        """Normalize angle to 0-360 degrees."""
        return angle % 360.0

    @classmethod
    def get_sun_moon_longitudes(cls, jd_ut: float):
        """Get sidereal longitudes of Sun and Moon"""
        sun_pos = ephemeris.get_planet_position(jd_ut, swe.SUN)
        moon_pos = ephemeris.get_planet_position(jd_ut, swe.MOON)
        return sun_pos[0], moon_pos[0]

    @classmethod
    def calculate_tithi(cls, sun_lon: float, moon_lon: float) -> int:
        """
        Calculate Tithi.
        1 Tithi = 12 degrees of difference between Moon and Sun longitudes.
        Returns: 1 to 30. (1-15 is Shukla Paksha, 16-30 is Krishna Paksha)
        """
        diff = cls._normalize_angle(moon_lon - sun_lon)
        tithi = int(diff / 12.0) + 1
        return tithi

    @classmethod
    def calculate_nakshatra(cls, moon_lon: float) -> int:
        """
        Calculate Nakshatra.
        1 Nakshatra = 13 degrees 20 minutes (13.333333 degrees) of Moon longitude.
        Returns: 1 to 27.
        """
        nakshatra = int(moon_lon / (360.0 / 27.0)) + 1
        return nakshatra

    @classmethod
    def calculate_yoga(cls, sun_lon: float, moon_lon: float) -> int:
        """
        Calculate Yoga.
        1 Yoga = 13 degrees 20 minutes (13.333333 degrees) of sum of Sun and Moon longitudes.
        Returns: 1 to 27.
        """
        total = cls._normalize_angle(sun_lon + moon_lon)
        yoga = int(total / (360.0 / 27.0)) + 1
        return yoga

    @classmethod
    def calculate_karana(cls, sun_lon: float, moon_lon: float) -> int:
        """
        Calculate Karana.
        1 Karana = 6 degrees of difference between Moon and Sun longitudes (half a Tithi).
        Returns: 1 to 60.
        """
        diff = cls._normalize_angle(moon_lon - sun_lon)
        karana = int(diff / 6.0) + 1
        return karana

    @classmethod
    def find_element_end_time(cls, start_jd: float, element_type: str, current_val: int) -> float:
        """
        Finds the exact JD UT when a Tithi, Nakshatra, Yoga, or Karana ends.
        Uses a quick step-by-step search, since they last approx 1 day or half day.
        """
        # Define step size and target advance
        if element_type == 'karana':
            step = 0.25 # 6 hours roughly
        else:
            step = 0.5 # 12 hours roughly

        jd = start_jd
        # Move forward until value changes
        # Max search: 2 days
        for _ in range(48): # 2 days / 1 hour steps if needed, but we use a dynamic approach
            sun_lon, moon_lon = cls.get_sun_moon_longitudes(jd)
            if element_type == 'tithi':
                val = cls.calculate_tithi(sun_lon, moon_lon)
            elif element_type == 'nakshatra':
                val = cls.calculate_nakshatra(moon_lon)
            elif element_type == 'yoga':
                val = cls.calculate_yoga(sun_lon, moon_lon)
            elif element_type == 'karana':
                val = cls.calculate_karana(sun_lon, moon_lon)
            
            if val != current_val:
                # We crossed the boundary. Go back and do fine search
                jd -= step
                break
            jd += step
            
        # Fine search (bisection or small steps)
        # Let's do 1-minute steps for the last window (step hours)
        # step is in days, so step * 24 * 60 minutes
        minutes = int(step * 24 * 60)
        fine_jd = jd
        for _ in range(minutes + 60): # buffer of 1 hour
            fine_jd += 1.0 / 1440.0 # 1 minute
            sun_lon, moon_lon = cls.get_sun_moon_longitudes(fine_jd)
            if element_type == 'tithi':
                val = cls.calculate_tithi(sun_lon, moon_lon)
            elif element_type == 'nakshatra':
                val = cls.calculate_nakshatra(moon_lon)
            elif element_type == 'yoga':
                val = cls.calculate_yoga(sun_lon, moon_lon)
            elif element_type == 'karana':
                val = cls.calculate_karana(sun_lon, moon_lon)
                
            if val != current_val:
                return fine_jd
                
        return fine_jd
