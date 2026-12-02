/-
T87: the semantics of contract rules and the contract-to-schema compiler of
src/t2s/compile.py, written in Lean so that its correctness can be proved (T2S/Proofs.lean).

Semantics (the same as src/t2s/verify/encode.py, without the bound k):
* A database gives each table a finite list of rows. Rows can repeat.
* A row maps each column name to a value; `none` is NULL. NULL equals NULL in an FD.
* PRIMARY KEY xs: no NULL in xs, and no two rows agree on xs.
* UNIQUE xs: no two rows that have no NULL in xs agree on xs.
* FD lhs -> rhs: two rows that agree on lhs agree on rhs.
* Inclusion s[xs] in d[ys] (SQL MATCH SIMPLE): a row of s with a NULL in xs, or a row of d with
  the same values.
* NOT NULL t.x: no row of t has NULL in x.
-/

namespace T2S

abbrev Name := String
abbrev Row := Name → Option Int
abbrev DB := Name → List Row

inductive Rule where
  | key (t : Name) (xs : List Name) (primary : Bool)
  | fd (t : Name) (lhs rhs : List Name)
  | incl (s : Name) (xs : List Name) (d : Name) (ys : List Name)
  | nn (t : Name) (x : Name)
  deriving Repr, BEq, DecidableEq

def Agree (r s : Row) (xs : List Name) : Prop := ∀ x ∈ xs, r x = s x

def Full (r : Row) (xs : List Name) : Prop := ∀ x ∈ xs, r x ≠ none

def Holds (D : DB) : Rule → Prop
  | .key t xs true => (∀ r ∈ D t, Full r xs) ∧ (D t).Pairwise (fun r s => ¬ Agree r s xs)
  | .key t xs false => (D t).Pairwise (fun r s => Full r xs → Full s xs → ¬ Agree r s xs)
  | .fd t l rr => ∀ r ∈ D t, ∀ s ∈ D t, Agree r s l → Agree r s rr
  | .incl s xs d ys =>
      ∀ r ∈ D s, (∃ x ∈ xs, r x = none) ∨ ∃ u ∈ D d, ∀ p ∈ xs.zip ys, r p.1 = u p.2
  | .nn t x => ∀ r ∈ D t, r x ≠ none

/-- A database meets a list of rules when it meets each rule. -/
def Sat (D : DB) (rs : List Rule) : Prop := ∀ r ∈ rs, Holds D r

/-- A contract: the columns of each table (table, column) and the rules. -/
structure Contract where
  attrs : List (Name × Name)
  rules : List Rule

/-! The compiler, as in src/t2s/compile.py. -/

def sub (xs ys : List Name) : Bool := xs.all (ys.contains ·)

def setEq (xs ys : List Name) : Bool := sub xs ys && sub ys xs

def cols (c : Contract) (t : Name) : List Name := (c.attrs.filter (·.1 == t)).map (·.2)

/-- The names in order of first use, each once. -/
def uniq : List Name → List Name → List Name
  | [], acc => acc.reverse
  | x :: xs, acc => if acc.contains x then uniq xs acc else uniq xs (x :: acc)

def tables (c : Contract) : List Name := uniq (c.attrs.map (·.1)) []

/-- The keys of table t that the contract states (on columns of t). -/
def ckeys (c : Contract) (t : Name) : List (List Name × Bool) :=
  c.rules.filterMap fun
    | .key t' xs p => if t' == t && sub xs (cols c t) then some (xs, p) else none
    | _ => none

/-- When an FD lhs -> rhs becomes UNIQUE lhs. `fixed = false`: as in compile.py before T87
(lhs and rhs cover the table or a key). `fixed = true`: lhs and rhs cover a primary key. -/
def keyFD (fixed : Bool) (cs : List Name) (ks : List (List Name × Bool)) (lr : List Name) : Bool :=
  if fixed then ks.any (fun k => k.2 && sub k.1 lr) else sub cs lr || ks.any (fun k => sub k.1 lr)

def fdkeys (fixed : Bool) (c : Contract) (t : Name) : List (List Name × Bool) :=
  c.rules.filterMap fun
    | .fd t' l r => if t' == t && keyFD fixed (cols c t) (ckeys c t) (l ++ r) then some (l, false)
                    else none
    | _ => none

/-- Keep the first key of each column set; only the first kept primary key stays primary. -/
def dedup : List (List Name × Bool) → List (List Name) → Bool → List (List Name × Bool)
  | [], _, _ => []
  | (xs, p) :: ks, seen, hp =>
      if seen.any (setEq · xs) then dedup ks seen hp
      else (xs, p && !hp) :: dedup ks (xs :: seen) (hp || p)

/-- Primary keys first, in order (Python's stable sort on `not primary`). -/
def primFirst (ks : List (List Name × Bool)) : List (List Name × Bool) :=
  ks.filter (·.2) ++ ks.filter (!·.2)

def tkeys (fixed : Bool) (c : Contract) (t : Name) : List (List Name × Bool) :=
  dedup (primFirst (ckeys c t ++ fdkeys fixed c t)) [] false

def tnns (c : Contract) (t : Name) : List Rule :=
  c.rules.filter fun
    | .nn t' x => t' == t && (cols c t).contains x
    | _ => false

/-- An inclusion is kept when both tables exist and its target columns are a key there. -/
def keptIncl (fixed : Bool) (c : Contract) : Rule → Bool
  | .incl s _ d ys => (tables c).contains s && (tables c).contains d &&
                      (tkeys fixed c d).any (fun k => setEq k.1 ys)
  | _ => false

/-- The rules that the compiled DDL states. -/
def compile (fixed : Bool) (c : Contract) : List Rule :=
  (tables c).flatMap (fun t => (tkeys fixed c t).map (fun k => .key t k.1 k.2)) ++
  c.rules.filter (keptIncl fixed c) ++
  (tables c).flatMap (tnns c)

end T2S
