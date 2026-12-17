(set-logic LIA)
(declare-fun x () Int)
(assert (> x 5))
(check-sat)
