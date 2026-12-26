# StackAudit 2027 Deterministic Methodology (`v2027.1`)

## 1. Hard Monthly Subscription Savings (Invoice-Verifiable)

For each selected legacy tool `i`, monthly cost is:
- `monthly_usd * seats` if `per_seat == true` (zero when `seats == 0`)
- `monthly_usd` if `per_seat == false`
- Plus user-entered monthly live answering service / CSR allocation.

Duplicate tools within the same functional `overlap_group` (`attribution`, `sales_crm`, `field_crm`, `outbound_ops`, `local_leads`, `creator_video`) are flagged as redundant spend equal to the sum of all overlapping tools below the highest-cost tool in that group.

`hard_monthly_savings_usd = max(0, current_monthly_stack_usd - recommended_monthly_stack_usd)`

## 2. Modeled Attribution Spend-Leak Recovery (Separated from Hard Cuts)

When `has_server_side_capi == false` and `monthly_ad_spend >= $1,000`:
- Baseline unattributed dark-funnel misallocation rate: `12%`
- Residual variance with server-side CAPI & offline conversion sync: `4%`
- Conservative recoverable efficiency rate: `8%` (`0.08 * monthly_ad_spend`)

## 3. Modeled Missed-Call Revenue Recovery (Home Services / Local)

When `missed_calls_per_week > 0` and `avg_deal_value > 0`:
- `missed_call_leak_monthly_usd = round(missed_calls_per_week * 4.33 * 0.22 * avg_deal_value * 0.65)`
  - `4.33`: average weeks per calendar month
  - `0.22`: conservative homeowner close rate
  - `0.65`: capture lift from instant 24/7 AI answering vs voicemail abandonment

## 4. Parity Guarantee

`stackaudit_cli.py` and the browser JavaScript engine inside `bm12-stackaudit.pages.dev` are continuously verified via automated self-tests for exact integer dollar parity across all presets.
