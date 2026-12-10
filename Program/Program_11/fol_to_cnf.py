"""Convert closed first-order formulas to clauses by Skolemization.

Formulas are tuples (operator, operands...). Arguments of atoms are
strings or function tuples. Variables have a '?' prefix.
"""
from itertools import count
from textwrap import fill


def atom(name, *terms):
    return ("atom", name, *terms)


def remove_arrows(formula):
    op, *args = formula
    if op == "atom":
        return formula
    if op in ("forall", "exists"):
        var, body = args
        return op, var, remove_arrows(body)
    parts = [remove_arrows(arg) for arg in args]
    if op in ("implies", "iff"):
        a, b = parts
        forward = ("or", ("not", a), b)
        if op == "implies":
            return forward
        return "and", forward, ("or", ("not", b), a)
    return op, *parts


def nnf(formula, negate=False):
    op, *args = formula
    if op == "atom":
        return ("not", formula) if negate else formula
    if op == "not":
        return nnf(args[0], not negate)
    if op in ("forall", "exists"):
        var, body = args
        dual = {"forall": "exists", "exists": "forall"}
        return (dual[op] if negate else op), var, nnf(body, negate)
    dual = {"and": "or", "or": "and"}
    return (dual[op] if negate else op), *(nnf(part, negate) for part in args)


def substitute(term, names):
    if isinstance(term, tuple):
        return term[0], *(substitute(arg, names) for arg in term[1:])
    return names.get(term, term)


def rewrite_atom(formula, names):
    _, predicate, *terms = formula
    return atom(predicate, *(substitute(term, names) for term in terms))


def standardize(formula, fresh, names):
    op, *args = formula
    if op == "atom":
        return rewrite_atom(formula, names)
    if op in ("forall", "exists"):
        var, body = args
        name = next(fresh)
        return op, name, standardize(body, fresh, {**names, var: name})
    return op, *(standardize(part, fresh, names) for part in args)


def skolemize(formula, fresh, universals=(), names=None):
    if names is None:
        names = {}
    op, *args = formula
    if op == "atom":
        return rewrite_atom(formula, names)
    if op == "forall":
        var, body = args
        return op, var, skolemize(body, fresh, (*universals, var), names)
    if op == "exists":
        var, body = args
        symbol = next(fresh)
        term = (symbol, *universals) if universals else symbol
        return skolemize(body, fresh, universals, {**names, var: term})
    return op, *(skolemize(part, fresh, universals, names) for part in args)


def clauses(formula):
    op, *args = formula
    if op == "forall":
        return clauses(args[1])
    if op in ("atom", "not"):
        return [(formula,)]
    if op == "and":
        return [clause for part in args for clause in clauses(part)]

    # OR across two clause sets distributes by pairing every clause.
    result = [()]
    for part in args:
        result = [left + right for left in result for right in clauses(part)]
    return [tuple(dict.fromkeys(clause)) for clause in result]


def strings(tree):
    for element in tree:
        if isinstance(element, tuple):
            yield from strings(element)
        else:
            yield element


def fresh_names(prefix, used):
    for i in count(1):
        candidate = f"{prefix}{i}"
        if candidate not in used:
            yield candidate


def term_text(term):
    if isinstance(term, tuple):
        return f"{term[0]}({', '.join(map(term_text, term[1:]))})"
    return term.lstrip("?")


def display(formula):
    op, *args = formula
    if op == "atom":
        name, *terms = args
        return term_text((name, *terms))
    if op in ("forall", "exists"):
        return f"{op} {term_text(args[0])} {display(args[1])}"
    if op == "not":
        return "~" + display(args[0])
    symbol = {"and": " & ", "or": " | ", "implies": " -> ", "iff": " <-> "}[op]
    return "(" + symbol.join(map(display, args)) + ")"


def demonstrate(title, original, skolem_symbols):
    print(title)
    arrows = remove_arrows(original)
    inward = nnf(arrows)
    variables = fresh_names("?v", set(strings(original)))
    renamed = standardize(inward, variables, {})
    skolem = skolemize(renamed, skolem_symbols)
    for label, form in (
        ("Original", original), ("Without arrows", arrows),
        ("Negation normal form", inward), ("Standardized", renamed),
        ("Skolemized", skolem),
    ):
        print(label)
        print(fill(display(form), width=78, initial_indent="  ", subsequent_indent="  "))
    print("Final clauses (variables are universally quantified)")
    for i, clause in enumerate(clauses(skolem), 1):
        print(fill(" | ".join(map(display, clause)), width=78,
                   initial_indent=f"{i}. ", subsequent_indent="   "))
    print()


def examples():
    x, y, z, r = "?x", "?y", "?z", "?r"
    assigned = ("and", atom("Employee", x), atom("Project", y),
                atom("Assigned", x, y))
    supervisor = ("and", atom("Manager", z), atom("Supervises", z, x))
    allocation = ("and", atom("Resource", r), atom("Allocates", z, y, r))
    every_assignment = ("forall", x, ("forall", y,
        ("implies", assigned, ("exists", z, supervisor))))
    every_allocation = ("forall", x, ("forall", y,
        ("implies", assigned, ("exists", z, ("exists", r,
            ("and", supervisor, allocation))))))
    all_mandatory = ("forall", y,
                     ("implies", atom("Mandatory", y), atom("Completed", x, y)))
    qualifies = ("and", all_mandatory, ("not", atom("Disciplinary", x)))
    eligibility = ("forall", x, ("implies", atom("Student", x),
        ("iff", atom("Eligible", x), qualifies)))
    return (
        ("Project supervision", every_assignment),
        ("Resource allocation", every_allocation),
        ("Student eligibility", eligibility),
    )


if __name__ == "__main__":
    formulas = examples()
    used = set().union(*(set(strings(formula)) for _, formula in formulas))
    symbols = fresh_names("sk", used)
    for title, formula in formulas:
        demonstrate(title, formula, symbols)
