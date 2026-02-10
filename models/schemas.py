from pydantic import BaseModel
from typing import List, Optional
class ForecastDay(BaseModel):
    day: str
    temp_min: float
    temp_max: float
    description: str
    icon: str
class SaveRecord(BaseModel):
    city: str
    country: str
    lat: float
    lon: float
    temp: float
    feels_like: float
    description: str
    humidity: int
    pressure: int
    wind_speed: float
    icon: str
    forecast: Optional[List[ForecastDay]] = []
