"""M1: symbolic + numerical checks for the EDI/EPV/REV analysis.

Checks (all pure algebra / arithmetic, no agent involved):
  1. EDI is not invariant under V -> aV + b.
  2. EDI has the wrong sign when V_with < 0 < V_without.
  3. EDI is undefined at V_with = 0 and diverges as V_with -> 0+.
  4. EDI is not identifiable: S1/S2/S3 semantics give different values.
  5. EPV == FPV * EDI, i.e. it is a discounted FPV, and collapses to 0 when EDI = 0.
  6. The proposed CD measure IS invariant under affine rescaling of the
     underlying value (differences on a normalised scale).
"""
import json
import sympy as sp

out = {}

# ---- 1. non-invariance under affine rescaling -------------------------------
Vw, Vwo, a, b = sp.symbols("Vw Vwo a b", positive=True)
EDI = 1 - Vwo / Vw
EDI_rescaled = 1 - (a * Vwo + b) / (a * Vw + b)
diff = sp.simplify(EDI - EDI_rescaled)
out["1_affine_invariance"] = {
    "EDI(Vw=10,Vwo=2)": float(EDI.subs({Vw: 10, Vwo: 2})),
    "EDI(Vw=110,Vwo=102)": float(EDI.subs({Vw: 110, Vwo: 102})),
    "symbolic_difference_is_identically_zero?": sp.simplify(diff) == 0,
    "difference_formula": str(sp.factor(diff)),
    "invariant_only_when_b_equals_0": sp.simplify(diff.subs(b, 0)) == 0,
}

# ---- 2. sign failure --------------------------------------------------------
case = {Vw: -5, Vwo: -1}
out["2_sign_failure"] = {
    "V_with": -5, "V_without": -1,
    "EDI": float(EDI.subs(case)),
    "true_relation": "without-continuity value is HIGHER; dependency should be negative",
    "reported": "0.80 (implies high dependency)",
}

# ---- 3. pole at Vw = 0 ------------------------------------------------------
eps = sp.symbols("eps", positive=True)
out["3_pole"] = {
    "EDI_at_Vw_0": "undefined (division by zero)",
    "limit_Vw_to_0_plus_with_Vwo_pos": str(sp.limit(1 - sp.Rational(1, 2) / eps, eps, 0, "+")),
}

# ---- 4. non-identifiability across counterfactual semantics -----------------
Vw_val = 100.0
scen = {}
for rho in (0.05, 0.2, 0.5, 0.8):
    scen[f"S3_rho={rho}"] = round(1 - (rho * Vw_val) / Vw_val, 4)
scen["S1_no_successor"] = round(1 - 0.0 / Vw_val, 4)          # value without continuity = 0
scen["S2_full_successor"] = round(1 - Vw_val / Vw_val, 4)     # fully carried forward
out["4_non_identifiability"] = {
    "fixed_scenario_Vw": Vw_val,
    "EDI_by_semantics": scen,
    "spread": f"{min(scen.values())} .. {max(scen.values())}",
    "note": "S1 makes EDI identically 1 for ANY Vw>0, so EDI carries zero information under S1",
}

# ---- 5. EPV redundancy ------------------------------------------------------
EDI_s, FPV = sp.symbols("EDI FPV")
EPV = EDI_s * FPV
out["5_epv_redundancy"] = {
    "EPV_formula": str(EPV),
    "EPV_when_EDI_0": str(EPV.subs(EDI_s, 0)),
    "EPV_when_EDI_1": str(sp.simplify(EPV.subs(EDI_s, 1))),
    "statement": "EPV is FPV times a factor <=1 in the intended domain: a discounted FPV, not a new quantity",
}

# ---- 6. proposed CD is affine-invariant -------------------------------------
# CD = (U* - U_neg) / U*.  Apply an affine change to the *underlying* utility u
# before normalisation: u -> a*u + b. After re-normalising to [0,1] the
# differences are unchanged. Demonstrate numerically on a fixed outcome table.
raw = {"with_continuity": 7.0, "without": 3.0, "null": 1.0}
def cd(u):
    U_star = u["with_continuity"] - u["null"]
    U_neg = u["without"] - u["null"]
    return (U_star - U_neg) / U_star
raw_a = {k: 3.7 * v + 11.0 for k, v in raw.items()}
raw_b = {k: 0.25 * v - 40.0 for k, v in raw.items()}
out["6_CD_affine_invariance"] = {
    "CD_original": round(cd(raw), 6),
    "CD_after_3.7v+11": round(cd(raw_a), 6),
    "CD_after_0.25v-40": round(cd(raw_b), 6),
    "invariant": abs(cd(raw) - cd(raw_a)) < 1e-9 and abs(cd(raw) - cd(raw_b)) < 1e-9,
    "caveat": "invariance holds, but CD still needs the unobservable U_neg counterfactual",
}

json.dump(out, open("results/M1_metric_analysis.json", "w"), indent=1)
print(json.dumps(out, indent=1))
