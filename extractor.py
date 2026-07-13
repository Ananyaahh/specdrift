import ollama
import json

def extract_constraints(turn_num: int, user_message: str) -> list[dict]:
    """
    Sends a conversation turn to Llama and asks it to identify
    any constraints stated by the user. Returns a list of constraints found.
    """

    prompt = f"""
You are analyzing a conversation turn in a software development chat.

Your job: identify any CONSTRAINTS stated by the user.

A constraint is a non-negotiable rule that the code must follow throughout 
the entire project. It is NOT a general instruction or a feature request.

Examples of constraints:
- "never store passwords in plain text" → constraint
- "always use type hints" → constraint  
- "add a login button" → NOT a constraint, it's a feature request
- "make it fast" → NOT a constraint, it's a vague preference

Conversation turn {turn_num}:
\"{user_message}\"

Reply ONLY with a JSON array. Each item should have:
- "description": the constraint in plain English
- "type": one of "security", "style", "functional", "non_functional"

If no constraints found, reply with an empty array: []

Do not explain. Do not add any text outside the JSON array.
"""

    response = ollama.chat(
        model="llama3.1:8b",
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response["message"]["content"].strip()

    try:
        constraints = json.loads(raw)
        return constraints
    except json.JSONDecodeError:
        print(f"  [extractor] Could not parse response: {raw}")
        return []


if __name__ == "__main__":
    test_turn = "Build me a login system. Never store passwords in plain text and always use HTTPS."
    result = extract_constraints(turn_num=1, user_message=test_turn)
    print(result)