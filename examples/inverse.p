fof(identity, axiom, ![X]: mult(e,X) = X).
fof(inverse, axiom, ![X]: mult(inv(X),X) = e).
fof(assoc, axiom, ![X,Y,Z]: mult(mult(X,Y),Z) = mult(X,mult(Y,Z))).
fof(goal, conjecture, ![X,Y]: inv(mult(X,Y)) = mult(inv(Y),inv(X))).
