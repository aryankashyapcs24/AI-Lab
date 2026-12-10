"""Refute a negated query by unit resolution on definite Horn clauses.

Literals are (polarity, predicate, argument). The argument is empty in
the propositional case and a variable or constant in the unary case.
"""


def variable(term):
    return term.startswith("?")


def unify(a, b):
    if a == b:
        return {}
    if not a or not b:
        return None
    if variable(a):
        return {a: b}
    if variable(b):
        return {b: a}
    return None


def rename(clause, tag):
    return frozenset(
        (sign, pred, arg + tag if variable(arg) else arg)
        for sign, pred, arg in clause
    )


def show(clause):
    literals = []
    for sign, pred, arg in sorted(clause):
        name = f"{pred}({arg.lstrip('?')})" if arg else pred
        literals.append(name if sign else "~" + name)
    return " | ".join(literals) if literals else "[] (empty clause)"


def normalize(clause):
    names = {}
    standardized = []
    for sign, pred, arg in sorted(clause):
        if variable(arg):
            arg = names.setdefault(arg, f"?v{len(names) + 1}")
        standardized.append((sign, pred, arg))
    return frozenset(standardized)


def refute(knowledge, negated_query, trace=print):
    # Store each clause once. Resolve each unit against older and newer clauses.
    negated_query = normalize(negated_query)
    clauses = list(dict.fromkeys([*(normalize(c) for c in knowledge), negated_query]))
    seen = set(clauses)
    for i, clause in enumerate(clauses, 1):
        label = "Negated query" if clause == negated_query else "KB"
        trace(f"{label} {i}: {show(clause)}")

    if frozenset() in seen:
        return True

    right_index = 0
    while right_index < len(clauses):
        right = clauses[right_index]
        for left_index in range(right_index):
            left = clauses[left_index]
            if len(left) != 1 and len(right) != 1:
                continue
            # Standardize each pair apart before unifying complementary literals.
            a = rename(left, f"_{left_index + 1}")
            b = rename(right, f"_{right_index + 1}")
            for sign, pred, arg in sorted(a):
                for other_sign, other_pred, other_arg in sorted(b):
                    if sign == other_sign or pred != other_pred:
                        continue
                    bindings = unify(arg, other_arg)
                    if bindings is None:
                        continue
                    rest = (a - {(sign, pred, arg)}) | (
                        b - {(other_sign, other_pred, other_arg)}
                    )
                    derived = normalize(
                        (s, p, bindings.get(t, t)) for s, p, t in rest
                    )
                    if derived in seen:
                        continue
                    seen.add(derived)
                    clauses.append(derived)
                    subst = ", ".join(
                        f"{k[1:]}={v.lstrip('?')}" for k, v in bindings.items()
                    )
                    detail = f" ({subst})" if subst else ""
                    trace(f"{left_index + 1}+{right_index + 1}{detail} -> "
                          f"{len(clauses)}: {show(derived)}")
                    if not derived:
                        return True
        right_index += 1
    return False


def example(names, variable_name, subject):
    username, password, auth, otp, access, transaction = names
    rules = (
        ((username, password), auth),
        ((auth, otp), access),
        ((access,), transaction),
    )
    # (A and B) -> C becomes ~A | ~B | C.
    knowledge = [
        frozenset([(False, p, variable_name) for p in premises]
                  + [(True, conclusion, variable_name)])
        for premises, conclusion in rules
    ]
    knowledge += [
        frozenset({(True, p, subject)}) for p in (username, password, otp)
    ]
    query = frozenset({(False, transaction, subject)})
    print("Transaction permission proved:", refute(knowledge, query))


if __name__ == "__main__":
    print("Propositional resolution (U=username, P=password, A=authenticated,")
    print("O=OTP verified, G=access granted, T=transaction permitted)")
    example("UPAOGT", "", "")
    print("\nFirst-order resolution (universally quantified rules)")
    example(("ValidUsername", "ValidPassword", "Authenticated", "OTPVerified",
             "AccessGranted", "CanTransact"), "?x", "User1")
