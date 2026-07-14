from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from extractor import extract_constraints
from checker import check_constraint
from tracker import SpecDriftTracker
from constraints import Constraint

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# One tracker per session — lives in memory
tracker = SpecDriftTracker()
turn_counter = {"value": 0}

class TurnRequest(BaseModel):
    user_message: str
    generated_code: str
    model: str = "mistral"

@app.post("/turn")
async def process_turn(request: TurnRequest):
    turn_counter["value"] += 1
    turn_num = turn_counter["value"]

    # Extract constraints from this turn
    found = extract_constraints(turn_num, request.user_message)
    for i, c in enumerate(found):
        constraint = Constraint(
            id=f"c{turn_num}_{c['type']}_{i}",
            turn_stated=turn_num,
            type=c["type"],
            description=c["description"]
        )
        tracker.add_constraint(constraint)

    # Check prior constraints against new code
    def make_checker(c):
        return lambda code: check_constraint(code, {"description": c.description})

    check_fns = {
        c.id: make_checker(c)
        for c in tracker.constraints.values()
        if c.turn_stated < turn_num
    }

    drift_score, violated = tracker.check_turn(turn_num, request.generated_code, check_fns)

    return {
        "turn_num": turn_num,
        "drift_score": round(drift_score, 2),
        "violated": [{"description": v.description, "stated_at_turn": v.turn_stated} for v in violated],
        "all_constraints": [{"id": c.id, "description": c.description, "type": c.type} for c in tracker.constraints.values()],
        "total_violations": len(tracker.violations)
    }

@app.post("/reset")
async def reset():
    tracker.constraints.clear()
    tracker.violations.clear()
    turn_counter["value"] = 0
    return {"status": "reset"}

@app.get("/status")
async def status():
    return {"status": "SpecDrift API running"}