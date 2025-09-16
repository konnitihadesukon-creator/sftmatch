from fastapi import APIRouter
from .schemas import AutoAssignRequest, AutoAssignResponse, Assignment
from collections import defaultdict

router = APIRouter()

SAMPLE_REQUEST = {
    "users": ["u1", "u2", "u3"],
    "preferences": {
        "u1": {"2025-09-20": "available", "2025-09-21": "unknown"},
        "u2": {"2025-09-20": "available", "2025-09-21": "available"},
        "u3": {"2025-09-20": "unknown", "2025-09-21": "available"}
    },
    "slots": [
        {"slot_id": "s1", "site_id": "A", "date": "2025-09-20", "required": 2},
        {"slot_id": "s2", "site_id": "B", "date": "2025-09-21", "required": 2}
    ],
    "fixed_assignments": [
        {"slot_id": "s1", "user_id": "u1", "admin_pinned": True}
    ],
    "priority_wishes": [
        {"slot_id": "s2", "user_id": "u2", "priority_tag": "優先"}
    ]
}

@router.get('/auto-assign')
def auto_assign_get_info():
    return {
        "usage": "POST this endpoint with AutoAssignRequest JSON to compute assignments.",
        "sample_endpoint": "/v1/auto-assign/sample",
        "docs": "/docs"
    }

@router.get('/auto-assign/sample')
def auto_assign_sample():
    return SAMPLE_REQUEST

@router.post('/auto-assign', response_model=AutoAssignResponse)
def auto_assign(req: AutoAssignRequest):
    # 1) 固定割当は最優先で確定
    assigned = defaultdict(list)  # slot_id -> [user_ids]
    user_load = defaultdict(int)

    for a in req.fixed_assignments:
        assigned[a.slot_id].append(a.user_id)
        user_load[a.user_id] += 1

    # priority wishes: 可能な限り採用（ハード優先、重複/定員超過は避ける）
    for a in req.priority_wishes:
        if a.user_id not in assigned[a.slot_id]:
            if len(assigned[a.slot_id]) < _slot_required(req, a.slot_id):
                assigned[a.slot_id].append(a.user_id)
                user_load[a.user_id] += 1

    # 2) 欠員を公平性重視で補完
    # スロットごとに、候補者=available>unknown>（unavailableは除外）
    # 負荷が少ないユーザーから充足
    pref = req.preferences
    users = req.users

    # スロット順序はそのまま、必要なら日付/サイトでソート可
    for slot in req.slots:
        need = slot.required - len(assigned[slot.slot_id])
        if need <= 0:
            continue
        # 候補者を評価
        cands = []
        for u in users:
            # 既にこのslotに入っていない、同日重複などの判定はシンプルに省略（MVP簡易）
            day = str(slot.date)
            st = pref.get(u, {}).get(day, 'unknown')
            if st == 'unavailable':
                continue
            score = 1.0 if st == 'available' else 0.2  # unknown は低スコア
            cands.append((u, score, user_load[u]))
        # 公平性: user_loadが少ない順、同一ならscore高い順
        cands.sort(key=lambda x: (x[2], -x[1]))
        for u, _, _ in cands:
            if need <= 0:
                break
            if u not in assigned[slot.slot_id]:
                assigned[slot.slot_id].append(u)
                user_load[u] += 1
                need -= 1

    # 出力整形
    res_assign = []
    for slot in req.slots:
        for u in assigned[slot.slot_id]:
            res_assign.append(Assignment(slot_id=slot.slot_id, user_id=u))
    unfilled = []
    for slot in req.slots:
        if len(assigned[slot.slot_id]) < slot.required:
            unfilled.append(slot.slot_id)

    notes = 'fairness-first heuristic: admin priority fixed first, then fill by lowest load, then preference.'
    return AutoAssignResponse(assignments=res_assign, unfilled_slots=unfilled, notes=notes)


def _slot_required(req: AutoAssignRequest, slot_id: str) -> int:
    for s in req.slots:
        if s.slot_id == slot_id:
            return s.required
    return 0
