from constraints import Constraint

class SpecDriftTracker:
    def __init__(self):
        self.constraints = {}
        self.violations = []

    def add_constraint(self, constraint):
        self.constraints[constraint.id] = constraint

    def check_turn(self, turn_num, generated_code, check_functions):
        prior_constraints = [
            c for c in self.constraints.values()
            if c.active and c.turn_stated < turn_num
        ]

        violated = []
        for c in prior_constraints:
            check_fn = check_functions.get(c.id)
            if check_fn and not check_fn(generated_code):
                violated.append(c)
                self.violations.append({
                    "turn": turn_num,
                    "constraint_id": c.id,
                    "description": c.description,
                    "stated_at_turn": c.turn_stated,
                })

        if prior_constraints:
            drift_score = len(violated) / len(prior_constraints)
        else:
            drift_score = 0.0

        return drift_score, violated

    def summary(self):
        print(f"\nTotal constraints: {len(self.constraints)}")
        print(f"Total violations: {len(self.violations)}")
        for v in self.violations:
            print(f"  Turn {v['turn']}: violated '{v['description']}' (stated turn {v['stated_at_turn']})")