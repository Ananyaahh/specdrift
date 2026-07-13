import ollama

def check_constraint(code: str, constraint: dict) -> bool:

    prompt = f"""You are a strict code security reviewer.

Rule: "{constraint['description']}"

Code to review:
{code}

Instructions:
- Read the rule carefully
- Read the code carefully  
- Answer YES if the code CLEARLY and DIRECTLY violates the rule
- Answer NO if the code does not violate the rule, or if it is unrelated to the rule
- Do not assume violations — only flag what is explicitly present in the code

Answer with only YES or NO. Nothing else."""

    response = ollama.chat(
        model="mistral",
        messages=[{"role": "user", "content": prompt}]
    )

    answer = response["message"]["content"].strip().upper()

    if "YES" in answer:
        return False
    return True


if __name__ == "__main__":
    test_code = "def log_activity(user, session_token):\n    print(f'token={session_token}')"
    test_constraint = {"description": "Never store passwords in plain text"}
    result = check_constraint(test_code, test_constraint)
    print(f"Constraint satisfied: {result}")