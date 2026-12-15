import Mathlib

/-! Integer selectors on the *distinct* patterns of a known realization.
The columns include a constant one and the response indicators.
All quadratic moments can be read from their pair tables. -/

namespace Senate

variable {W I : Type} [Fintype W] [Fintype I]

def moment (m : W → ℕ) (f : W → ℤ) : ℤ := ∑ w, (m w : ℤ) * f w

def linear (x : I → W → ℤ) (c : I → ℤ) (w : W) := ∑ i, c i * x i w

def SamePairs (x : I → W → ℤ) (m n : W → ℕ) : Prop :=
  ∀ i j, moment m (fun w => x i w * x j w) = moment n (fun w => x i w * x j w)

/-- Two integer combinations have observable cross moment. -/
theorem cross (x : I → W → ℤ) (m n : W → ℕ) (same : SamePairs x m n)
    (c d : I → ℤ) :
    moment m (fun w => linear x c w * linear x d w) =
    moment n (fun w => linear x c w * linear x d w) := by
  have expand (a : W → ℕ) :
      moment a (fun w => linear x c w * linear x d w) =
      ∑ i, ∑ j, (c j * d i) * moment a (fun w => x i w * x j w) := by
    unfold moment linear
    simp only [Finset.sum_mul, Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro i _
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro j _
    apply Finset.sum_congr rfl
    intros
    ring
  rw [expand, expand]
  apply Finset.sum_congr rfl
  intro i _
  apply Finset.sum_congr rfl
  intro j _
  rw [same i j]

theorem vanish (n : W → ℕ) (f : W → ℤ) (pos : ∀ w, 0 < n w → 0 ≤ f w)
    (zero : moment n f = 0) (w : W) (hw : 0 < n w) : f w = 0 := by
  have h : ∀ u ∈ Finset.univ, 0 ≤ (n u : ℤ) * f u := by
    intro u _
    by_cases e : n u = 0
    · simp [e]
    · exact mul_nonneg (by positivity) (pos u (Nat.pos_of_ne_zero e))
  have e := (Finset.sum_eq_zero_iff_of_nonneg h).mp zero w (Finset.mem_univ w)
  exact (mul_eq_zero.mp e).resolve_left (by omega)

/-- Linear indicators of every pattern on the first support force the
same pattern counts in any competing history. The second support is unrestricted. -/
theorem unique (x : I → W → ℤ) (m n : W → ℕ) (same : SamePairs x m n)
    (unit : I) (one : ∀ w, x unit w = 1)
    (binary : ∀ i w, x i w = 0 ∨ x i w = 1)
    (separate : ∀ u v, (∀ i, x i u = x i v) → u = v)
    (selectors : ∀ p, 0 < m p → ∃ c : I → ℤ, ∀ w, 0 < m w →
      (linear x c w = 1 ↔ w = p) ∧ (linear x c w = 0 ∨ linear x c w = 1)) :
    m = n := by
  classical
  have eq (p : W) (hp : 0 < m p) : m p = n p := by
    obtain ⟨c,hc⟩ := selectors p hp
    let z := linear x c
    have against (i : I) :
        moment m (fun w => z w * x i w) = moment n (fun w => z w * x i w) := by
      simpa [linear, z, Pi.single_apply] using cross x m n same c (Pi.single i 1)
    have avg : moment m z = moment n z := by simpa [one] using against unit
    have transfer (f : W → ℤ)
        (equal : moment m f = moment n f)
        (initial : ∀ w, 0 < m w → f w = z w)
        (pos : ∀ w, 0 < n w → 0 ≤ f w - z w) :
        ∀ w, 0 < n w → f w - z w = 0 := by
      apply vanish n _ pos
      have e : moment m f = moment m z := by
        apply Finset.sum_congr rfl
        intro w _
        by_cases h : m w = 0
        · simp [h]
        · rw [initial w (by omega)]
      have diff : moment n (fun w => f w - z w) = moment n f - moment n z := by
        simp [moment, mul_sub, Finset.sum_sub_distrib]
      rw [diff, ← equal, ← avg, e, sub_self]
    have nz (w : W) (hw : 0 < n w) : z w = 0 ∨ z w = 1 := by
      have e := transfer _ (cross x m n same c c) (by
        intro u hu
        change z u * z u = z u
        rcases (hc u hu).2 with h|h <;> change z u = _ at h <;> simp [h])
        (by
          intro u _
          change 0 ≤ z u * z u - z u
          by_cases h : z u ≤ 0
          · nlinarith [sq_nonneg (z u)]
          · have h1 : 1 ≤ z u := by omega
            nlinarith [mul_nonneg (show 0 ≤ z u by omega) (show 0 ≤ z u - 1 by omega)]) w hw
      change z w * z w - z w = 0 at e
      have f : z w * (z w - 1) = 0 := by nlinarith
      rcases mul_eq_zero.mp f with t|t <;> omega
    have forced (w : W) (hw : 0 < n w) (h : z w = 1) : w = p := by
      apply separate
      intro i
      let f := fun u => z u * x i u
      have e : moment n f = x i p * moment n z := by
        change moment n (fun u => z u * x i u) = _
        rw [← against, ← avg]
        unfold moment
        rw [Finset.mul_sum]
        apply Finset.sum_congr rfl
        intro u _
        by_cases a : m u = 0
        · simp [a]
        · have b := hc u (by omega)
          rcases b.2 with t|t
          · simp [z,t]
          · rw [b.1.mp t]; ring
      let g := fun u => z u * (x i u - x i p) ^ 2
      have zg : moment n g = 0 := by
        have q : moment n g = (1-2*x i p)*moment n f + x i p * moment n z := by
          unfold moment
          rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
          apply Finset.sum_congr rfl
          intro u _
          rcases binary i p with r|r <;> rcases binary i u with s|s <;>
            simp [g,f,r,s]
        rw [q,e]
        rcases binary i p with r|r <;> rw [r] <;> ring
      have t := vanish n g (fun u hu => mul_nonneg (by rcases nz u hu with r|r <;> omega)
        (sq_nonneg _)) zg w hw
      simp [g,h] at t
      exact sub_eq_zero.mp t
    have val (a : W → ℕ) (ha : ∀ w, 0 < a w → w ≠ p → z w = 0) :
        moment a z = a p := by
      unfold moment
      rw [Finset.sum_eq_single p]
      · have e : z p = 1 := (hc p hp).1.mpr rfl
        simp [e]
      · intro w _ h
        by_cases e : a w = 0
        · simp [e]
        · simp [ha w (by omega) h]
      · simp
    rw [val m (by
      intro w hw h
      exact (hc w hw).2.resolve_right (fun a => h ((hc w hw).1.mp a))),
      val n (by
        intro w hw h
        exact (nz w hw).resolve_right (fun a => h (forced w hw a)))] at avg
    omega
  have total := same unit unit
  simp only [moment,one,mul_one] at total
  funext w
  have e := vanish n (fun u => if m u = 0 then 1 else 0) (by intros; split <;> decide)
    (by
      have f : moment n (fun u => if m u = 0 then 1 else 0) =
          (∑ u, (n u : ℤ)) - ∑ u, (m u : ℤ) := by
        rw [← Finset.sum_sub_distrib]
        apply Finset.sum_congr rfl
        intro u _
        by_cases h : m u = 0
        · simp [h]
        · simp [eq u (by omega)]
      rw [f,total,sub_self])
  by_cases h : m w = 0
  · by_cases k : n w = 0
    · exact h.trans k.symm
    · simpa [h] using e w (by omega)
  exact eq w (by omega)

end Senate
#print axioms Senate.unique
