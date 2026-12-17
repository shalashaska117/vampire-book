fof(parent1, axiom, parent(tom, bob)).
fof(parent2, axiom, parent(bob, ann)).
fof(grand, axiom, ![X,Y,Z]: ((parent(X,Y) & parent(Y,Z)) => grandparent(X,Z))).
fof(who, question, ?[G]: grandparent(tom, G)).
