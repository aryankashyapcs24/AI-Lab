"""Prove a ground query by searching single-variable unary Horn rules."""

RULES = (
    (("Fever", "Cough"), "Flu"),
    (("Infection",), "Fever"),
    (("SoreThroat",), "Cough"),
)
FACTS = {("Infection", "Ravi"), ("SoreThroat", "Ravi")}
GOAL = ("Flu", "Ravi")


def show(fact):
    return f"{fact[0]}({fact[1]})"


def backward_chain(facts, rules, goal, trace=print):
    def prove(fact, active):
        indent = "  " * len(active)
        trace(f"{indent}Prove {show(fact)}")
        if fact in facts:
            trace(f"{indent}  Given fact")
            return True
        if fact in active:
            trace(f"{indent}  Cycle, backtracking")
            return False

        predicate, person = fact
        for premises, conclusion in rules:
            if predicate == conclusion:
                required = [(name, person) for name in premises]
                trace(f"{indent}  Need {' and '.join(map(show, required))}")
                if all(prove(item, active | {fact}) for item in required):
                    trace(f"{indent}  Established {show(fact)}")
                    return True
        trace(f"{indent}  Could not establish {show(fact)}")
        return False

    return prove(goal, set())


if __name__ == "__main__":
    print("Backward chaining")
    print("Known facts:", ", ".join(map(show, sorted(FACTS))))
    print("Goal established:", backward_chain(FACTS, RULES, GOAL))
