fof(either,    axiom,      ![X] : (p(X) | q(X))).
fof(p_gives_r, axiom,      ![X] : (p(X) => r(f(X)))).
fof(q_gives_r, axiom,      ![X] : (q(X) => r(f(X)))).
fof(goal,      conjecture, ?[Y] : r(Y)).
