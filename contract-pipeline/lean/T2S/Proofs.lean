/-
T87: proofs about the compiler of T2S/Compile.lean.

* `old_compile_adds_a_rule`: the compiler before T87 is not sound. For a contract with the
  FD a -> b on R(a, b) and no key, it states UNIQUE a, and a database with two equal rows meets
  the contract but not the compiled rules.
* `compile_sound`: the fixed compiler is sound. Every database that meets the contract meets
  every rule that the compiled DDL states (the DDL is never too strong).
* `compile_complete_nn`, `compile_complete_unique`, `compile_complete_primary`: the compiled
  DDL states every NOT NULL and every key of the contract, for any database (the DDL is not too
  weak on these rules). A primary key stays primary when every primary key of its table has
  the same columns.
Inclusions are kept as they are when their target is a key, so they hold by `Sat`. FDs that
SQL cannot state are left out; translation validation reports them.
-/
import T2S.Compile

namespace T2S

/-! Lists and column sets -/

theorem sub_mem {xs ys : List Name} (h : sub xs ys = true) : ∀ x ∈ xs, x ∈ ys := by
  intro x hx
  simp only [sub, List.all_eq_true, List.contains_iff_mem] at h
  exact h x hx

theorem setEq_mem {a b : List Name} (h : setEq a b = true) :
    (∀ x ∈ a, x ∈ b) ∧ (∀ x ∈ b, x ∈ a) := by
  simp only [setEq, Bool.and_eq_true] at h
  exact ⟨sub_mem h.1, sub_mem h.2⟩

theorem setEq_refl (a : List Name) : setEq a a = true := by
  simp [setEq, sub, List.all_eq_true]

theorem uniq_mem : ∀ (xs acc : List Name) (t : Name), t ∈ xs ∨ t ∈ acc → t ∈ uniq xs acc
  | [], acc, t, h => by simpa [uniq] using h
  | x :: xs, acc, t, h => by
    simp only [uniq]
    split
    next hx =>
      apply uniq_mem
      rcases h with h | h
      · rcases List.mem_cons.mp h with rfl | h
        · exact Or.inr (List.contains_iff_mem.mp hx)
        · exact Or.inl h
      · exact Or.inr h
    next =>
      apply uniq_mem
      rcases h with h | h
      · rcases List.mem_cons.mp h with rfl | h
        · exact Or.inr (List.mem_cons_self ..)
        · exact Or.inl h
      · exact Or.inr (List.mem_cons_of_mem _ h)

theorem mem_tables {c : Contract} {t x : Name} (h : (t, x) ∈ c.attrs) : t ∈ tables c :=
  uniq_mem _ _ _ (Or.inl (List.mem_map.mpr ⟨_, h, rfl⟩))

theorem mem_cols {c : Contract} {t x : Name} (h : (t, x) ∈ c.attrs) : x ∈ cols c t := by
  simp only [cols, List.mem_map, List.mem_filter]
  exact ⟨(t, x), ⟨h, by simp⟩, rfl⟩

/-! Rules on related column sets -/

theorem agree_mono {r s : Row} {a b : List Name} (h : ∀ x ∈ a, x ∈ b) (hb : Agree r s b) :
    Agree r s a := fun x hx => hb x (h x hx)

theorem full_mono {r : Row} {a b : List Name} (h : ∀ x ∈ a, x ∈ b) (hb : Full r b) :
    Full r a := fun x hx => hb x (h x hx)

/-- A key on ys gives UNIQUE on every xs that has the columns of ys. -/
theorem key_unique {D : DB} {t : Name} {xs ys : List Name} {p : Bool}
    (h2 : ∀ x ∈ ys, x ∈ xs) (h : Holds D (.key t ys p)) : Holds D (.key t xs false) := by
  cases p with
  | true =>
    simp only [Holds] at h ⊢
    exact h.2.imp fun hn _ _ ha => hn (agree_mono h2 ha)
  | false =>
    simp only [Holds] at h ⊢
    exact h.imp fun hn hr hs ha => hn (full_mono h2 hr) (full_mono h2 hs) (agree_mono h2 ha)

/-- A primary key on ys is a primary key on xs when the two have the same columns. -/
theorem key_primary {D : DB} {t : Name} {xs ys : List Name} (h1 : ∀ x ∈ xs, x ∈ ys)
    (h2 : ∀ x ∈ ys, x ∈ xs) (h : Holds D (.key t ys true)) : Holds D (.key t xs true) := by
  simp only [Holds] at h ⊢
  exact ⟨fun r hr => full_mono h1 (h.1 r hr), h.2.imp fun hn ha => hn (agree_mono h2 ha)⟩

/-- A key stays true when it is weakened from PRIMARY KEY to UNIQUE. -/
theorem key_weaken {D : DB} {t : Name} {xs : List Name} {p q : Bool} (hq : q = true → p = true)
    (h : Holds D (.key t xs p)) : Holds D (.key t xs q) := by
  cases q with
  | true => rw [hq rfl] at h; exact h
  | false => exact key_unique (fun _ hx => hx) h

/-- An FD whose two sides cover a primary key makes its left side UNIQUE. -/
theorem fd_unique {D : DB} {t : Name} {l rr P : List Name} (hf : Holds D (.fd t l rr))
    (hk : Holds D (.key t P true)) (hP : ∀ x ∈ P, x ∈ l ++ rr) : Holds D (.key t l false) := by
  simp only [Holds] at hf hk ⊢
  apply hk.2.imp_of_mem
  intro r s hr hs hn _ _ ha
  apply hn
  intro x hx
  rcases List.mem_append.mp (hP x hx) with h | h
  · exact ha x h
  · exact hf r hr s hs ha x h

/-! The steps of the compiler -/

theorem dedup_sound : ∀ (ks : List (List Name × Bool)) (seen : List (List Name)) (hp : Bool)
    (k : List Name × Bool), k ∈ dedup ks seen hp →
    ∃ k' ∈ ks, k.1 = k'.1 ∧ (k.2 = true → k'.2 = true)
  | [], _, _, _, h => by simp [dedup] at h
  | (xs, p) :: ks, seen, hp, k, h => by
    simp only [dedup] at h
    split at h
    · obtain ⟨k', hk', e⟩ := dedup_sound ks _ _ k h
      exact ⟨k', List.mem_cons_of_mem _ hk', e⟩
    · rcases List.mem_cons.mp h with rfl | h
      · refine ⟨(xs, p), List.mem_cons_self .., rfl, ?_⟩
        simp only [Bool.and_eq_true]
        exact fun h => h.1
      · obtain ⟨k', hk', e⟩ := dedup_sound ks _ _ k h
        exact ⟨k', List.mem_cons_of_mem _ hk', e⟩

theorem dedup_cover : ∀ (ks : List (List Name × Bool)) (seen : List (List Name)) (hp : Bool),
    ∀ k' ∈ ks, (∃ s ∈ seen, setEq s k'.1 = true) ∨ ∃ k ∈ dedup ks seen hp, setEq k.1 k'.1 = true
  | [], _, _, _, h => by simp at h
  | (xs, p) :: ks, seen, hp, k', h => by
    simp only [dedup]
    split
    next hs =>
      rcases List.mem_cons.mp h with rfl | h
      · exact Or.inl (List.any_eq_true.mp hs)
      · exact dedup_cover ks seen hp k' h
    next =>
      rcases List.mem_cons.mp h with rfl | h
      · exact Or.inr ⟨_, List.mem_cons_self .., setEq_refl xs⟩
      · rcases dedup_cover ks (xs :: seen) (hp || p) k' h with ⟨s, hs', e⟩ | ⟨k, hk, e⟩
        · rcases List.mem_cons.mp hs' with rfl | hs'
          · exact Or.inr ⟨_, List.mem_cons_self .., e⟩
          · exact Or.inl ⟨s, hs', e⟩
        · exact Or.inr ⟨k, List.mem_cons_of_mem _ hk, e⟩

theorem primFirst_mem {ks : List (List Name × Bool)} {k : List Name × Bool} :
    k ∈ primFirst ks ↔ k ∈ ks := by
  cases h : k.2 <;> simp [primFirst, List.mem_append, List.mem_filter, h]

theorem ckeys_mem {c : Contract} {t : Name} {xs : List Name} {p : Bool}
    (h : (xs, p) ∈ ckeys c t) : Rule.key t xs p ∈ c.rules := by
  obtain ⟨r, hr, e⟩ := List.mem_filterMap.mp h
  cases r with
  | key t' ys q =>
    simp only at e
    split at e
    next hc =>
      simp only [Bool.and_eq_true, beq_iff_eq] at hc
      simp only [Option.some.injEq, Prod.mk.injEq] at e
      rw [← hc.1, ← e.1, ← e.2]
      exact hr
    next => exact absurd e (by simp)
  | _ => simp at e

theorem ckeys_of_mem {c : Contract} {t : Name} {xs : List Name} {p : Bool}
    (hr : Rule.key t xs p ∈ c.rules) (hs : sub xs (cols c t) = true) : (xs, p) ∈ ckeys c t :=
  List.mem_filterMap.mpr ⟨_, hr, by simp [hs]⟩

theorem fdkeys_mem {fixed : Bool} {c : Contract} {t : Name} {l : List Name} {q : Bool}
    (h : (l, q) ∈ fdkeys fixed c t) :
    q = false ∧ ∃ rr, Rule.fd t l rr ∈ c.rules ∧
      keyFD fixed (cols c t) (ckeys c t) (l ++ rr) = true := by
  obtain ⟨r, hr, e⟩ := List.mem_filterMap.mp h
  cases r with
  | fd t' l' rr =>
    simp only at e
    split at e
    next hc =>
      simp only [Bool.and_eq_true, beq_iff_eq] at hc
      simp only [Option.some.injEq, Prod.mk.injEq] at e
      refine ⟨e.2.symm, rr, ?_, ?_⟩
      · rw [← hc.1, ← e.1]; exact hr
      · rw [← e.1]; exact hc.2
    next => exact absurd e (by simp)
  | _ => simp at e

/-! Soundness: the compiled DDL is never too strong -/

theorem compile_sound (c : Contract) (D : DB) (h : Sat D c.rules) : Sat D (compile true c) := by
  intro r hr
  simp only [compile, List.mem_append, List.mem_flatMap, List.mem_map, List.mem_filter] at hr
  rcases hr with (⟨t, _, ⟨xs, p⟩, hk, rfl⟩ | ⟨hr, _⟩) | ⟨t, _, hr⟩
  · obtain ⟨⟨ys, q⟩, hk', e1, e2⟩ := dedup_sound _ _ _ _ hk
    simp only at e1 e2
    subst e1
    rcases List.mem_append.mp (primFirst_mem.mp hk') with hc | hf
    · exact key_weaken e2 (h _ (ckeys_mem hc))
    · obtain ⟨hq, rr, hfd, hkey⟩ := fdkeys_mem hf
      subst hq
      simp only [keyFD, if_true, List.any_eq_true, Bool.and_eq_true] at hkey
      obtain ⟨⟨P, pp⟩, hP, hpp, hsub⟩ := hkey
      simp only at hpp hsub
      subst hpp
      exact key_weaken e2 (fd_unique (h _ hfd) (h _ (ckeys_mem hP)) (sub_mem hsub))
  · exact h _ hr
  · simp only [tnns, List.mem_filter] at hr
    exact h _ hr.1

/-! Completeness: the compiled DDL states every NOT NULL and every key -/

theorem tnns_mem {c : Contract} {t x : Name} (hr : Rule.nn t x ∈ c.rules)
    (hx : x ∈ cols c t) : Rule.nn t x ∈ tnns c t := by
  simp only [tnns, List.mem_filter]
  exact ⟨hr, by simp [hx]⟩

theorem compile_complete_nn {fixed : Bool} {c : Contract} {D : DB} {t x : Name}
    (hr : Rule.nn t x ∈ c.rules) (ha : (t, x) ∈ c.attrs) (h : Sat D (compile fixed c)) :
    Holds D (.nn t x) := by
  apply h
  simp only [compile, List.mem_append, List.mem_flatMap]
  exact Or.inr ⟨t, mem_tables ha, tnns_mem hr (mem_cols ha)⟩

theorem key_in_compile {fixed : Bool} {c : Contract} {t : Name} {k : List Name × Bool}
    (ht : t ∈ tables c) (hk : k ∈ tkeys fixed c t) : Rule.key t k.1 k.2 ∈ compile fixed c := by
  simp only [compile, List.mem_append, List.mem_flatMap, List.mem_map]
  exact Or.inl (Or.inl ⟨t, ht, k, hk, rfl⟩)

theorem compile_complete_unique {fixed : Bool} {c : Contract} {D : DB} {t : Name}
    {xs : List Name} {p : Bool} (hr : Rule.key t xs p ∈ c.rules)
    (hs : sub xs (cols c t) = true) (ht : t ∈ tables c) (h : Sat D (compile fixed c)) :
    Holds D (.key t xs false) := by
  have hin : (xs, p) ∈ primFirst (ckeys c t ++ fdkeys fixed c t) :=
    primFirst_mem.mpr (List.mem_append.mpr (Or.inl (ckeys_of_mem hr hs)))
  rcases dedup_cover _ [] false _ hin with ⟨_, hs', _⟩ | ⟨k, hk, e⟩
  · simp at hs'
  · exact key_unique (setEq_mem e).1 (h _ (key_in_compile ht hk))

theorem compile_complete_primary {fixed : Bool} {c : Contract} {D : DB} {t : Name}
    {xs : List Name} (hr : Rule.key t xs true ∈ c.rules) (hs : sub xs (cols c t) = true)
    (ht : t ∈ tables c) (hone : ∀ ys, (ys, true) ∈ ckeys c t → setEq ys xs = true)
    (h : Sat D (compile fixed c)) : Holds D (.key t xs true) := by
  have hin : (xs, true) ∈ (ckeys c t ++ fdkeys fixed c t).filter (·.2) :=
    List.mem_filter.mpr ⟨List.mem_append.mpr (Or.inl (ckeys_of_mem hr hs)), rfl⟩
  cases hL : (ckeys c t ++ fdkeys fixed c t).filter (·.2) with
  | nil => rw [hL] at hin; simp at hin
  | cons k rest =>
    have hk : k ∈ (ckeys c t ++ fdkeys fixed c t).filter (·.2) := by rw [hL]; simp
    obtain ⟨hk1, hk2⟩ := List.mem_filter.mp hk
    obtain ⟨ys, q⟩ := k
    simp only at hk2
    subst hk2
    have hc : (ys, true) ∈ ckeys c t := by
      rcases List.mem_append.mp hk1 with hc | hf
      · exact hc
      · exact absurd (fdkeys_mem hf).1 (by simp)
    have hkey : (ys, true) ∈ tkeys fixed c t := by
      simp only [tkeys, primFirst, hL, List.cons_append, dedup]
      simp
    have e := setEq_mem (hone ys hc)
    exact key_primary e.2 e.1 (h _ (key_in_compile ht hkey))

/-! The compiler before T87 is not sound -/

def c0 : Contract := { attrs := [("R", "a"), ("R", "b")], rules := [.fd "R" ["a"] ["b"]] }

/-- A table with two equal rows. -/
def D0 : DB := fun _ => [fun _ => some 1, fun _ => some 1]

theorem old_compile_adds_a_rule : Sat D0 c0.rules ∧ ¬ Sat D0 (compile false c0) := by
  constructor
  · intro r hr
    simp only [c0, List.mem_singleton] at hr
    subst hr
    simp [Holds, D0, Agree]
  · intro hs
    have hc : compile false c0 = [.key "R" ["a"] false] := by decide
    have hk : Rule.key "R" ["a"] false ∈ compile false c0 := by rw [hc]; simp
    have := hs _ hk
    simp [Holds, D0, Full, Agree] at this

theorem new_compile_on_c0 : compile true c0 = [] := by decide

end T2S
