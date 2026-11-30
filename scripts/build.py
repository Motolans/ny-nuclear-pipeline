"""Build clean tables from data/raw and run checks.

Hard checks (identities and cross-table agreement) stop the build.
Run from the repo root:  python scripts/build.py
"""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, CLEAN = ROOT / "data" / "raw", ROOT / "data" / "clean"
CAPACITY_GW = {"LLWR": 1.0, "SMR": 0.25}          # from the table labels (1 GW, 250 MW)
PIPELINE_COMPOSITION = {                            # (n LLWR, n SMR), from the pipeline names
    "Single Pipeline 5 LLWRs": ("P-1a", 5, 0),
    "Single Pipeline 20 SMRs": ("P-1b", 0, 20),
    "Multiple in Parallel 2 LLWRs and 12 SMRs": ("P-2", 2, 12),
    "Multiple Sequential Pipelines 5 LLWRs": ("P-3a", 5, 0),
    "Multiple Sequential Pipelines 2 LLWRs and 12 Low Cost SMRs": ("P-3b", 2, 12),
    "Project by Project Procurements, 2 LLWRs and 12 SMRs (Significant SMR Activity Outside NY)": ("P-4", 2, 12),
}
failures = []
def hard(cond, msg):
    if not bool(cond):
        failures.append(msg)
        print("FAIL:", msg)

def money(s):
    return pd.to_numeric(s.astype(str).str.replace("$", "", regex=False).str.strip().replace("", pd.NA), errors="coerce")

# ---------- scenarios
sc = pd.read_csv(RAW / "appendix_d_scenarios.csv", dtype=str)
sc.columns = ["scenario","technology","policy","site","price_at_cod_bn","required_revenue_per_mwh",
              "pv_grant_bn","pv_anzec_bn","pv_total_bn","pi_debt_bn","pi_grant_bn","pi_state_equity_bn","pi_private_equity_bn"]
for c in sc.columns[4:]:
    sc[c] = money(sc[c])
blank_ok = ["pv_grant_bn","pi_grant_bn","pi_state_equity_bn"]
sc[blank_ok] = sc[blank_ok].fillna(0.0)
hard(len(sc) == 36, f"scenarios: expected 36 rows, got {len(sc)}")
hard(not sc.drop(columns=blank_ok).isna().any().any(), "scenarios: unexpected blanks outside grant/state-equity columns")
hard(((sc.pv_grant_bn + sc.pv_anzec_bn - sc.pv_total_bn).abs() <= 0.011).all(), "scenarios: PV total != grant + ANZEC")
sc["capacity_gw"] = sc.technology.map(CAPACITY_GW)
sc["plant"] = sc.technology + " " + sc.site.str.lower()
sc["pv_public_support_per_gw_bn"] = (sc.pv_total_bn / sc.capacity_gw).round(2)
sc["private_equity_per_gw_bn"] = (sc.pi_private_equity_bn / sc.capacity_gw).round(2)
sc["principal_investment_sum_bn"] = (sc.pi_debt_bn + sc.pi_grant_bn + sc.pi_state_equity_bn + sc.pi_private_equity_bn).round(2)
# NOTE: principal investment is NOT expected to equal price at COD. Appendix D defines COD as equity plus its
# required return plus the outstanding debt balance (including capitalized interest). A "sources vs COD"
# reconciliation was tried on 2026-11-30 and does not hold as an identity (see docs/LOG.md), so it is not a check.
sc.to_csv(CLEAN / "scenarios_clean.csv", index=False)

cap = sc[sc.policy == "Capped ANZEC"]
hard((cap.required_revenue_per_mwh == 100).all(), "scenarios: capped ANZEC (S-4) revenue is not 100 in all four cases")

# ---------- support tiers
st = pd.read_csv(RAW / "appendix_d_support_tiers_RECONSTRUCTED.csv")
st.columns = ["support_tier","plant","price_at_cod_bn","required_revenue_per_mwh"]
tier_order = ["No federal support","Federal ITC only","Federal ITC + debt","Base case"]
st["tier_order"] = st.support_tier.map({t: i for i, t in enumerate(tier_order)})
st["technology"] = st.plant.str.split().str[0]
st["site"] = st.plant.str.split().str[1].str.capitalize()
st = st.sort_values(["plant","tier_order"])
for p, g in st.groupby("plant"):
    hard(g.price_at_cod_bn.iloc[0] == g.price_at_cod_bn.iloc[1], f"tiers: ITC-only COD != no-support COD for {p}")
    hard(g.price_at_cod_bn.is_monotonic_decreasing, f"tiers: COD not non-increasing for {p}")
    hard((g.required_revenue_per_mwh.diff().dropna() < 0).all(), f"tiers: revenue not strictly decreasing for {p}")
base = sc[sc.scenario == "S-B"].set_index("plant")
for _, r in st[st.support_tier == "Base case"].iterrows():
    hard(abs(r.price_at_cod_bn - base.loc[r.plant, "price_at_cod_bn"]) < 0.005, f"tiers vs scenarios: base-case COD mismatch for {r.plant}")
    hard(r.required_revenue_per_mwh == base.loc[r.plant, "required_revenue_per_mwh"], f"tiers vs scenarios: base-case revenue mismatch for {r.plant}")
st["capacity_gw"] = st.technology.map(CAPACITY_GW)
st["price_at_cod_per_gw_bn"] = (st.price_at_cod_bn / st.capacity_gw).round(2)
st.to_csv(CLEAN / "support_tiers_clean.csv", index=False)

# ---------- pipelines
pl = pd.read_csv(RAW / "appendix_d_pipelines.csv")
pl.columns = ["pipeline","price_at_cod_bn","pv_public_support_bn","gw_2040","gw_2045","gw_2050"]
pl["pipeline_id"] = pl.pipeline.map(lambda x: PIPELINE_COMPOSITION[x][0])
pl["n_llwr"] = pl.pipeline.map(lambda x: PIPELINE_COMPOSITION[x][1])
pl["n_smr"] = pl.pipeline.map(lambda x: PIPELINE_COMPOSITION[x][2])
pl["nameplate_gw"] = pl.n_llwr * CAPACITY_GW["LLWR"] + pl.n_smr * CAPACITY_GW["SMR"]
hard((pl.nameplate_gw == 5).all(), "pipelines: nameplate capacity is not 5 GW for every pipeline")
hard(((pl.gw_2040 <= pl.gw_2045) & (pl.gw_2045 <= pl.gw_2050) & (pl.gw_2050 <= pl.nameplate_gw)).all(), "pipelines: GW-online series not non-decreasing or exceeds nameplate")
hard(pl.pv_public_support_bn.min() == 15.4 and pl.pv_public_support_bn.max() == 23.9, "pipelines: PV range is not 15.4-23.9 (the paper\'s stated range)")
# Decision D2: Appendix D sums unit PVs over every unit in the pipeline, so divide by nameplate, not GW online by 2050.
pl["pv_per_gw_nameplate_bn"] = (pl.pv_public_support_bn / pl.nameplate_gw).round(2)
pl["cod_per_gw_nameplate_bn"] = (pl.price_at_cod_bn / pl.nameplate_gw).round(2)
pl.to_csv(CLEAN / "pipelines_clean.csv", index=False)

print("RESULT:", "FAILED" if failures else "all hard checks passed", f"({len(failures)} failures)")
sys.exit(1 if failures else 0)