"""Unify predicate and function terms using an equation worklist.

Variables start with '?'. Tuples represent applications, and bare
strings without '?' are constants.
"""


def variable(term):
    return isinstance(term, str) and term.startswith("?")


def substitute(term, bindings):
    if isinstance(term, tuple):
        return (term[0], *(substitute(arg, bindings) for arg in term[1:]))
    if term in bindings:
        return substitute(bindings[term], bindings)
    return term


def occurs(name, term):
    return name == term or (
        isinstance(term, tuple) and any(occurs(name, arg) for arg in term[1:])
    )


def unify(left, right):
    bindings = {}
    equations = [(left, right)]
    while equations:
        a, b = (substitute(term, bindings) for term in equations.pop())
        if a == b:
            continue
        if variable(b) and not variable(a):
            a, b = b, a
        if variable(a):
            if occurs(a, b):
                return None, f"occurs check ({display(a)} in {display(b)})"
            bindings[a] = b
        elif isinstance(a, tuple) and isinstance(b, tuple):
            if a[0] != b[0] or len(a) != len(b):
                return None, "different symbols or arities"
            equations.extend(reversed(list(zip(a[1:], b[1:]))))
        else:
            return None, "different constants or term forms"

    return {name: substitute(term, bindings) for name, term in bindings.items()}, ""


def display(term):
    if isinstance(term, tuple):
        return f"{term[0]}({', '.join(display(arg) for arg in term[1:])})"
    return term.removeprefix("?")


if __name__ == "__main__":
    x, y = "?x", "?y"
    examples = (
        (("Knows", x, y), ("Knows", "Ram", "Sita")),
        (("P", ("f", x), y), ("P", ("f", "Ram"), "Sita")),
        (("P", x, x), ("P", "Ram", y)),
        (("P", ("f", x), ("g", y)), ("P", ("f", "Ram"), ("g", "Sita"))),
        (("P", x), ("P", ("f", x))),
    )
    for i, (left, right) in enumerate(examples, 1):
        print(f"{i}. {display(left)} and {display(right)}")
        mgu, reason = unify(left, right)
        if mgu is None:
            print("   Unification failed:", reason)
        else:
            pairs = ", ".join(
                f"{display(k)} = {display(v)}" for k, v in sorted(mgu.items())
            )
            print(f"   MGU: {{{pairs}}}")
