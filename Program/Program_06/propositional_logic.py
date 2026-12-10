"""Evaluate connectives and check entailment by enumerating models."""
from itertools import product


def implies(p, q):
    return not p or q


def row(values, widths):
    cells = (str(value).ljust(width) for value, width in zip(values, widths))
    return "  ".join(cells).rstrip()


def bits(values, widths):
    return row(("T" if value else "F" for value in values), widths)


def show_connectives():
    titles = ("P", "Q", "!P", "!Q", "P&Q", "P|Q", "P->Q", "Q->P", "P<->Q")
    widths = tuple(map(len, titles))
    print(row(titles, widths))
    for p, q in product((False, True), repeat=2):
        values = (p, q, not p, not q, p and q, p or q,
                  implies(p, q), implies(q, p), p == q)
        print(bits(values, widths))


def check_entailment(atoms, knowledge, query, show=False):
    counterexample = None
    for values in product((False, True), repeat=len(atoms)):
        model = dict(zip(atoms, values))
        holds = all(sentence(model) for sentence in knowledge)
        result = query(model)
        if show:
            print(bits((*values, holds, result), (1, 1, 1, 2, 1)))
        if holds and not result and counterexample is None:
            counterexample = model
    return counterexample is None, counterexample


def demonstrate(a, b, c, check_negative=False):
    print(f"\nA = {a}, B = {b}, C = {c}")
    print("KB: A -> B, B -> C, A")
    knowledge = (lambda m: implies(m["A"], m["B"]),
                 lambda m: implies(m["B"], m["C"]), lambda m: m["A"])
    print(row(("A", "B", "C", "KB", "C"), (1, 1, 1, 2, 1)))
    entails, _ = check_entailment("ABC", knowledge, lambda m: m["C"], True)
    print(f"KB entails C: {entails}")
    if check_negative:
        entails, witness = check_entailment(
            "ABC", knowledge, lambda m: not m["C"]
        )
        print(f"KB entails !C: {entails}. Countermodel: {witness}")


if __name__ == "__main__":
    show_connectives()
    demonstrate("Rain", "Wet road", "Accident", check_negative=True)
    demonstrate("Studies", "Passes", "Receives degree")
