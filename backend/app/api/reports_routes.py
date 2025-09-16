from fastapi import APIRouter
from typing import Optional
from pydantic import BaseModel

router = APIRouter()

_reports = []

class ReportIn(BaseModel):
    user_id: str
    date: str
    site_id: Optional[str] = None
    pay_type: str  # unit | per_diem
    total_amount: int
    notes: Optional[str] = None

@router.post('/reports')
def create_report(report: ReportIn):
    _reports.append(report.model_dump())
    return {"ok": True}

@router.get('/reports/summary/{user_id}/{month}')
def report_summary(user_id: str, month: str):
    items = [r for r in _reports if r['user_id']==user_id and r['date'].startswith(month)]
    total = sum(r['total_amount'] for r in items)
    count = len(items)
    avg = total / count if count else 0
    return {"user_id": user_id, "month": month, "total": total, "count": count, "avg": avg}
