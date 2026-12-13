#check 42
#check 20 + 12
#check "hello"
#check true

#eval 10 + 20

def add(a: Nat) (b: Nat) (c: Nat) :=
  a + b + c

#check add
#eval add 10 20 30

-- def invalidFunction (n: Nat): String := 
--  n + 10

def square(n: Int) := 
  n*n

def multiply(a: Nat) (b: Nat): Nat := 
  a * b

--def isZero(n: Nat): Bool :=
--  n == 0

def isZero: Nat -> Bool
  | 0 => true
  | _ + 1 => false

-- The given implementation works the same as before
def isZero1(n: Nat): Bool := 
  match n with
  | 0 => true
  | _ + 1 => false

#check square 6
#eval square 5
#check multiply
#eval multiply 5 5
#check isZero
#eval isZero 10
