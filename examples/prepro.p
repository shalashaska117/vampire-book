fof(def_p, axiom, ![X]: (p(X) <=> ?[Y]: r(X,Y))).
fof(r_to_q, axiom, ![X,Y]: (r(X,Y) => q(Y))).
fof(goal, conjecture, ![X]: (p(X) => ?[Z]: q(Z))).
