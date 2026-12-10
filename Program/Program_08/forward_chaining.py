"""Derive ground facts using single-variable unary Horn rules."""

# Each rule stores its premise predicates and conclusion predicate.
RULES = (
    (("Fever", "Cough"), "Flu"),
    (("Infection",), "Fever"),
    (("SoreThroat",), "Cough"),
)
FACTS = {("Infection", "Ravi"), ("SoreThroat", "Ravi")}
GOAL = ("Flu", "Ravi")


def show(fact):
    return f"{fact[0]}({fact[1]})"


def forward_chain(facts, rules, goal, trace=print):
    known = set(facts)
    people = sorted({person for _, person in known})
    while goal not in known:
        previous_count = len(known)
        for premises, conclusion in rules:
            for person in people:
                required = [(predicate, person) for predicate in premises]
                derived = (conclusion, person)
                if derived not in known and all(f in known for f in required):
                    known.add(derived)
                    trace(f"{' + '.join(map(show, required))} -> {show(derived)}")
        if len(known) == previous_count:
            break
    return goal in known


if __name__ == "__main__":
    print("Forward chaining")
    print("Known facts:", ", ".join(map(show, sorted(FACTS))))
    print("Goal:", show(GOAL))
    print("Goal established:", forward_chain(FACTS, RULES, GOAL))
