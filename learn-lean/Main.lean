#check 42
#check 20 + 12
#check "hello"
#check true

#eval 10 + 20

def add(a: Nat) (b: Nat) (c: Nat): Nat :=
  a + b + c

#check add
#eval add 10 20 30

