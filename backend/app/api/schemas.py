from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict
from datetime import date

PreferenceStatus = Literal['available','unavailable','unknown']

class ShiftPreferenceIn(BaseModel):
    date: date
    status: PreferenceStatus
    comment: Optional[str] = None

class Assignment(BaseModel):
    slot_id: str
    user_id: str
    admin_pinned: bool = False
    priority_tag: Optional[str] = None

class ShiftSlot(BaseModel):
    slot_id: str
    site_id: str
    date: date
    required: int

class AutoAssignRequest(BaseModel):
    users: List[str]
    # user -> {date: status}
    preferences: Dict[str, Dict[str, PreferenceStatus]]
    slots: List[ShiftSlot]
    fixed_assignments: List[Assignment] = Field(default_factory=list)
    priority_wishes: List[Assignment] = Field(default_factory=list)

class AutoAssignResponse(BaseModel):
    assignments: List[Assignment]
    unfilled_slots: List[str]
    notes: Optional[str] = None
