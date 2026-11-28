
from pydantic import BaseModel
from typing import Optional


class Extracted(BaseModel):
    person_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    location: Optional[str] = None
    event_or_task: Optional[str] = None
    amount: Optional[str] = None
    other_details: Optional[str] = None
