from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from extractor import extract_constraints
from checker import check_constraint
from tracker import SpecDriftTracker
from constraints import Constraint
import ollama

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

tracker = SpecDriftTracker()
turn_counter = {"value": 0}
conversation_history = []

class MessageRequest(BaseModel):
    user_message: str
    model: str = "mistral"

@app.post("/chat")
async def chat(request: MessageRequest):
    turn_counter["value"] += 1
    turn_num = turn_counter["value"]

    # Add user message to history
    conversation_history.append({
        "role": "user",
        "content": request.user_message
    })

    # Step 1: chosen model generates code response
    response = ollama.chat(
        model=request.model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert coding assistant. When asked to build something, always respond with working code. Keep responses concise and focused on code."
            }
        ] + conversation_history
    )

    generated_response = response["message"]["content"]

    # Add assistant response to history
    conversation_history.append({
        "role": "assistant",
        "content": generated_response
    })

    # Step 2: extract constraints from user message
    found = extract_constraints(turn_num, request.user_message)
    for i, c in enumerate(found):
        constraint = Constraint(
            id=f"c{turn_num}_{c['type']}_{i}",
            turn_stated=turn_num,
            type=c["type"],
            description=c["description"]
        )
        tracker.add_constraint(constraint)

    # Step 3: check prior constraints against generated code
    def make_checker(c):
        return lambda code: check_constraint(code, {"description": c.description})

    check_fns = {
        c.id: make_checker(c)
        for c in tracker.constraints.values()
        if c.turn_stated < turn_num
    }

    drift_score, violated = tracker.check_turn(
        turn_num, generated_response, check_fns
    )

    return {
        "turn_num": turn_num,
        "model": request.model,
        "user_message": request.user_message,
        "generated_response": generated_response,
        "drift_score": round(drift_score, 2),
        "violated": [
            {
                "description": v.description,
                "stated_at_turn": v.turn_stated,
                "type": v.type
            } for v in violated
        ],
        "all_constraints": [
            {
                "id": c.id,
                "description": c.description,
                "type": c.type,
                "turn_stated": c.turn_stated
            } for c in tracker.constraints.values()
        ],
        "total_violations": len(tracker.violations)
    }

@app.post("/reset")
async def reset():
    tracker.constraints.clear()
    tracker.violations.clear()
    turn_counter["value"] = 0
    conversation_history.clear()
    return {"status": "reset"}

@app.get("/status")
async def status():
    return {
        "status": "running",
        "models": ["mistral", "llama3.1:8b", "qwen2.5-coder"],
        "turns": turn_counter["value"],
        "constraints": len(tracker.constraints),
        "violations": len(tracker.violations)
    }