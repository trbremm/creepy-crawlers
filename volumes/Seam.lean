import Lean

namespace VolumeSeam

abbrev Arrow := Int × Int
abbrev Stream := Nat → Arrow

def half (v : Arrow) : Arrow := (-v.1, -v.2)
def add (a b : Arrow) : Arrow := (a.1 + b.1, a.2 + b.2)
def transform (flip : Bool) (v : Arrow) := if flip then half v else v
def delay (ticks : Nat) (s : Stream) (t : Nat) : Arrow :=
  if ticks ≤ t then s (t - ticks) else (0, 0)
def path (flip : Bool) (ticks : Nat) (s : Stream) (t : Nat) : Arrow :=
  transform flip (delay ticks s t)
def join (flip₁ flip₂ : Bool) (d₁ d₂ : Nat) (a b : Stream) (t : Nat) : Arrow :=
  add (path flip₁ d₁ a t) (path flip₂ d₂ b t)

theorem half_twice (v : Arrow) : half (half v) = v := by
  cases v
  simp [half]

theorem cancel (v : Arrow) : add v (half v) = (0, 0) := by
  simp only [add, half, Prod.mk.injEq]
  constructor <;> omega

theorem aligned_cancel (d : Nat) (a : Stream) (t : Nat) :
    join false true d d a a t = (0, 0) := by
  exact cancel (delay d a t)

theorem misaligned_example :
    join false true 1 2 (fun _ => (1, 0)) (fun _ => (1, 0)) 1 = (1, 0) := by
  decide

theorem before_arrival (flip : Bool) (d t : Nat) (a : Stream) (h : t < d) :
    path flip d a t = (0, 0) := by
  cases flip <;> simp [path, transform, delay, Nat.not_le.mpr h, half]

theorem delayed_return_uses_earlier_tick (d t : Nat) (hd : 0 < d) (ht : d ≤ t) :
    t - d < t := by omega

end VolumeSeam
