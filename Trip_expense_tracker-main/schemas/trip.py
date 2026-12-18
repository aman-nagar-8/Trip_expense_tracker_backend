from pydantic import BaseModel,Field
from typing import Optional
from datetime import date


class TripCreate(BaseModel):
    
    trip_name : str
    start_from : str
    trip_des : str
    trip_budget : float = Field(gt=0)
    start_date: date
    end_date: date
    
class TripUpdate(BaseModel):
    trip_name: Optional[str] = None
    trip_des: Optional[str] = None
    trip_budget: Optional[float] = Field(default=None, gt=0)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    

    