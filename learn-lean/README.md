**Data Types**

Nat: Natural number
String
bool

**Concepts**

- Expression: `#check 43` check the data type of the expression
- Evaluation: `eval 20 + 30` returns the data as `30`

**Currying**

In Lean, currying means that every function actually takes only one argument, and a multi-argument function works by taking the first argument and returning a new function that expects the next one. As noted in Functional Programming in Lean, this is how Lean represents functions with multiple inputs (while a zero-argument function uses the Unit type instead).

For example:

```lean
def add(a: Nat) (b: Nat) (c: Nat): Nat := 
    a + b + c
```
```
```

Checking `#check add` gives Nat -> Nat -> Nat. Meaning the first argument a is taken and then the result is wrapped for b, and then c.

**Int and Nat**

The important distinction:
- Nat represents non-negative integers.
- Int represents positive, negative, and zero integers.
