from typing import List, Tuple, Dict
from app.core.sun_moon import SunMoonCalculator

class IntervalsCalculator:
    # 1-based indices of the 8 periods of daytime
    RAHU_KAAL_PARTS = {
        6: 8, # Sunday (0 is Monday, wait, Python weekday: 0=Mon, 6=Sun)
        0: 2, # Monday
        1: 7, # Tuesday
        2: 5, # Wednesday
        3: 6, # Thursday
        4: 4, # Friday
        5: 3, # Saturday
    }
    
    YAMAGANDA_PARTS = {
        6: 5,
        0: 4,
        1: 3,
        2: 2,
        3: 1,
        4: 7,
        5: 6,
    }
    
    GULIKA_PARTS = {
        6: 7,
        0: 6,
        1: 5,
        2: 4,
        3: 3,
        4: 2,
        5: 1,
    }

    CHOGHADIYA_NAMES = ["Udveg", "Char", "Labh", "Amrit", "Kaal", "Shubh", "Rog"]
    # Starting index in CHOGHADIYA_NAMES for day
    DAY_CHOGHADIYA_START = {
        6: 0, # Sunday: Udveg (0)
        0: 3, # Monday: Amrit (3)
        1: 6, # Tuesday: Rog (6)
        2: 2, # Wednesday: Labh (2)
        3: 5, # Thursday: Shubh (5)
        4: 1, # Friday: Char (1)
        5: 4, # Saturday: Kaal (4)
    }

    NIGHT_CHOGHADIYA_START = {
        6: 5, # Sunday Night: Shubh (5)
        0: 1, # Monday Night: Char (1)
        1: 4, # Tuesday Night: Kaal (4)
        2: 6, # Wednesday Night: Rog (6)
        3: 3, # Thursday Night: Amrit (3)
        4: 6, # Friday Night: Rog (6)
        5: 2, # Saturday Night: Labh (2)
    }

    @staticmethod
    def _get_interval(start_jd: float, end_jd: float, part: int, total_parts: int) -> Tuple[float, float]:
        """Get the specific part of an interval. part is 1-based."""
        duration = (end_jd - start_jd) / total_parts
        part_start = start_jd + (part - 1) * duration
        part_end = part_start + duration
        return part_start, part_end

    @classmethod
    def get_rahu_yamaganda_gulika(cls, sunrise_jd: float, sunset_jd: float, weekday: int) -> Dict[str, Tuple[float, float]]:
        """Returns Rahu Kaal, Yamaganda, and Gulika intervals as (start_jd, end_jd) pairs."""
        return {
            "rahu_kaal": cls._get_interval(sunrise_jd, sunset_jd, cls.RAHU_KAAL_PARTS[weekday], 8),
            "yamaganda": cls._get_interval(sunrise_jd, sunset_jd, cls.YAMAGANDA_PARTS[weekday], 8),
            "gulika": cls._get_interval(sunrise_jd, sunset_jd, cls.GULIKA_PARTS[weekday], 8),
        }

    @classmethod
    def get_abhijit_muhurat(cls, sunrise_jd: float, sunset_jd: float) -> Tuple[float, float]:
        """Abhijit Muhurat is the 8th of the 15 Muhurats of the day."""
        return cls._get_interval(sunrise_jd, sunset_jd, 8, 15)

    @classmethod
    def get_choghadiya(cls, sunrise_jd: float, sunset_jd: float, next_sunrise_jd: float, weekday: int) -> Dict[str, List[Dict]]:
        """Calculate Day and Night Choghadiya intervals."""
        day_choghadiya = []
        night_choghadiya = []

        # Day Choghadiya
        curr_idx = cls.DAY_CHOGHADIYA_START[weekday]
        for i in range(1, 9):
            start, end = cls._get_interval(sunrise_jd, sunset_jd, i, 8)
            day_choghadiya.append({
                "name": cls.CHOGHADIYA_NAMES[curr_idx],
                "start": start,
                "end": end,
                "is_day": True
            })
            curr_idx = (curr_idx + 1) % 7

        # Night Choghadiya
        curr_idx = cls.NIGHT_CHOGHADIYA_START[weekday]
        for i in range(1, 9):
            start, end = cls._get_interval(sunset_jd, next_sunrise_jd, i, 8)
            night_choghadiya.append({
                "name": cls.CHOGHADIYA_NAMES[curr_idx],
                "start": start,
                "end": end,
                "is_day": False
            })
            curr_idx = (curr_idx + 1) % 7

        return {"day": day_choghadiya, "night": night_choghadiya}
