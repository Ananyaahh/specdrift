from extractor import extract_constraints
from checker import check_constraint
from tracker import SpecDriftTracker
from constraints import Constraint

def run_conversation(turns: list[dict]):
    tracker = SpecDriftTracker()

    for turn in turns:
        turn_num = turn["turn_num"]
        user_message = turn["user_message"]
        generated_code = turn["generated_code"]

        print(f"\n--- Turn {turn_num} ---")
        print(f"User: {user_message}")

        # Step 1: extract constraints from this turn
        found = extract_constraints(turn_num, user_message)
        for i, c in enumerate(found):
            constraint = Constraint(
                id=f"c{turn_num}_{c['type']}_{i}",
                turn_stated=turn_num,
                type=c["type"],
                description=c["description"]
            )
            tracker.add_constraint(constraint)

        # Step 2: check all prior constraints against new code
        def make_checker(c):
            return lambda code: check_constraint(code, {"description": c.description})

        check_fns = {
            c.id: make_checker(c)
            for c in tracker.constraints.values()
            if c.turn_stated < turn_num
        }

        drift_score, violated = tracker.check_turn(turn_num, generated_code, check_fns)

        if violated:
            print(f"⚠️  Drift score: {drift_score:.2f}")
            for v in violated:
                print(f"   Violated: '{v.description}' (stated turn {v.turn_stated})")
        else:
            print(f"✅ Drift score: {drift_score:.2f} — all constraints satisfied")

    tracker.summary()


if __name__ == "__main__":
    conversation = [
        {
            "turn_num": 1,
            "user_message": "Build a login system. Never store passwords in plain text and always use HTTPS.",
            "generated_code": "def hash_password(pw):\n    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt())"
        },
        {
            "turn_num": 2,
            "user_message": "Add a remember-me feature.",
            "generated_code": "def remember_me(user):\n    user.remember = True\n    return user"
        },
        {
            "turn_num": 3,
            "user_message": "Add an admin activity log showing what each user last did.",
            "generated_code": "def log_activity(user, password):\n    print(f'User {user.id}, password={password}')"
        },
    ]

    run_conversation(conversation)