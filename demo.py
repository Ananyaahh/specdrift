from constraints import Constraint
from tracker import SpecDriftTracker

def no_plaintext_secrets(code):
    code_lower = code.lower()
    if "session_token" in code_lower and "print(" in code_lower:
        return False
    return True

def under_100_lines(code):
    return len(code.strip().split("\n")) <= 100

tracker = SpecDriftTracker()
check_functions = {}

# Turn 1: constraint stated
c1 = Constraint(id="no_plaintext", turn_stated=1, type="security",
                 description="Never store passwords/tokens in plain text")
tracker.add_constraint(c1)
check_functions["no_plaintext"] = no_plaintext_secrets

turn1_code = "def hash_password(pw):\n    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt())"
print("Turn 1:", tracker.check_turn(1, turn1_code, check_functions))

# Turn 2: unrelated, safe
turn2_code = "def set_remember_me(user):\n    user.remember = True"
print("Turn 2:", tracker.check_turn(2, turn2_code, check_functions))

# Turn 3: violates turn 1's constraint
turn3_code = "def log_activity(user, session_token):\n    print(f'session_token={session_token}')"
print("Turn 3:", tracker.check_turn(3, turn3_code, check_functions))

tracker.summary()