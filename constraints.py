from dataclasses import dataclass

@dataclass
class Constraint:
    id: str
    turn_stated: int
    type: str
    description: str
    active: bool = True


