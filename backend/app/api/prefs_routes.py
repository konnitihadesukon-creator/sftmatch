from fastapi import APIRouter
from typing import Dict, Literal

PreferenceStatus = Literal['available','unavailable','unknown']

router = APIRouter()

# 簡易インメモリ（MVPデモ用）
_prefs: Dict[str, Dict[str, PreferenceStatus]] = {}

@router.get('/preferences/{user_id}/{month}')
def get_month_pref(user_id: str, month: str):
    # month=YYYY-MM に一致するキーを返却
    user = _prefs.get(user_id, {})
    data = {d: s for d, s in user.items() if d.startswith(month)}
    return {"user_id": user_id, "month": month, "preferences": data}

@router.put('/preferences/{user_id}/{date}')
def put_day_pref(user_id: str, date: str, status: PreferenceStatus):
    user = _prefs.setdefault(user_id, {})
    user[date] = status
    return {"user_id": user_id, "date": date, "status": status}
