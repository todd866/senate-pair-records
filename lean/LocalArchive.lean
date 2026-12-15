import Mathlib

-- CoalitionWindow
namespace FortyTwo.Spine

/-! A common opportunity is one binary decision for each of three
participants. Cells are indexed by the subset that agreed to the
proposal. The panel records the total and all first and second moments.
This fixes every two-way table, including both kinds of disagreement. -/

structure VoteCells where
  none : ℕ
  a : ℕ
  b : ℕ
  c : ℕ
  ab : ℕ
  ac : ℕ
  bc : ℕ
  all : ℕ


def votePanel (x : VoteCells) : ℕ × ℕ × ℕ × ℕ × ℕ × ℕ × ℕ :=
  (x.none+x.a+x.b+x.c+x.ab+x.ac+x.bc+x.all,
   x.a+x.ab+x.ac+x.all, x.b+x.ab+x.bc+x.all, x.c+x.ac+x.bc+x.all,
   x.ab+x.all, x.ac+x.all, x.bc+x.all)

/-- PROVED. All feasible third-order counts on a fixed panel form
an explicit integer interval. Each count determines every cell. -/
theorem votes_range (n a b c ab ac bc t : ℕ) :
    (∃! x, votePanel x = (n,a,b,c,ab,ac,bc) ∧ x.all = t) ↔
    (ab+ac ≤ a+t ∧ ab+bc ≤ b+t ∧ ac+bc ≤ c+t ∧
      t ≤ ab ∧ t ≤ ac ∧ t ≤ bc ∧ a+b+c+t ≤ n+ab+ac+bc) := by
  constructor
  · rintro ⟨x,⟨p,e⟩,_⟩
    simp only [votePanel,Prod.mk.injEq] at p
    omega
  · intro bounds
    refine ⟨⟨n+ab+ac+bc-(a+b+c+t),a+t-(ab+ac),b+t-(ab+bc),c+t-(ac+bc),
      ab-t,ac-t,bc-t,t⟩,?_,?_⟩
    · simp [votePanel]
      split_ands <;> omega
    · rintro ⟨_,_,_,_,_,_,_,_⟩ ⟨p,e⟩
      simp only [votePanel,Prod.mk.injEq] at p
      simp only [VoteCells.mk.injEq]
      dsimp only at e
      omega

/-- PROVED. Total unanimity is already fixed by the panel.
Every extra unanimous yes replaces one unanimous no. -/
theorem votes_unanimity (x y : VoteCells) (same : votePanel x = votePanel y) :
    x.none+x.all = y.none+y.all ∧
    (x.all < y.all ↔ y.none < x.none) := by
  simp only [votePanel,Prod.mk.injEq] at same
  omega

/-- PROVED. A three-way rule can change its decision at fixed
individual and pair counts exactly when feasible counts straddle it. -/
theorem votes_pivotal (n a b c ab ac bc k : ℕ) :
    (∃ x y, votePanel x = (n,a,b,c,ab,ac,bc) ∧ votePanel y = votePanel x ∧
      x.all < k ∧ k ≤ y.all) ↔
    (0 < k ∧ ab+ac < a+k ∧ ab+bc < b+k ∧ ac+bc < c+k ∧
      k ≤ ab ∧ k ≤ ac ∧ k ≤ bc ∧ a+b+c+k ≤ n+ab+ac+bc) := by
  constructor
  · rintro ⟨x,y,p,r,h,j⟩
    rw [p] at r
    simp only [votePanel,Prod.mk.injEq] at p r
    omega
  · intro h
    obtain ⟨x,⟨p,e⟩,_⟩ := (votes_range n a b c ab ac bc (k-1)).mpr (by omega)
    obtain ⟨y,⟨r,f⟩,_⟩ := (votes_range n a b c ab ac bc k).mpr (by omega)
    exact ⟨x,y,p,r.trans p.symm,by omega,by omega⟩

end FortyTwo.Spine

-- ArchiveTiming
namespace FortyTwo.Spine

/-! Which three-party decisions can an archive settle? A sign class
consists of the four cells that rise together under a margin-preserving
move. Their smallest count is the number of possible moves down. -/

def archiveLow (v : Fin 4 → ℕ) := min (min (v 0) (v 1)) (min (v 2) (v 3))

def archiveEven (x : VoteCells) : Fin 4 → ℕ := ![x.none,x.ab,x.ac,x.bc]
def archiveOdd (x : VoteCells) : Fin 4 → ℕ := ![x.all,x.a,x.b,x.c]

def archiveWidth (x : VoteCells) :=
  archiveLow (archiveEven x) + archiveLow (archiveOdd x)

def archivePool (x y : VoteCells) : VoteCells :=
  ⟨x.none+y.none,x.a+y.a,x.b+y.b,x.c+y.c,x.ab+y.ab,x.ac+y.ac,x.bc+y.bc,x.all+y.all⟩

def ArchiveAllows (x : VoteCells) (t : ℕ) :=
  ∃ z, votePanel z = votePanel x ∧ z.all = t

/-- PROVED. The observed count can move down through the smallest
odd cell and up through the smallest even cell. All intervening
integer counts are attainable. -/
theorem archive_range (x : VoteCells) (t : ℕ) :
    ArchiveAllows x t ↔ x.all ≤ t + archiveLow (archiveOdd x) ∧
      t ≤ x.all + archiveLow (archiveEven x) := by
  constructor
  · rintro ⟨z,p,e⟩
    simp only [votePanel,Prod.mk.injEq] at p
    simp [archiveLow,archiveOdd,archiveEven]
    omega
  · intro h
    simp [archiveLow,archiveOdd,archiveEven] at h
    unfold ArchiveAllows
    apply ExistsUnique.exists
    rw [show votePanel x = (x.none+x.a+x.b+x.c+x.ab+x.ac+x.bc+x.all,
        x.a+x.ab+x.ac+x.all, x.b+x.ab+x.bc+x.all, x.c+x.ac+x.bc+x.all,
        x.ab+x.all, x.ac+x.all, x.bc+x.all) from rfl,votes_range]
    omega

/-- PROVED. Retaining both panels gives exactly the sum of the two
widths, even if only the combined number of joint responses matters. -/
theorem archive_split (x y : VoteCells) (t : ℕ) :
    (∃ a b, ArchiveAllows x a ∧ ArchiveAllows y b ∧ a+b = t) ↔
    x.all+y.all ≤ t + (archiveLow (archiveOdd x) + archiveLow (archiveOdd y)) ∧
    t ≤ x.all+y.all + (archiveLow (archiveEven x) + archiveLow (archiveEven y)) := by
  simp only [archive_range]
  have small (z : VoteCells) : archiveLow (archiveOdd z) ≤ z.all :=
    (min_le_left _ _).trans (min_le_left _ _)
  have sx := small x
  have sy := small y
  constructor
  · rintro ⟨a,b,h,k,rfl⟩
    omega
  · intro h
    let a := max (x.all - archiveLow (archiveOdd x)) (t-(y.all+archiveLow (archiveEven y)))
    refine ⟨a,t-a,?_⟩
    unfold a
    omega

/-- PROVED. Every feasible two-period answer remains feasible if
the archive pools the records. -/
theorem archive_forget (x y : VoteCells) (a b : ℕ)
    (first : ArchiveAllows x a) (second : ArchiveAllows y b) :
    ArchiveAllows (archivePool x y) (a+b) := by
  obtain ⟨p,h,rfl⟩ := first
  obtain ⟨q,k,rfl⟩ := second
  refine ⟨archivePool p q,?_,rfl⟩
  simp only [votePanel,archivePool,Prod.mk.injEq] at *
  omega

/-- PROVED. Two sign classes have additive minima precisely when
one index minimizes both. Ties are allowed. -/
theorem archive_minimum (u v : Fin 4 → ℕ) :
    archiveLow u + archiveLow v ≤ archiveLow (u+v) ∧
    (archiveLow u + archiveLow v = archiveLow (u+v) ↔
      ∃ i, u i = archiveLow u ∧ v i = archiveLow v) := by
  have le (w : Fin 4 → ℕ) (i : Fin 4) : archiveLow w ≤ w i := by
    fin_cases i <;> simp [archiveLow]
  have existsMin (w : Fin 4 → ℕ) : ∃ i, w i = archiveLow w := by
    by_cases h : w 0 = archiveLow w
    · exact ⟨0,h⟩
    by_cases k : w 1 = archiveLow w
    · exact ⟨1,k⟩
    by_cases g : w 2 = archiveLow w
    · exact ⟨2,g⟩
    exact ⟨3,by unfold archiveLow at *; omega⟩
  obtain ⟨i,r⟩ := existsMin (u+v)
  rw [Pi.add_apply] at r
  have h := le u i
  have k := le v i
  refine ⟨by omega,fun e => ⟨i,by omega,by omega⟩,?_⟩
  rintro ⟨j,a,b⟩
  have p := le (u+v) j
  rw [Pi.add_apply] at p
  omega

def ArchiveShared (u v : Fin 4 → ℕ) := ∃ i, u i = archiveLow u ∧ v i = archiveLow v

/-- PROVED. Pooling widens the feasible interval strictly unless
both parity classes retain a common least frequent cell. -/
theorem archive_loss (x y : VoteCells) :
    archiveWidth x + archiveWidth y ≤ archiveWidth (archivePool x y) ∧
    (archiveWidth x + archiveWidth y = archiveWidth (archivePool x y) ↔
      ArchiveShared (archiveEven x) (archiveEven y) ∧
      ArchiveShared (archiveOdd x) (archiveOdd y)) := by
  have e := archive_minimum (archiveEven x) (archiveEven y)
  have o := archive_minimum (archiveOdd x) (archiveOdd y)
  have even : archiveEven (archivePool x y) = archiveEven x + archiveEven y := by
    funext i; fin_cases i <;> rfl
  have odd : archiveOdd (archivePool x y) = archiveOdd x + archiveOdd y := by
    funext i; fin_cases i <;> rfl
  unfold archiveWidth ArchiveShared
  rw [even,odd,← e.2,← o.2]
  omega

/-- PROVED. Two equal-sized periods can each identify joint assent
exactly while their pooled record permits every count from zero to k. -/
theorem archive_example (k : ℕ) :
    let x : VoteCells := ⟨k,0,0,0,k,0,0,0⟩
    let y : VoteCells := ⟨0,0,0,0,0,k,k,0⟩
    archiveWidth x = 0 ∧ archiveWidth y = 0 ∧
      ∀ t, ArchiveAllows (archivePool x y) t ↔ t ≤ k := by
  simp [archive_range,archivePool,archiveWidth,archiveLow,archiveOdd,archiveEven]

end FortyTwo.Spine

-- ArchiveWitness
namespace FortyTwo.Spine

/-! A local answer and an answer inferred from a larger network
are different identification problems. All records below use common
binary opportunities. -/

abbrev RollTriple := Bool × Bool × Bool

def rollTally (xs : List RollTriple) : VoteCells :=
  ⟨xs.count (false,false,false), xs.count (true,false,false),
   xs.count (false,true,false), xs.count (false,false,true),
   xs.count (true,true,false), xs.count (true,false,true),
   xs.count (false,true,true), xs.count (true,true,true)⟩

/-- PROVED. The table read from an ordered roll sequence gives its
actual sample size, individual yes counts and bilateral yes counts. -/
theorem archive_rolls (xs : List RollTriple) :
    votePanel (rollTally xs) = (xs.length,xs.countP (·.1),xs.countP (·.2.1),
      xs.countP (·.2.2),xs.countP (fun x => x.1 && x.2.1),
      xs.countP (fun x => x.1 && x.2.2),xs.countP (fun x => x.2.1 && x.2.2)) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨a,b,c⟩ := x
    simp only [votePanel,rollTally,Prod.mk.injEq] at ih
    cases a <;> cases b <;> cases c <;>
      simp [votePanel,rollTally] <;> omega

/-- PROVED. Every admissible table is the tally of a list of actual
binary triples. No ordering constraints are imposed. -/
theorem archive_realize (x : VoteCells) :
    ∃ xs, rollTally xs = x := by
  refine ⟨List.replicate x.none (false,false,false) ++ List.replicate x.a (true,false,false) ++
    List.replicate x.b (false,true,false) ++ List.replicate x.c (false,false,true) ++
    List.replicate x.ab (true,true,false) ++ List.replicate x.ac (true,false,true) ++
    List.replicate x.bc (false,true,true) ++ List.replicate x.all (true,true,true),?_⟩
  simp [rollTally,List.count_replicate]

/-- PROVED. A reader may construct any feasible completion of its
panel. All completions agree on the width and the minimizing indices. -/
theorem archive_observable (x y : VoteCells) (same : votePanel x = votePanel y) :
    archiveWidth x = archiveWidth y ∧
    (∀ i, archiveEven x i = archiveLow (archiveEven x) ↔
      archiveEven y i = archiveLow (archiveEven y)) ∧
    (∀ i, archiveOdd x i = archiveLow (archiveOdd x) ↔
      archiveOdd y i = archiveLow (archiveOdd y)) := by
  simp only [votePanel,Prod.mk.injEq] at same
  have e : archiveLow (archiveEven x) + x.all = archiveLow (archiveEven y) + y.all := by
    simp [archiveLow,archiveEven]
    omega
  have o : archiveLow (archiveOdd x) + y.all = archiveLow (archiveOdd y) + x.all := by
    simp [archiveLow,archiveOdd]
    omega
  refine ⟨by unfold archiveWidth; omega,?_,?_⟩
  · intro i
    have eq : archiveEven x i + x.all = archiveEven y i + y.all := by
      fin_cases i <;> simp [archiveEven] <;> omega
    omega
  · intro i
    have eq : archiveOdd x i + y.all = archiveOdd y i + x.all := by
      fin_cases i <;> simp [archiveOdd] <;> omega
    omega

/-- PROVED. The local uncertainty width consumes at least four
opportunities per step. -/
theorem archive_ceiling (x : VoteCells) :
    4 * archiveWidth x ≤ (votePanel x).1 := by
  simp [votePanel, archiveWidth, archiveLow, archiveEven, archiveOdd]
  omega

/-- PROVED. Pair counts can certify that a fourth response coincides
pointwise with the intersection of two yes sets. Its overlap with a
third response then gives their joint count. -/
theorem archive_witness {I : Type} [DecidableEq I] (a b c d : Finset I) :
    ((d.card = (a ∩ b).card ∧ (d ∩ a).card = d.card ∧ (d ∩ b).card = d.card) ↔
      d = a ∩ b) ∧
    (d.card = (a ∩ b).card → (d ∩ a).card = d.card → (d ∩ b).card = d.card →
      ((a ∩ b) ∩ c).card = (d ∩ c).card) := by
  have cert : d.card = (a ∩ b).card → (d ∩ a).card = d.card → (d ∩ b).card = d.card →
      d = a ∩ b := by
    intro size ha hb
    have sub {u : Finset I} (h : (d ∩ u).card = d.card) : d ⊆ u := by
      have e := Finset.eq_of_subset_of_card_le (Finset.inter_subset_left (s₁ := d) (s₂ := u)) h.ge
      exact e ▸ Finset.inter_subset_right
    exact Finset.eq_of_subset_of_card_le (Finset.subset_inter (sub ha) (sub hb)) size.ge
  refine ⟨⟨fun h => cert h.1 h.2.1 h.2.2,?_⟩,?_⟩
  · rintro rfl
    simp
  · intro h ha hb
    rw [cert h ha hb]

/-- PROVED. Either polarity of a complete voter can serve as a
witness. Opposite-polarity margins use only subtraction. -/
theorem archive_opposite {I : Type} [DecidableEq I] (s d : Finset I) :
    (s \ d).card = s.card - (s ∩ d).card := by
  have e : s \ d = s \ (s ∩ d) := by ext i; simp
  rw [e,Finset.card_sdiff_of_subset Finset.inter_subset_left]

def pairTally {W I : Type} (hit : W → I → Bool) (xs : List W) (a b : I) : ℕ :=
  xs.countP fun w => hit w a && hit w b

/-- A pair of literal values identifies one entire pattern if every
alternative pattern containing the pair uses some absent pair. -/
def UniqueSeed {W I : Type} (hit : W → I → Bool) (xs : List W) (x : W) (a b : I) : Prop :=
  hit x a = true ∧ hit x b = true ∧
  ∀ w, hit w a = true → hit w b = true →
    (∀ i j, hit w i = true → hit w j = true → pairTally hit xs i j ≠ 0) → w = x

/-- A certificate may order the occurrences in the order they are removed. -/
inductive PairPeel {W I : Type} (hit : W → I → Bool) : List W → Prop where
  | done : PairPeel hit []
  | step {x : W} {xs : List W} {a b : I} :
    UniqueSeed hit (x::xs) x a b → PairPeel hit xs → PairPeel hit (x::xs)

/-- PROVED. A certified pattern is present in every realization of
the same pair counts. -/
theorem archive_seed {W I : Type} (hit : W → I → Bool) (x : W) (xs ys : List W) (a b : I)
    (seed : UniqueSeed hit (x::xs) x a b)
    (same : pairTally hit (x::xs) = pairTally hit ys) :
    x ∈ ys := by
  obtain ⟨ha,hb,unique⟩ := seed
  have pos : 0 < pairTally hit ys a b := by
    rw [← same]
    simp [pairTally,ha,hb]
  obtain ⟨w,hw,p⟩ := List.countP_pos_iff.mp pos
  obtain ⟨u,v⟩ := Bool.and_eq_true_iff.mp p
  have e := unique w u v (by
    intro i j hi hj
    rw [same]
    exact Nat.ne_of_gt (List.countP_pos_iff.mpr ⟨w,hw,by simp [hi,hj]⟩))
  exact e ▸ hw

/-- PROVED. A complete sequence of forced removals identifies the
entire multiset up to permutation. No restriction on competing histories. -/
theorem archive_peel {W I : Type} (hit : W → I → Bool) (xs ys : List W)
    (cert : PairPeel hit xs) (lengths : xs.length = ys.length)
    (same : pairTally hit xs = pairTally hit ys) :
    xs.Perm ys := by
  induction cert generalizing ys with
  | done =>
    have h : ys = [] := List.eq_nil_of_length_eq_zero lengths.symm
    subst ys
    exact .nil
  | @step x xs a b seed _ ih =>
    have h := archive_seed hit x xs ys a b seed same
    obtain ⟨l,r,rfl⟩ := List.append_of_mem h
    have p : (l ++ x::r).Perm (x::(l ++ r)) := List.perm_middle
    apply List.Perm.trans _ p.symm
    apply List.Perm.cons
    apply ih
    · simp only [List.length_cons, List.length_append] at lengths ⊢
      omega
    · funext i j
      have q := congrFun (congrFun same i) j
      unfold pairTally at *
      rw [p.countP_eq] at q
      simp only [List.countP_cons] at q
      omega

end FortyTwo.Spine

#print axioms FortyTwo.Spine.votes_range
#print axioms FortyTwo.Spine.votes_unanimity
#print axioms FortyTwo.Spine.votes_pivotal
#print axioms FortyTwo.Spine.archive_range
#print axioms FortyTwo.Spine.archive_split
#print axioms FortyTwo.Spine.archive_forget
#print axioms FortyTwo.Spine.archive_minimum
#print axioms FortyTwo.Spine.archive_loss
#print axioms FortyTwo.Spine.archive_example
#print axioms FortyTwo.Spine.archive_rolls
#print axioms FortyTwo.Spine.archive_realize
#print axioms FortyTwo.Spine.archive_observable
#print axioms FortyTwo.Spine.archive_ceiling
#print axioms FortyTwo.Spine.archive_witness
#print axioms FortyTwo.Spine.archive_opposite
#print axioms FortyTwo.Spine.archive_seed
#print axioms FortyTwo.Spine.archive_peel
