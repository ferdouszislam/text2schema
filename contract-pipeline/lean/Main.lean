/-
T87: run the Lean compiler on contracts, for the differential test against compile.py.

Input: one contract per line on stdin, as JSON {"attrs": [[t, x], ...], "rules": [rule, ...]}
with rule = ["key", t, [xs], primary] | ["fd", t, [lhs], [rhs]] | ["incl", s, [xs], d, [ys]]
| ["nn", t, x]. Output: one line per contract, {"old": [rule, ...], "fixed": [rule, ...]}.
-/
import Lean.Data.Json
import T2S.Compile

open Lean T2S

def strs (j : Json) : Except String (List String) := do
  (← j.getArr?).toList.mapM (·.getStr?)

def rule (j : Json) : Except String Rule := do
  match (← j.getArr?).toList with
  | [k, t, a, b] =>
    match (← k.getStr?) with
    | "key" => return .key (← t.getStr?) (← strs a) (← b.getBool?)
    | "fd" => return .fd (← t.getStr?) (← strs a) (← strs b)
    | _ => throw "bad rule"
  | [_, s, xs, d, ys] => return .incl (← s.getStr?) (← strs xs) (← d.getStr?) (← strs ys)
  | [_, t, x] => return .nn (← t.getStr?) (← x.getStr?)
  | _ => throw "bad rule"

def contract (j : Json) : Except String Contract := do
  let attrs ← (← (← j.getObjVal? "attrs").getArr?).toList.mapM fun p => do
    match (← p.getArr?).toList with
    | [t, x] => return ((← t.getStr?), (← x.getStr?))
    | _ => throw "bad attribute"
  let rules ← (← (← j.getObjVal? "rules").getArr?).toList.mapM rule
  return { attrs, rules }

def out : Rule → Json
  | .key t xs p => Json.arr #["key", t, toJson xs, p]
  | .fd t l r => Json.arr #["fd", t, toJson l, toJson r]
  | .incl s xs d ys => Json.arr #["incl", s, toJson xs, d, toJson ys]
  | .nn t x => Json.arr #["nn", t, x]

partial def loop (h : IO.FS.Stream) (o : IO.FS.Stream) : IO Unit := do
  let line ← h.getLine
  if line.isEmpty then return
  match Json.parse line >>= contract with
  | .error e => throw (IO.userError e)
  | .ok c =>
    let res := Json.mkObj [("old", toJson ((compile false c).map out)),
                           ("fixed", toJson ((compile true c).map out))]
    o.putStrLn res.compress
  loop h o

def main : IO Unit := do loop (← IO.getStdin) (← IO.getStdout)
