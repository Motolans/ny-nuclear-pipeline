# Data dictionary and decisions

Dollar basis: 2025$. Present values (PV) are discounted to 2026 at the nominal societal discount rate of 7.62% and then de-escalated to 2025$ (Appendix D, via summary: **verify pp. D-6 to D-7**).

## Columns (scenarios_clean.csv)
| Column | Meaning |
|---|---|
| scenario | S-B base case; S-1 to S-8 policy variants |
| technology | LLWR (large light water reactor, 1 GW) or SMR (small modular reactor, 250 MW) |
| policy | Policy support variant |
| site | Greenfield or brownfield |
| price_at_cod_bn | Price at commercial operation date, $B: equity plus its required return plus the outstanding debt balance including capitalized interest (Appendix D, via summary) |
| required_revenue_per_mwh | Revenue level, $/MWh: a fixed price under a PPA or ANZEC contract for 25 years, escalating with inflation, set so operator equity earns its required return on the purchase price at COD (via summary) |
| pv_grant_bn, pv_anzec_bn, pv_total_bn | PV of state public support: grants, ANZECs, and their sum. State equity is excluded because it is repaid with return |
| pi_debt_bn, pi_grant_bn, pi_state_equity_bn, pi_private_equity_bn | Principal investment by source |
| capacity_gw | 1.0 for LLWR, 0.25 for SMR (from the table labels) |
| pv_public_support_per_gw_bn | pv_total_bn / capacity_gw (my arithmetic, not the paper's) |
| private_equity_per_gw_bn | pi_private_equity_bn / capacity_gw |
| principal_investment_sum_bn | Sum of the four principal-investment sources; informational, not expected to equal COD price |

Policy variants: "40% State" is 40% of capital not covered by debt; "80% State" is a majority state shareholding of 80% of costs after debt; "40% Grant" funds an equal percentage from a grant; "Capped ANZEC" caps ANZEC revenue at $100/MWh (the revenue level equals 100 in all four plant cases, so it behaves as a design target). (Via summary: **verify pp. D-13 to D-14**.)

## Pipelines (pipelines_clean.csv)
IDs P-1a, P-1b and P-3b are named in the paper's text; P-2 is the $23.9B parallel pipeline; P-3a and P-4 are inferred from table order. Pipeline PV is the sum of unit-level PVs for every unit in the pipeline (Appendix D example for P-1a: 5.97 + 3.52 + 3.22 + 3.39 + 2.89 = 19.0; via summary, **verify pp. D-18 to D-27**).

## Decisions
- **D1 (2026-10-20):** support tiers S-R0, S-R1, S-R2 and S-B are shown as four ordered tiers; S-R1 (ITC only) has the same COD as S-R0 because the ITC arrives at or after COD.
- **D2 (2026-11-30):** pipeline per-GW values divide PV by 5 GW of nameplate capacity, not by GW online by 2050. Reason: Appendix D sums all units' PVs, including units finished after 2050. This supersedes the 2026-10-27 figure of 4.95 for the single SMR pipeline (correct value 3.96).
- **D3:** "state public support" is PV of grants plus ANZECs. It excludes the federal ITC and federal debt, and excludes state equity (repaid).
- **D4:** S-R0 excludes both federal and state support per the text of Appendix D, though the Table D-1 header reads "No Federal Support" (an inconsistency in the source).
- **D5 (2026-11-30):** a "principal investment sources vs. COD price" reconciliation is not used as a check. COD includes returns and capitalized interest, so the two are not an identity. The earlier "brownfield gap" is probably not an error in the data.
- **D6:** public-comment analysis deferred; scope for installment 3 is the pipelines.