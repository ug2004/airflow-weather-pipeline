"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class WeatherBase(BaseModel):
    """Base weather data schema."""
    city: str
    country: Optional[str]
    temperature: float
    humidity: int
    weather_description: str
    
class WeatherResponse(WeatherBase):
    """Weather data response schema."""
    id: int
    feels_like: Optional[float]
    temp_min: Optional[float]
    temp_max: Optional[float]
    pressure: Optional[int]
    weather_main: Optional[str]
    wind_speed: Optional[float]
    clouds: Optional[int]
    temp_category: Optional[str]
    comfort_index: Optional[float]
    is_comfortable: Optional[bool]
    timestamp: datetime
    
    class Config:
        from_attributes = True

class CityStats(BaseModel):
    """City statistics schema."""
    city: str
    avg_temperature: float
    min_temperature: float
    max_temperature: float
    avg_humidity: float
    record_count: int

class DashboardStats(BaseModel):
    """Dashboard statistics schema."""
    total_records: int
    cities_count: int
    avg_temperature: float
    comfortable_cities: int
    last_update: datetime
