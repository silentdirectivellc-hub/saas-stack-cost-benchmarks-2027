# 2027 B2B SaaS Stack Cost & Attribution ROI Benchmarks (`StackAudit`)

Transparent, deterministic 2027 B2B SaaS pricing datasets, seat-tax consolidation benchmarks, and a zero-dependency Python 3 CLI estimator maintained by **StackAudit Media (Silent Directive LLC)**.

- **Live Interactive Stack Overlap Grader:** [https://bm12-stackaudit.pages.dev/](https://bm12-stackaudit.pages.dev/)
- **Ad Attribution 2027 Comparison (8 tools):** [https://bm12-stackaudit.pages.dev/ad-attribution-2027.html](https://bm12-stackaudit.pages.dev/ad-attribution-2027.html)
- **Contractor AI Receptionists & Field CRM (8 tools):** [https://bm12-stackaudit.pages.dev/contractor-ai-receptionist-2027.html](https://bm12-stackaudit.pages.dev/contractor-ai-receptionist-2027.html)
- **SMB Sales CRM & Outbound Seat Consolidation (4 tools):** [https://bm12-stackaudit.pages.dev/smb-crm-outbound-2027.html](https://bm12-stackaudit.pages.dev/smb-crm-outbound-2027.html)
- **Done-For-You 20-Tool Agency Audit PDF Pack ($49):** [https://bm12-stackaudit.pages.dev/checkout/agency-pdf-49](https://bm12-stackaudit.pages.dev/checkout/agency-pdf-49)

## Quick Start (Zero Dependencies, Python 3.9+)

```bash
# Run built-in math & dataset self-test
python3 stackaudit_cli.py --self-test

# Grade a 5-seat B2B agency stack ($18k/mo ad spend) and output Markdown
python3 stackaudit_cli.py --preset b2b_agency --markdown

# Grade a custom contractor stack with missed calls and live answering service
python3 stackaudit_cli.py \
  --tools enterprise_fsm,separate_quoting_app,reputation_followup,lead_agency_retainer \
  --ad-spend 6000 --seats 1 --receptionist-spend 1350 --missed-calls 14 --avg-deal 1850 \
  --json
```

## Included 2027 Reference Presets

| Profile | Current Stack | Lean Target | Hard Annual Savings | Modeled Recovery | Grade |
| :--- | ---: | ---: | ---: | ---: | :---: |
| `b2b_agency` — B2B Performance Agency (5 sales seats, $18k/mo ad spend) | $2,747/mo | $1,023/mo | **$20,688/yr** | $17,280/yr | `F` (28/100) |
| `home_service` — Home-Service Contractor (6 trucks, $6k/mo ads, live answering) | $3,597/mo | $724/mo | **$34,476/yr** | $198,204/yr | `F` (24/100) |
| `lean_saas` — Lean B2B SaaS / Info Brand (3 reps, $9k/mo ad spend) | $1,703/mo | $525/mo | **$14,136/yr** | $8,640/yr | `F` (25/100) |
| `dtc_ecom` — DTC E-Commerce Store ($25k/mo Meta/Google ad spend) | $1,277/mo | $178/mo | **$13,188/yr** | $24,000/yr | `F` (38/100) |

## Files Included

- `benchmarks_2027.json` — Complete 2027 pricing assumptions, legacy overlap baselines, reference presets, and 20 verified recurring SaaS benchmarks.
- `partner_matrix_2027.json` — Sanitized 20-partner directory with tracked `/t/<slug>` paths and channel compliance flags.
- `stackaudit_cli.py` — Standalone deterministic Python 3 estimator matching the live web grader dollar-for-dollar.
- `METHODOLOGY.md` — Exact formulas separating invoice-verifiable subscription cuts from modeled ad-attribution and missed-call capture lift.

## FTC 16 CFR Part 255 & 16 CFR 461.2 Disclosure

Outbound vendor links use first-party tracked `/t/<slug>` paths hosted on `bm12-stackaudit.pages.dev`. Silent Directive LLC may earn recurring referral commissions on qualified signups at no added cost to buyers. Cometly (Section 4.2) and ClickMagick are strictly inbound editorial placements. Silent Directive LLC is an independent commercial publisher with no government agency affiliation.

## License

MIT License — see [`LICENSE`](LICENSE).
