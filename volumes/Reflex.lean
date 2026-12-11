import Lean

namespace Reflex
structure Config where
  growth : Int
  quiet : Int
  denominator : Int
  threshold : Int
  clip : Int
  amplitude : Int
  relief : Bool
  flip : Bool
  switching : Bool
  delay : Nat

def seam (flip : Bool) (x : Int) : Int := if flip then -x else x

theorem seam_involutive (x : Int) : seam true (seam true x) = x := by
  simp [seam]

-- Numerators at a shared next-tick denominator. The positive denominator is 8.
theorem crossing (x : Int) (h : 0 < x) :
    7*x < 8*x ∧ 8*x = 8*x ∧ 8*x < 9*x := by omega

abbrev Readout := Int × Int × Int × Bool

-- Store a trace numerator and exact shared denominator. Keep past motions
-- newest first. Even a one-tick return can only use a previous motion.
def run (cfg : Config) (inputs : List (Int × Bool))
    (trace : Int := 0) (den : Int := 1) (armed : Bool := true)
    (history : List Int := []) : List Readout :=
  match inputs with
  | [] => []
  | (u, enabled) :: rest =>
    let returned := if cfg.relief then seam cfg.flip (history.getD (cfg.delay - 1) 0) else 0
    let armed' := if cfg.switching && returned != 0 then false
                  else if u != 0 then true else armed
    let g := if armed' then cfg.growth else cfg.quiet
    let den' := den * cfg.denominator
    let x := max (-cfg.clip * den') (min (cfg.clip * den') (g*trace + (u + returned)*den'))
    let command := if x >= cfg.threshold * den' then cfg.amplitude
                   else if x <= -cfg.threshold * den' then -cfg.amplitude else 0
    let realized := if enabled then command else 0
    (x, command, realized, armed') :: run cfg rest x den' armed' (realized :: history)

end Reflex
