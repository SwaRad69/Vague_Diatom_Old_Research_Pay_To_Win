"""Audit an unchanged iTps1432 SBML and replay its published light-acclimation setup."""

import argparse
import ast
import hashlib
import json
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "models" / "Thaps_ML_model.xml"
NOTEBOOK = ROOT / "data" / "LDR_constraints.ipynb"
BCO_DATA = ROOT / "data" / "Tp_cyclostat.csv"
NOTEBOOK_SHA256 = "016ef502ee287f1e89e156d6086152eefbdbda8c13781db180b3ce0d83d57468"
BCO_MD5 = "fddf1a5859093e7f41ff14030a1f85c8"
LIGHT_RECIPES = {5: "absorbLL", 60: "absorbML", 200: "absorbHL"}
# Measured growth and saved Fig. 3A replay, respectively, from the pinned notebook.
GROWTH_REFERENCES_PER_DAY = {
    5: (0.20, 0.1992901479750177),
    60: (0.85, 0.8470114030366479),
    200: (1.54, 1.5344086154479482),
}
CORE_REACTIONS = (
    "DM_biomass_c", "biomass_frustule_c", "EX_sio4h4_e",
    "SIO4H4t_e", "EX_co2_e", "EX_hco3_e", "EX_o2_e", "EX_no3_e",
    "EX_pi_e", "PSII_u", "ATPM_c",
)
DOC_SPECIES = (
    "glyclt", "fol", "co", "cyan", "cynt", "tcynt", "lac__D", "etoh", "urea",
    "dmsp", "glyb", "Nactaur", "frmd", "urate", "ac", "chol", "ura", "xan",
    "uacgam", "glu__L", "asp__L", "dhps", "for", "ile__L", "leu__L",
    "val__L", "asn__L", "ala__L", "gln__L", "his__L", "ser__L", "thr__L",
    "gly", "pro__L", "atp", "amp",
)


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def published_light_inputs(path, irradiance):
    if digest(path) != NOTEBOOK_SHA256:
        raise ValueError("The notebook checksum differs from the pinned author revision.")
    notebook = json.loads(path.read_text(encoding="utf-8"))
    absorption_key = LIGHT_RECIPES[irradiance]
    keys = {
        absorption_key, "cool_white", "I", "lwrGross", "uprGross", "D1_m", "D1_b",
        "pgchla", "pgDW", "cells_mL", "NGAM", "MMR", "MMR_se", "LDR", "avail_C",
        "divide_h", "mu_d", "GAM_val",
    }
    assignments = {}
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] != "code" or not source.startswith(("absorbLL =", "I =")):
            continue
        for statement in ast.parse(source).body:
            if isinstance(statement, ast.Assign):
                name, = statement.targets
                if name.id in keys:
                    assignments[name.id] = ast.literal_eval(statement.value)
    if assignments.keys() != keys:
        raise ValueError(f"Missing notebook inputs: {sorted(keys - assignments.keys())}")
    index = assignments["I"].index(irradiance)
    inputs = {name: value[index] for name, value in assignments.items() if isinstance(value, list)}
    return inputs, assignments[absorption_key], assignments["cool_white"]


def apply_published_conditions(model, inputs, absorption, spectrum, reaction_type):
    """Apply the authors' Fig. 3a preparation to a caller-owned model copy."""
    from cobra import Metabolite

    reactions = model.reactions
    irradiance = inputs["I"]
    dry_mass_per_cell = inputs["pgDW"] * 1e-12
    chlorophyll_per_dw = inputs["pgchla"] * 1e-9 / dry_mass_per_cell
    biomass_density = inputs["cells_mL"] * 1e3 * dry_mass_per_cell
    dilution = inputs["mu_d"] / 24
    available_carbon = inputs["avail_C"]
    chrysolaminarin_fraction = inputs["divide_h"]

    gam = reaction_type("GAM")
    chrysolaminarin = reaction_type("sink_chryso_c")
    triose = reaction_type("sink_g3p_h")
    model.add_metabolites([Metabolite("GAM_const_c", compartment="c")])
    model.add_reactions([gam, chrysolaminarin, triose])
    gam_cost = inputs["GAM_val"]
    gam.build_reaction_from_string(
        f"GAM_const_c + {gam_cost} atp_c + {gam_cost} h2o_c --> "
        f"{gam_cost} adp_c + {gam_cost} h_c + {gam_cost} pi_c"
    )
    reactions.get_by_id(f"bof{irradiance}_c").add_metabolites({model.metabolites.GAM_const_c: 1})
    chrysolaminarin.build_reaction_from_string("chryso_c <-- ")
    triose.build_reaction_from_string("g3p_h <-- ")
    chrysolaminarin.lower_bound = (
        -available_carbon * chrysolaminarin_fraction * 1e-3 * chlorophyll_per_dw / 6
    )
    triose.lower_bound = (
        -available_carbon * (1 - chrysolaminarin_fraction) * 1e-3 * chlorophyll_per_dw / 3
    )

    for exchange, concentration_mm in {
        "EX_no3_e": 0.250, "EX_pi_e": 0.050, "EX_so4_e": 28.8,
        "EX_sio4h4_e": 0.106, "EX_cncbl3_e": 3.69e-7,
    }.items():
        reactions.get_by_id(exchange).lower_bound = -concentration_mm * dilution / biomass_density
    reactions.EX_co2_e.lower_bound = (
        -0.21033224 * 0.0107215 / (0.000688433 + 0.0107215) * chlorophyll_per_dw
    )
    reactions.EX_hco3_e.lower_bound = (
        -0.226824637 * 1.72733 / (0.286767672 + 1.72733) * chlorophyll_per_dw
    )
    if set(absorption) != set(spectrum) or len(spectrum) != 15:
        raise ValueError("The notebook's light spectrum must have 15 matching bands.")
    for exchange, fraction in spectrum.items():
        flux = irradiance * fraction * absorption[exchange] * (3600 / 1e7) * chlorophyll_per_dw
        reactions.get_by_id(exchange).bounds = (-flux, -0.9999 * flux)
    reactions.EX_o2_e.bounds = (-10000, 10000)

    damage = inputs["D1_m"] * irradiance + inputs["D1_b"]
    quinone = 2 - damage
    reactions.PSII_u.reaction = (
        f"2.0 h2o_u + {2 * quinone} h_h + 4.0 p680_exc_u + {quinone} pq_u + "
        f"{damage} ps2d1_u --> 4.0 h_u + o2_u + 4.0 p680_u + "
        f"{quinone} pqh2_u + {damage} ps2d1_exc_u"
    )
    reactions.PSII_u.bounds = (
        inputs["lwrGross"] * chlorophyll_per_dw, inputs["uprGross"] * chlorophyll_per_dw
    )

    def flux_sum(ids):
        return sum(reactions.get_by_id(rid).flux_expression for rid in ids)

    doc_flux = sum(
        model.metabolites.get_by_id(f"{name}_e").elements["C"]
        * reactions.get_by_id(f"EX_{name}_e").flux_expression
        for name in DOC_SPECIES
    )
    # The verified notebook's DOC values are given in µmol C (mg Chl a h)⁻¹.
    doc_rate = {5: 0.26, 60: 2.43, 200: 3.95}[irradiance] * 1e-3 * chlorophyll_per_dw
    light_respiration = flux_sum(
        ("RUBISO_h", "MEHLER_h", "PTOX_h", "GOX_x", "GOX_m", "AOX_m", "CYOO_m")
    )
    maintenance_respiration = flux_sum(("PDH_E1a_m", "IDH_m", "ICDH_m", "OGDH_E1_m"))
    maintenance_ci = 1.96 * inputs["MMR_se"]
    model.add_cons_vars([
        model.problem.Constraint(doc_flux, lb=doc_rate, ub=doc_rate, name="notebook_DOC"),
        model.problem.Constraint(
            light_respiration, lb=inputs["LDR"] * 1e-3 * chlorophyll_per_dw,
            ub=10000, name="notebook_LDR"
        ),
        model.problem.Constraint(
            maintenance_respiration,
            lb=(inputs["MMR"] - maintenance_ci) * 1e-3 * chlorophyll_per_dw,
            ub=(inputs["MMR"] + maintenance_ci) * 1e-3 * chlorophyll_per_dw,
            name="notebook_MMR",
        ),
    ])
    reactions.CEF_h.upper_bound = 0.380324527
    reactions.ATPM_c.upper_bound = inputs["NGAM"]
    reactions.DM_biomass_c.upper_bound = 10000
    reactions.DM_eps_c.upper_bound = 0
    model.objective = "DM_biomass_c"


def inspect_reactions(model, ids):
    return {
        rid: {"bounds": model.reactions.get_by_id(rid).bounds,
              "equation": model.reactions.get_by_id(rid).reaction}
        for rid in ids
    }


def solve(model, biomass_reaction, parsimonious=None):
    solution = model.optimize()
    output = {"status": solution.status}
    if solution.status != "optimal":
        return output
    output["fba_objective_value"] = float(solution.objective_value)
    if parsimonious is not None:
        solution = parsimonious(model, fraction_of_optimum=1.0)
    output["fluxes"] = {rid: float(solution.fluxes[rid]) for rid in (*CORE_REACTIONS, biomass_reaction)}
    output["biomass_flux_per_day"] = 24 * output["fluxes"]["DM_biomass_c"]
    return output


def check_bco_file(path):
    if not path.is_file():
        return {"status": "missing", "expected_md5": BCO_MD5}
    actual = digest(path, "md5")
    return {
        "status": "verified" if actual == BCO_MD5 else "checksum mismatch",
        "actual_md5": actual, "expected_md5": BCO_MD5,
    }


def run(args, cache):
    # COBRApy creates a repository cache at import. Use a writable private cache
    # for this run, without changing the user profile or the model files.
    with patch("appdirs.user_cache_dir", return_value=cache):
        import cobra
        import libsbml
        import optlang
        from cobra.flux_analysis import pfba
        from cobra.util.solver import linear_reaction_coefficients

    initial_sha = digest(args.model)
    configuration = cobra.Configuration()
    configuration.lower_bound = -10000
    configuration.upper_bound = 10000
    configuration.solver = "glpk"
    configuration.tolerance = 1e-8
    original = cobra.io.read_sbml_model(args.model)
    model_name = original.name or ""
    irradiance = next(
        (level for level in LIGHT_RECIPES if f"acclimated to {level} " in model_name), None
    )
    if original.id != "iTps1432" or irradiance is None:
        raise ValueError("This baseline requires an iTps1432 5, 60, or 200 µmol-photon model.")
    biomass_reaction = f"bof{irradiance}_c"
    measured, reference = GROWTH_REFERENCES_PER_DAY[irradiance]
    photons = tuple(sorted(r.id for r in original.exchanges if r.id.startswith("EX_photon")))
    ids = (*CORE_REACTIONS, biomass_reaction, *photons)
    original_records = inspect_reactions(original, ids)
    objective = {r.id: k for r, k in linear_reaction_coefficients(original).items()}
    output = {
        "python": sys.version.split()[0], "cobrapy": cobra.__version__,
        "libsbml": libsbml.getLibSBMLDottedVersion(), "optlang": optlang.__version__,
        "solver": "glpk", "solver_feasibility_tolerance": 1e-8,
        "model_id": original.id, "model_name": original.name, "sha256": initial_sha,
        "counts": {"reactions": len(original.reactions), "metabolites": len(original.metabolites),
                   "genes": len(original.genes)},
        "original_objective": objective, "original_direction": original.objective.direction,
        "original_reactions": original_records, "unmodified_fba": solve(original, biomass_reaction),
        "published_growth_per_day": measured,
        "author_notebook_replay_per_day": reference,
        "bco_dmo_746398": check_bco_file(args.dataset),
    }
    if not args.original_only:
        inputs, absorption, spectrum = published_light_inputs(args.notebook, irradiance)
        prepared = original.copy()
        apply_published_conditions(prepared, inputs, absorption, spectrum, cobra.Reaction)
        replay = solve(prepared, biomass_reaction, pfba)
        output["published_recipe_on_copy"] = replay
        output["prepared_bounds"] = {
            rid: prepared.reactions.get_by_id(rid).bounds for rid in ids
        }
        if replay["status"] == "optimal":
            flux = replay["biomass_flux_per_day"]
            output["delta_vs_notebook_per_day"] = flux - reference
            output["matches_notebook_growth_at_1e-5_per_day"] = math.isclose(
                flux, reference, abs_tol=1e-5, rel_tol=0
            )
    if digest(args.model) != initial_sha or inspect_reactions(original, ids) != original_records:
        raise RuntimeError("The original SBML or model state changed during the test.")
    if objective != {r.id: k for r, k in linear_reaction_coefficients(original).items()}:
        raise RuntimeError("The original model objective changed during the test.")
    output["original_model_preserved"] = True
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--notebook", type=Path, default=NOTEBOOK)
    parser.add_argument("--dataset", type=Path, default=BCO_DATA)
    parser.add_argument("--original-only", action="store_true", help="Audit and solve only the untouched model.")
    args = parser.parse_args()
    try:
        with TemporaryDirectory(prefix="diatom-baseline-") as cache:
            output = run(args, cache)
    except (ImportError, OSError, ValueError, KeyError, RuntimeError) as exc:
        parser.exit(2, f"Baseline blocked: {exc}\n")
    print(json.dumps(output, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
