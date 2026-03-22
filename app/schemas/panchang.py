from datetime import date as dt_date, datetime as dt_datetime
from pydantic import BaseModel, Field
from typing import Optional, List

class LocationInput(BaseModel):
    lat: float = Field(..., ge=-90, le=90, description="Latitude of the location")
    lon: float = Field(..., ge=-180, le=180, description="Longitude of the location")
    tz: str = Field(default="Asia/Kolkata", description="IANA Timezone (e.g., Asia/Kolkata)")

class BaseDateLocationInput(LocationInput):
    date: dt_date = Field(..., description="Date for calculation (YYYY-MM-DD)")

class BaseDatetimeLocationInput(LocationInput):
    datetime: dt_datetime = Field(..., description="Datetime for calculation (YYYY-MM-DDTHH:MM:SS)")

class PanchangElement(BaseModel):
    name: str # e.g., Pratipada, Ashwini, Vishkumbha
    number: int
    end_time: Optional[dt_datetime] = None

class DailyPanchangResponse(BaseModel):
    date: dt_date
    tithi: PanchangElement
    nakshatra: PanchangElement
    yoga: PanchangElement
    karana: PanchangElement
    sunrise: Optional[dt_datetime]
    sunset: Optional[dt_datetime]
    moonrise: Optional[dt_datetime]
    moonset: Optional[dt_datetime]
    ayanamsha: float

class PlanetPosition(BaseModel):
    name: str
    longitude: float
    latitude: float
    speed: float
    retrograde: bool
    sign: int # 1 to 12

class PlanetPositionsResponse(BaseModel):
    datetime: dt_datetime
    ayanamsha: float
    planets: List[PlanetPosition]

class TimeInterval(BaseModel):
    name: str
    start_time: dt_datetime
    end_time: dt_datetime

class IntervalsResponse(BaseModel):
    date: dt_date
    rahu_kaal: TimeInterval
    yamaganda: TimeInterval
    gulika: TimeInterval
    abhijit: Optional[TimeInterval]
    choghadiya: List[TimeInterval]

class SunMoonResponse(BaseModel):
    date: dt_date
    sunrise: Optional[dt_datetime]
    sunset: Optional[dt_datetime]
    moonrise: Optional[dt_datetime]
    moonset: Optional[dt_datetime]
