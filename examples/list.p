tff(list_type, type, list: $tType > $tType).
tff(nil_type, type, nil: !>[A: $tType]: list(A)).
tff(cons_type, type, cons: !>[A: $tType]: (A * list(A)) > list(A)).
tff(nil_not_cons, axiom, ![A: $tType, X: A, L: list(A)]: nil(A) != cons(A, X, L)).
tff(goal, conjecture, ![X: $i]: cons($i, X, nil($i)) != nil($i)).
