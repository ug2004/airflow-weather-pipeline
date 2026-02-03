"""SQLAlchemy models."""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from .database import Base

class WeatherData(Base):
    """Weather data model."""
    __tablename__ = "weather_data"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String, index=True)
    country = Column(String)
    temperature = Column(Float)
    feels_like = Column(Float)
    temp_min = Column(Float)
    temp_max = Column(Float)
    pressure = Column(Integer)
    humidity = Column(Integer)
    weather_main = Column(String)
    weather_description = Column(String)
    wind_speed = Column(Float)
    clouds = Column(Integer)
    temp_category = Column(String)
    comfort_index = Column(Float)
    is_comfortable = Column(Boolean)
    timestamp = Column(DateTime, index=True)
    fetched_at = Column(DateTime)
    processed_at = Column(DateTime)
    created_at = Column(DateTime)
