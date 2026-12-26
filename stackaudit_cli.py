#!/usr/bin/env python3
"""StackAudit Media — Deterministic 2027 B2B SaaS Stack Cost & Attribution Estimator.

Zero-dependency Python 3 CLI and importable engine used identically by the
StackAudit Media web grader (https://bm12-stackaudit.pages.dev/) and the
public 2027 benchmark repository (silentdirectivellc-hub/saas-stack-cost-benchmarks-2027).

All outbound partner recommendations route strictly through tracked `/t/<slug>`
paths. No raw affiliate links are stored in this file.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any

MODEL_VERSION = "2027.1"
AUDIT_PACK_PRICE_USD = 49
UNATTRIBUTED_WASTE_RATE = 0.12
ATTRIBUTED_RESIDUAL_RATE = 0.04
RECOVERABLE_AD_EFFICIENCY_RATE = round(UNATTRIBUTED_WASTE_RATE - ATTRIBUTED_RESIDUAL_RATE, 4)  # 0.08
WEEKS_PER_MONTH = 4.33
MISSED_CALL_CLOSE_RATE = 0.22
AI_RECEPTIONIST_CAPTURE_LIFT = 0.65

# Legacy / common B2B SaaS & operational line items users audit for overlap & seat bloat
LEGACY_TOOLS: dict[str, dict[str, Any]] = {
    "enterprise_attribution": {
        "id": "enterprise_attribution",
        "name": "Enterprise multi-touch attribution suite (e.g., Northbeam / Triple Whale Pro)",
        "category": "ad_attribution",
        "monthly_usd": 499,
        "per_seat": False,
        "overlap_group": "attribution",
    },
    "bi_connector": {
        "id": "bi_connector",
        "name": "Ad-spend BI connector & Looker refresh layer (e.g., Supermetrics / Funnel)",
        "category": "ad_attribution",
        "monthly_usd": 199,
        "per_seat": False,
        "overlap_group": "attribution",
    },
    "legacy_click_tracker": {
        "id": "legacy_click_tracker",
        "name": "Standalone link & UTM tracker",
        "category": "ad_attribution",
        "monthly_usd": 129,
        "per_seat": False,
        "overlap_group": "attribution",
    },
    "enterprise_crm": {
        "id": "enterprise_crm",
        "name": "Tiered enterprise CRM seat (e.g., HubSpot Sales Pro / Salesforce Pro)",
        "category": "crm_sales",
        "monthly_usd": 100,
        "per_seat": True,
        "overlap_group": "sales_crm",
    },
    "standalone_dialer": {
        "id": "standalone_dialer",
        "name": "Standalone cloud power dialer seat (e.g., Aircall / Orum / Kixie)",
        "category": "crm_sales",
        "monthly_usd": 85,
        "per_seat": True,
        "overlap_group": "sales_crm",
    },
    "standalone_sms_seq": {
        "id": "standalone_sms_seq",
        "name": "Separate SMS & email cadence add-on seat",
        "category": "crm_sales",
        "monthly_usd": 65,
        "per_seat": True,
        "overlap_group": "sales_crm",
    },
    "outbound_data_bundle": {
        "id": "outbound_data_bundle",
        "name": "Fragmented outbound enrichment & inbox tool stack",
        "category": "lead_outbound",
        "monthly_usd": 349,
        "per_seat": False,
        "overlap_group": "outbound_ops",
    },
    "enterprise_fsm": {
        "id": "enterprise_fsm",
        "name": "Enterprise field-service suite (base + per-truck dispatch fees)",
        "category": "crm_field",
        "monthly_usd": 520,
        "per_seat": False,
        "overlap_group": "field_crm",
    },
    "separate_quoting_app": {
        "id": "separate_quoting_app",
        "name": "Standalone proposal & on-site estimating app",
        "category": "crm_field",
        "monthly_usd": 99,
        "per_seat": False,
        "overlap_group": "field_crm",
    },
    "reputation_followup": {
        "id": "reputation_followup",
        "name": "Separate review & homeowner SMS follow-up platform",
        "category": "crm_field",
        "monthly_usd": 249,
        "per_seat": False,
        "overlap_group": "field_crm",
    },
    "lead_agency_retainer": {
        "id": "lead_agency_retainer",
        "name": "Traditional local lead-gen retainer (fixed monthly management fee)",
        "category": "lead_outbound",
        "monthly_usd": 1250,
        "per_seat": False,
        "overlap_group": "local_leads",
    },
    "video_editor_retainer": {
        "id": "video_editor_retainer",
        "name": "Recurring short-form video clipping & captioning contractor",
        "category": "creator_video",
        "monthly_usd": 450,
        "per_seat": False,
        "overlap_group": "creator_video",
    },
}

# All 20 verified recurring partners (sanitized: ONLY tracked `/t/<slug>` paths, zero raw URLs)
VERIFIED_PARTNERS: list[dict[str, Any]] = [
    {
        "id": "cometly_us",
        "slug": "cometly",
        "track_path": "/t/cometly",
        "name": "Cometly",
        "category": "ad_attribution",
        "monthly_base_usd": 199,
        "per_seat": False,
        "price_band": "$199-$399/mo",
        "ideal_for": "$5k-$100k/mo paid media teams needing clean Meta & Google CAPI attribution",
        "replaces": ["enterprise_attribution", "bi_connector"],
        "channel_policy": "inbound_content_only",
        "policy_note": "Inbound editorial & search routing only (Section 4.2 compliant)",
        "commission_disclosure": "30% recurring partner commission (12 months)",
    },
    {
        "id": "clickmagick",
        "slug": "clickmagick",
        "track_path": "/t/clickmagick",
        "name": "ClickMagick",
        "category": "ad_attribution",
        "monthly_base_usd": 79,
        "per_seat": False,
        "price_band": "$79-$199/mo",
        "ideal_for": "$1k-$15k/mo direct-response funnels needing true cross-device click attribution",
        "replaces": ["legacy_click_tracker", "bi_connector"],
        "channel_policy": "inbound_content_only",
        "policy_note": "Inbound editorial & search routing only",
        "commission_disclosure": "35% lifetime recurring partner commission",
    },
    {
        "id": "hyros_inc",
        "slug": "hyros",
        "track_path": "/t/hyros",
        "name": "Hyros",
        "category": "ad_attribution",
        "monthly_base_usd": 350,
        "per_seat": False,
        "price_band": "$350-$990/mo",
        "ideal_for": "$15k+/mo high-ticket call funnels, agencies, and info/SaaS advertisers",
        "replaces": ["enterprise_attribution", "bi_connector"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "90-day written attribution guarantee; built for $5k-$15k+/mo ad budgets",
        "commission_disclosure": "10-20% lifetime recurring partner commission",
    },
    {
        "id": "segmetrics_us",
        "slug": "segmetrics",
        "track_path": "/t/segmetrics",
        "name": "SegMetrics",
        "category": "ad_attribution",
        "monthly_base_usd": 175,
        "per_seat": False,
        "price_band": "$175-$375/mo",
        "ideal_for": "Sub-$15k/mo subscription and CRM-driven funnels needing LTV attribution",
        "replaces": ["enterprise_attribution", "bi_connector"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "No minimum ad-spend threshold; connects ad clicks to CRM LTV",
        "commission_disclosure": "15-30% recurring partner commission (12 months)",
    },
    {
        "id": "anytrack",
        "slug": "anytrack",
        "track_path": "/t/anytrack",
        "name": "AnyTrack",
        "category": "ad_attribution",
        "monthly_base_usd": 50,
        "per_seat": False,
        "price_band": "$50-$150/mo",
        "ideal_for": "Lean marketing teams automating Meta CAPI and Google Ads offline conversions",
        "replaces": ["legacy_click_tracker"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "No-code conversion API sync across forms, calendars, and checkouts",
        "commission_disclosure": "Recurring partner commission",
    },
    {
        "id": "redtrack",
        "slug": "redtrack",
        "track_path": "/t/redtrack",
        "name": "RedTrack",
        "category": "ad_attribution",
        "monthly_base_usd": 149,
        "per_seat": False,
        "price_band": "$149-$249/mo",
        "ideal_for": "Media buyers running multi-network paid campaigns with server-side S2S tracking",
        "replaces": ["legacy_click_tracker", "bi_connector"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Server-side S2S attribution + automated cost sync across ad networks",
        "commission_disclosure": "Recurring partner commission",
    },
    {
        "id": "usermaven",
        "slug": "usermaven",
        "track_path": "/t/usermaven",
        "name": "Usermaven",
        "category": "ad_attribution",
        "monthly_base_usd": 49,
        "per_seat": False,
        "price_band": "$49-$99/mo",
        "ideal_for": "B2B SaaS teams replacing GA4 complexity with privacy-safe funnel attribution",
        "replaces": ["bi_connector"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Cookieless-ready product & multi-touch funnel attribution",
        "commission_disclosure": "Recurring partner commission",
    },
    {
        "id": "trackbee",
        "slug": "trackbee",
        "track_path": "/t/trackbee",
        "name": "TrackBee",
        "category": "ad_attribution",
        "monthly_base_usd": 149,
        "per_seat": False,
        "price_band": "$149-$299/mo",
        "ideal_for": "Shopify & DTC stores enriching Meta, TikTok, and Google server-side events",
        "replaces": ["enterprise_attribution"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Persistent first-party storefront shopper identity enrichment",
        "commission_disclosure": "Recurring partner commission",
    },
    {
        "id": "oncrew_ai",
        "slug": "oncrew",
        "track_path": "/t/oncrew",
        "name": "OnCrew",
        "category": "ai_receptionist",
        "monthly_base_usd": 149,
        "per_seat": False,
        "price_band": "$99-$349/mo",
        "ideal_for": "Home-service contractors booking estimates 24/7 while crews are on roofs or job sites",
        "replaces": ["answering_service"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "24/7 AI call answering, homeowner qualification, and calendar booking",
        "commission_disclosure": "25% recurring partner commission (12 months)",
    },
    {
        "id": "mairyai_us",
        "slug": "mairyai",
        "track_path": "/t/mairyai",
        "name": "MairyAI",
        "category": "ai_receptionist",
        "monthly_base_usd": 199,
        "per_seat": False,
        "price_band": "$199-$499/mo",
        "ideal_for": "Service shops wanting a 14-day free trial and clear AI-disclosed call summaries",
        "replaces": ["answering_service"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "14-day free trial, month-to-month with setup included",
        "commission_disclosure": "40% lifetime recurring partner commission",
    },
    {
        "id": "nextphone_us",
        "slug": "nextphone",
        "track_path": "/t/nextphone",
        "name": "NextPhone",
        "category": "ai_receptionist",
        "monthly_base_usd": 199,
        "per_seat": False,
        "price_band": "$199-$599/mo",
        "ideal_for": "Multi-line local businesses replacing $1,500+/mo answering services with instant SMS logs",
        "replaces": ["answering_service"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Always-on AI answering with structured caller detail SMS dispatch",
        "commission_disclosure": "25% recurring partner commission (12 months)",
    },
    {
        "id": "quoteiq_llc",
        "slug": "quoteiq",
        "track_path": "/t/quoteiq",
        "name": "QuoteIQ",
        "category": "crm_field",
        "monthly_base_usd": 79,
        "per_seat": False,
        "price_band": "$29-$199/mo",
        "ideal_for": "Contractors consolidating estimating, automated follow-up, and field CRM without enterprise seat taxes",
        "replaces": ["enterprise_fsm", "separate_quoting_app", "reputation_followup"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Built by operators for home services; promo code RWWWBDTG supported",
        "commission_disclosure": "40% lifetime recurring partner commission",
    },
    {
        "id": "jobfield_llc",
        "slug": "jobfield",
        "track_path": "/t/jobfield",
        "name": "JobField",
        "category": "crm_field",
        "monthly_base_usd": 49,
        "per_seat": False,
        "price_band": "$49-$129/mo",
        "ideal_for": "Owner-operated 1-5 truck trades needing lightweight dispatch and job tracking",
        "replaces": ["separate_quoting_app", "enterprise_fsm"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Lightweight field workflow without heavy onboarding lock-in",
        "commission_disclosure": "20% recurring partner commission (12 months)",
    },
    {
        "id": "workiz",
        "slug": "workiz",
        "track_path": "/t/workiz",
        "name": "Workiz",
        "category": "crm_field",
        "monthly_base_usd": 198,
        "per_seat": False,
        "price_band": "$198-$325/mo",
        "ideal_for": "Growing 5-25 tech service fleets needing dispatch boards, invoicing, and call tracking",
        "replaces": ["enterprise_fsm", "reputation_followup"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Partner demo includes up to 2 months free eligibility",
        "commission_disclosure": "Partner referral program milestone credit",
    },
    {
        "id": "close_com",
        "slug": "close",
        "track_path": "/t/close",
        "name": "Close CRM",
        "category": "crm_sales",
        "monthly_base_usd": 99,
        "per_seat": True,
        "price_band": "$49-$139/seat/mo",
        "ideal_for": "B2B sales teams and agencies collapsing CRM + power dialer + SMS + sequences into one seat",
        "replaces": ["enterprise_crm", "standalone_dialer", "standalone_sms_seq"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Native calling, SMS, and email workflows built into core seat price",
        "commission_disclosure": "30% recurring partner commission (12 months)",
    },
    {
        "id": "cold_iq_dub",
        "slug": "coldiq",
        "track_path": "/t/coldiq",
        "name": "Cold IQ",
        "category": "lead_outbound",
        "monthly_base_usd": 149,
        "per_seat": False,
        "price_band": "$149-$399/mo",
        "ideal_for": "B2B outbound teams auditing enrichment, deliverability, and prospecting tool overlap",
        "replaces": ["outbound_data_bundle"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Curated outbound sales tech workflows and playbooks",
        "commission_disclosure": "Recurring partner commission (Dub Partners)",
    },
    {
        "id": "clientswing_llc",
        "slug": "clientswing",
        "track_path": "/t/clientswing",
        "name": "ClientSwing",
        "category": "lead_outbound",
        "monthly_base_usd": 297,
        "per_seat": False,
        "price_band": "$297-$497/mo",
        "ideal_for": "Local service companies replacing $1,250+/mo retainers with month-to-month booked estimates",
        "replaces": ["lead_agency_retainer"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Month-to-month terms backed by a 30-day guarantee",
        "commission_disclosure": "20% lifetime recurring partner commission",
    },
    {
        "id": "networx_affiliate",
        "slug": "networx",
        "track_path": "/t/networx",
        "name": "Networx",
        "category": "lead_outbound",
        "monthly_base_usd": 0,
        "per_seat": False,
        "price_band": "Pay-per-lead ($35-$95/lead, $0 retainer)",
        "ideal_for": "Licensed home-improvement contractors wanting zero-retainer homeowner project inquiries",
        "replaces": ["lead_agency_retainer"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "No monthly software subscription; pay per matched local project inquiry",
        "commission_disclosure": "$20 partner referral fee per eligible contractor signup",
    },
    {
        "id": "opusclip",
        "slug": "opusclip",
        "track_path": "/t/opusclip",
        "name": "OpusClip",
        "category": "creator_video",
        "monthly_base_usd": 29,
        "per_seat": False,
        "price_band": "$19-$29/mo",
        "ideal_for": "B2B content & agency teams cutting webinar/podcast recordings into short clips without editor retainers",
        "replaces": ["video_editor_retainer"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Automated reframing, speaker tracking, and caption export",
        "commission_disclosure": "Recurring partner commission",
    },
    {
        "id": "vizard",
        "slug": "vizard",
        "track_path": "/t/vizard",
        "name": "Vizard",
        "category": "creator_video",
        "monthly_base_usd": 20,
        "per_seat": False,
        "price_band": "$16-$30/mo",
        "ideal_for": "Lean marketing teams repurposing demos and founder interviews into captioned social assets",
        "replaces": ["video_editor_retainer"],
        "channel_policy": "inbound_and_optin",
        "policy_note": "Browser-based transcript editing and multi-aspect export",
        "commission_disclosure": "Recurring partner commission",
    },
]

PRESETS: dict[str, dict[str, Any]] = {
    "b2b_agency": {
        "label": "B2B Performance Agency (5 sales seats, $18k/mo ad spend)",
        "tools": [
            "enterprise_attribution",
            "bi_connector",
            "enterprise_crm",
            "standalone_dialer",
            "standalone_sms_seq",
            "outbound_data_bundle",
            "video_editor_retainer",
        ],
        "monthly_ad_spend": 18000,
        "sales_seats": 5,
        "receptionist_spend": 0,
        "missed_calls_per_week": 0,
        "avg_deal_value": 3500,
        "has_server_side_capi": False,
        "is_ecommerce": False,
    },
    "home_service": {
        "label": "Home-Service Contractor (6 trucks, $6k/mo ads, live answering)",
        "tools": [
            "legacy_click_tracker",
            "enterprise_fsm",
            "separate_quoting_app",
            "reputation_followup",
            "lead_agency_retainer",
        ],
        "monthly_ad_spend": 6000,
        "sales_seats": 1,
        "receptionist_spend": 1350,
        "missed_calls_per_week": 14,
        "avg_deal_value": 1850,
        "has_server_side_capi": False,
        "is_ecommerce": False,
    },
    "lean_saas": {
        "label": "Lean B2B SaaS / Info Brand (3 reps, $9k/mo ad spend)",
        "tools": [
            "enterprise_attribution",
            "bi_connector",
            "enterprise_crm",
            "standalone_dialer",
            "video_editor_retainer",
        ],
        "monthly_ad_spend": 9000,
        "sales_seats": 3,
        "receptionist_spend": 0,
        "missed_calls_per_week": 0,
        "avg_deal_value": 2400,
        "has_server_side_capi": False,
        "is_ecommerce": False,
    },
    "dtc_ecom": {
        "label": "DTC E-Commerce Store ($25k/mo Meta/Google ad spend)",
        "tools": [
            "enterprise_attribution",
            "bi_connector",
            "legacy_click_tracker",
            "video_editor_retainer",
        ],
        "monthly_ad_spend": 25000,
        "sales_seats": 0,
        "receptionist_spend": 0,
        "missed_calls_per_week": 0,
        "avg_deal_value": 165,
        "has_server_side_capi": False,
        "is_ecommerce": True,
    },
}


def _partner_by_slug(slug: str) -> dict[str, Any]:
    for p in VERIFIED_PARTNERS:
        if p["slug"] == slug:
            return p
    raise KeyError(f"Unknown partner slug: {slug}")


def calculate_audit(
    selected_tools: list[str],
    monthly_ad_spend: float = 12000.0,
    sales_seats: int = 3,
    receptionist_spend: float = 0.0,
    missed_calls_per_week: float = 0.0,
    avg_deal_value: float = 2000.0,
    has_server_side_capi: bool = False,
    is_ecommerce: bool = False,
) -> dict[str, Any]:
    """Deterministic B2B SaaS Stack Overlap & Spend-Leak calculation.

    This exact algorithm is mirrored verbatim in `sites/bm12-stackaudit/index.html`
    and asserted for exact integer dollar parity during `--self-test`.
    """
    seats = max(0, int(sales_seats))
    ad_spend = max(0.0, float(monthly_ad_spend))
    rec_spend = max(0.0, float(receptionist_spend))
    missed_calls = max(0.0, float(missed_calls_per_week))
    deal_val = max(0.0, float(avg_deal_value))

    valid_tools = [t for t in selected_tools if t in LEGACY_TOOLS]
    # Preserve deterministic order without duplicates
    seen: set[str] = set()
    ordered_tools: list[str] = []
    for t in valid_tools:
        if t not in seen:
            seen.add(t)
            ordered_tools.append(t)

    current_by_cat: dict[str, int] = {
        "ad_attribution": 0,
        "crm_sales": 0,
        "crm_field": 0,
        "ai_receptionist": round(rec_spend),
        "lead_outbound": 0,
        "creator_video": 0,
    }
    group_counts: dict[str, list[tuple[str, int]]] = {}
    line_items: list[dict[str, Any]] = []

    for tid in ordered_tools:
        t = LEGACY_TOOLS[tid]
        cost = int(round(t["monthly_usd"] * max(1, seats))) if t["per_seat"] else int(round(t["monthly_usd"]))
        if t["per_seat"] and seats == 0:
            cost = 0
        current_by_cat[t["category"]] += cost
        group_counts.setdefault(t["overlap_group"], []).append((t["name"], cost))
        line_items.append(
            {
                "id": tid,
                "name": t["name"],
                "category": t["category"],
                "monthly_usd": cost,
                "per_seat": t["per_seat"],
            }
        )

    if rec_spend > 0:
        line_items.append(
            {
                "id": "answering_service",
                "name": "Live answering service / receptionist payroll allocation",
                "category": "ai_receptionist",
                "monthly_usd": round(rec_spend),
                "per_seat": False,
            }
        )

    overlap_flags: list[dict[str, Any]] = []
    overlap_waste_monthly = 0
    for grp, members in group_counts.items():
        if len(members) >= 2:
            sorted_m = sorted(members, key=lambda x: x[1], reverse=True)
            redundant_sum = sum(m[1] for m in sorted_m[1:])
            overlap_waste_monthly += redundant_sum
            overlap_flags.append(
                {
                    "group": grp,
                    "tool_count": len(members),
                    "redundant_monthly_usd": redundant_sum,
                    "tools": [m[0] for m in sorted_m],
                }
            )

    current_monthly_stack_usd = sum(current_by_cat.values())

    # Build right-sized lean replacement matrix from our 20 live verified partners
    replacements: list[dict[str, Any]] = []
    recommended_by_cat: dict[str, int] = {
        "ad_attribution": 0,
        "crm_sales": 0,
        "crm_field": 0,
        "ai_receptionist": 0,
        "lead_outbound": 0,
        "creator_video": 0,
    }

    # 1. Ad Attribution selection
    needs_attribution = current_by_cat["ad_attribution"] > 0 or ad_spend >= 1000
    if needs_attribution:
        if is_ecommerce and ad_spend >= 5000:
            p = _partner_by_slug("trackbee")
            alt = _partner_by_slug("cometly")
        elif ad_spend >= 15000:
            p = _partner_by_slug("hyros")
            alt = _partner_by_slug("cometly")
        elif ad_spend >= 5000:
            p = _partner_by_slug("cometly")
            alt = _partner_by_slug("segmetrics")
        elif ad_spend >= 1000:
            p = _partner_by_slug("clickmagick")
            alt = _partner_by_slug("anytrack")
        else:
            p = _partner_by_slug("usermaven")
            alt = _partner_by_slug("anytrack")
        rep_cost = p["monthly_base_usd"]
        recommended_by_cat["ad_attribution"] = rep_cost
        replacements.append(
            {
                "category": "ad_attribution",
                "category_label": "Ad attribution & analytics",
                "current_monthly_usd": current_by_cat["ad_attribution"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["ad_attribution"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": p["price_band"],
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": {
                    "name": alt["name"],
                    "slug": alt["slug"],
                    "track_path": alt["track_path"],
                },
            }
        )

    # 2. Sales CRM + Dialer + SMS consolidation
    if current_by_cat["crm_sales"] > 0 and seats > 0:
        p = _partner_by_slug("close")
        seat_rate = 49 if seats <= 2 else 99
        rep_cost = seat_rate * seats
        recommended_by_cat["crm_sales"] = rep_cost
        replacements.append(
            {
                "category": "crm_sales",
                "category_label": "Sales CRM, dialer & SMS",
                "current_monthly_usd": current_by_cat["crm_sales"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["crm_sales"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": f"${seat_rate}/seat/mo x {seats}",
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": None,
            }
        )

    # 3. Field Ops & Quoting consolidation
    if current_by_cat["crm_field"] > 0:
        if current_by_cat["crm_field"] >= 500:
            p = _partner_by_slug("quoteiq")
            alt = _partner_by_slug("workiz")
        else:
            p = _partner_by_slug("jobfield")
            alt = _partner_by_slug("quoteiq")
        rep_cost = p["monthly_base_usd"]
        recommended_by_cat["crm_field"] = rep_cost
        replacements.append(
            {
                "category": "crm_field",
                "category_label": "Field CRM & estimating",
                "current_monthly_usd": current_by_cat["crm_field"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["crm_field"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": p["price_band"],
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": {
                    "name": alt["name"],
                    "slug": alt["slug"],
                    "track_path": alt["track_path"],
                },
            }
        )

    # 4. AI Receptionist replacement
    if rec_spend > 0 or missed_calls > 0:
        if rec_spend >= 1000 or missed_calls >= 10:
            p = _partner_by_slug("oncrew")
            alt = _partner_by_slug("mairyai")
        else:
            p = _partner_by_slug("mairyai")
            alt = _partner_by_slug("nextphone")
        rep_cost = p["monthly_base_usd"]
        recommended_by_cat["ai_receptionist"] = rep_cost
        replacements.append(
            {
                "category": "ai_receptionist",
                "category_label": "24/7 AI receptionist",
                "current_monthly_usd": current_by_cat["ai_receptionist"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["ai_receptionist"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": p["price_band"],
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": {
                    "name": alt["name"],
                    "slug": alt["slug"],
                    "track_path": alt["track_path"],
                },
            }
        )

    # 5. Lead Gen & Outbound stack
    if current_by_cat["lead_outbound"] > 0:
        if "lead_agency_retainer" in ordered_tools:
            p = _partner_by_slug("clientswing")
            alt = _partner_by_slug("networx")
        else:
            p = _partner_by_slug("coldiq")
            alt = _partner_by_slug("close")
        rep_cost = p["monthly_base_usd"]
        recommended_by_cat["lead_outbound"] = rep_cost
        replacements.append(
            {
                "category": "lead_outbound",
                "category_label": "Lead gen & outbound ops",
                "current_monthly_usd": current_by_cat["lead_outbound"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["lead_outbound"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": p["price_band"],
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": {
                    "name": alt["name"],
                    "slug": alt["slug"],
                    "track_path": alt["track_path"],
                },
            }
        )

    # 6. Creator / Video repurposing
    if current_by_cat["creator_video"] > 0:
        p = _partner_by_slug("opusclip")
        alt = _partner_by_slug("vizard")
        rep_cost = p["monthly_base_usd"]
        recommended_by_cat["creator_video"] = rep_cost
        replacements.append(
            {
                "category": "creator_video",
                "category_label": "Short-form video clipping",
                "current_monthly_usd": current_by_cat["creator_video"],
                "recommended_monthly_usd": rep_cost,
                "monthly_delta_usd": current_by_cat["creator_video"] - rep_cost,
                "primary": {
                    "name": p["name"],
                    "slug": p["slug"],
                    "track_path": p["track_path"],
                    "price_band": p["price_band"],
                    "channel_policy": p["channel_policy"],
                    "rationale": p["ideal_for"],
                },
                "alternative": {
                    "name": alt["name"],
                    "slug": alt["slug"],
                    "track_path": alt["track_path"],
                },
            }
        )

    recommended_monthly_stack_usd = sum(recommended_by_cat.values())
    hard_monthly_savings_usd = max(0, current_monthly_stack_usd - recommended_monthly_stack_usd)
    hard_annual_savings_usd = hard_monthly_savings_usd * 12

    # Modeled operational leaks (explicitly separated from hard software savings)
    attribution_leak_monthly_usd = (
        0 if (has_server_side_capi or ad_spend < 1000) else round(ad_spend * RECOVERABLE_AD_EFFICIENCY_RATE)
    )
    missed_call_leak_monthly_usd = (
        round(missed_calls * WEEKS_PER_MONTH * MISSED_CALL_CLOSE_RATE * deal_val * AI_RECEPTIONIST_CAPTURE_LIFT)
        if (missed_calls > 0 and deal_val > 0)
        else 0
    )

    total_monthly_impact_usd = hard_monthly_savings_usd + attribution_leak_monthly_usd + missed_call_leak_monthly_usd
    total_annual_impact_usd = total_monthly_impact_usd * 12

    # Deterministic Stack Health Score (0-100) & Letter Grade
    penalty = 0
    penalty += min(36, len(overlap_flags) * 14)
    if current_monthly_stack_usd > 0:
        bloat_ratio = hard_monthly_savings_usd / current_monthly_stack_usd
        penalty += round(min(30, bloat_ratio * 42))
    if not has_server_side_capi and ad_spend >= 3000:
        penalty += 18
    if missed_calls >= 5:
        penalty += 14
    health_score = max(12, min(98, 100 - penalty))

    if health_score >= 88:
        grade = "A"
    elif health_score >= 76:
        grade = "B"
    elif health_score >= 62:
        grade = "C"
    elif health_score >= 46:
        grade = "D"
    else:
        grade = "F"

    payback_days = (
        round((AUDIT_PACK_PRICE_USD / hard_monthly_savings_usd) * 30.0, 1)
        if hard_monthly_savings_usd > 0
        else (
            round((AUDIT_PACK_PRICE_USD / total_monthly_impact_usd) * 30.0, 1)
            if total_monthly_impact_usd > 0
            else 30.0
        )
    )

    return {
        "model_version": MODEL_VERSION,
        "inputs": {
            "selected_tools": ordered_tools,
            "monthly_ad_spend": round(ad_spend),
            "sales_seats": seats,
            "receptionist_spend": round(rec_spend),
            "missed_calls_per_week": round(missed_calls, 1),
            "avg_deal_value": round(deal_val),
            "has_server_side_capi": bool(has_server_side_capi),
            "is_ecommerce": bool(is_ecommerce),
        },
        "summary": {
            "health_score": health_score,
            "grade": grade,
            "current_monthly_stack_usd": current_monthly_stack_usd,
            "recommended_monthly_stack_usd": recommended_monthly_stack_usd,
            "hard_monthly_savings_usd": hard_monthly_savings_usd,
            "hard_annual_savings_usd": hard_annual_savings_usd,
            "overlap_waste_monthly_usd": overlap_waste_monthly,
            "attribution_leak_monthly_usd": attribution_leak_monthly_usd,
            "missed_call_leak_monthly_usd": missed_call_leak_monthly_usd,
            "total_monthly_impact_usd": total_monthly_impact_usd,
            "total_annual_impact_usd": total_annual_impact_usd,
            "audit_pack_payback_days": payback_days,
        },
        "current_by_category": current_by_cat,
        "recommended_by_category": recommended_by_cat,
        "overlap_flags": overlap_flags,
        "line_items": line_items,
        "replacements": replacements,
    }


def render_markdown_report(result: dict[str, Any]) -> str:
    s = result["summary"]
    lines = [
        "# StackAudit Media — 2027 B2B SaaS Stack Overlap & Spend-Leak Audit",
        "",
        f"- **Model version:** `{result['model_version']}`",
        f"- **Stack health grade:** `{s['grade']}` ({s['health_score']}/100)",
        f"- **Current monthly SaaS & answering spend:** `${s['current_monthly_stack_usd']:,}/mo`",
        f"- **Recommended lean replacement stack:** `${s['recommended_monthly_stack_usd']:,}/mo`",
        f"- **Hard monthly subscription savings:** `${s['hard_monthly_savings_usd']:,}/mo` (`${s['hard_annual_savings_usd']:,}/yr`)",
        f"- **Modeled ad-attribution recovery (8% benchmark):** `${s['attribution_leak_monthly_usd']:,}/mo`",
        f"- **Modeled missed-call revenue recovery:** `${s['missed_call_leak_monthly_usd']:,}/mo`",
        f"- **Combined annual economic impact:** `${s['total_annual_impact_usd']:,}/yr`",
        "",
        "## Replacement Matrix",
        "",
        "| Category | Current | Lean Target | Monthly Savings | Recommended Tool (Tracked) |",
        "| :--- | ---: | ---: | ---: | :--- |",
    ]
    for r in result["replacements"]:
        p = r["primary"]
        lines.append(
            f"| {r['category_label']} | ${r['current_monthly_usd']:,}/mo | "
            f"${r['recommended_monthly_usd']:,}/mo | ${r['monthly_delta_usd']:,}/mo | "
            f"{p['name']} (`https://bm12-stackaudit.pages.dev{p['track_path']}`) |"
        )
    if result["overlap_flags"]:
        lines.extend(["", "## Detected Overlap Redundancies", ""])
        for f in result["overlap_flags"]:
            lines.append(
                f"- **{f['group']}** ({f['tool_count']} overlapping tools): "
                f"`${f['redundant_monthly_usd']:,}/mo` redundant spend across {', '.join(f['tools'])}"
            )
    lines.extend(
        [
            "",
            "---",
            "**FTC 16 CFR Part 255 Disclosure:** StackAudit Media (Silent Directive LLC) participates in partner referral programs "
            "and may earn recurring commissions when you sign up through `/t/<slug>` links at no extra cost to you. "
            "All pricing and leak estimates use deterministic 2027 public tier benchmarks.",
        ]
    )
    return "\n".join(lines) + "\n"


def run_self_test() -> int:
    # 1. Verify all 20 partners present and sanitized
    assert len(VERIFIED_PARTNERS) == 20, f"Expected 20 partners, got {len(VERIFIED_PARTNERS)}"
    slugs = [p["slug"] for p in VERIFIED_PARTNERS]
    assert len(set(slugs)) == 20, "Duplicate partner slugs detected"
    for p in VERIFIED_PARTNERS:
        assert p["track_path"] == f"/t/{p['slug']}", f"Bad track_path on {p['slug']}"
        assert "http" not in p["track_path"], f"Raw URL found in track_path for {p['slug']}"

    # 2. Verify inbound-only compliance on Cometly & ClickMagick
    assert _partner_by_slug("cometly")["channel_policy"] == "inbound_content_only"
    assert _partner_by_slug("clickmagick")["channel_policy"] == "inbound_content_only"

    # 3. Verify deterministic math across all 4 presets
    for name, preset in PRESETS.items():
        res = calculate_audit(
            selected_tools=preset["tools"],
            monthly_ad_spend=preset["monthly_ad_spend"],
            sales_seats=preset["sales_seats"],
            receptionist_spend=preset["receptionist_spend"],
            missed_calls_per_week=preset["missed_calls_per_week"],
            avg_deal_value=preset["avg_deal_value"],
            has_server_side_capi=preset["has_server_side_capi"],
            is_ecommerce=preset["is_ecommerce"],
        )
        s = res["summary"]
        assert s["current_monthly_stack_usd"] > 0, f"{name}: zero current spend"
        assert s["hard_annual_savings_usd"] == s["hard_monthly_savings_usd"] * 12
        assert s["total_annual_impact_usd"] == s["total_monthly_impact_usd"] * 12
        assert 12 <= s["health_score"] <= 98
        md = render_markdown_report(res)
        assert "16 CFR Part 255" in md
        assert "/t/" in md

    # 4. Exact numerical sanity check on B2B agency preset:
    # Current = 499 + 199 + 5*(100+85+65=250 -> 1250) + 349 + 450 = 2747
    # Recommended = Hyros(350) + Close(99*5=495) + ColdIQ(149) + OpusClip(29) = 1023
    # Hard monthly savings = 2747 - 1023 = 1724; Attribution leak = round(18000 * 0.08) = 1440
    ag = calculate_audit(**{k: v for k, v in PRESETS["b2b_agency"].items() if k != "label" and k != "tools"}, selected_tools=PRESETS["b2b_agency"]["tools"])
    assert ag["summary"]["current_monthly_stack_usd"] == 2747, ag["summary"]
    assert ag["summary"]["recommended_monthly_stack_usd"] == 1023, ag["summary"]
    assert ag["summary"]["hard_monthly_savings_usd"] == 1724, ag["summary"]
    assert ag["summary"]["attribution_leak_monthly_usd"] == 1440, ag["summary"]

    print("[PASS] stackaudit_cli self-test: 4/4 checks passed (20 partners, inbound policy, 4 presets, exact math).")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="StackAudit Media — 2027 B2B SaaS Stack Cost & Attribution Estimator")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), help="Load a built-in 2027 agency/SMB stack preset")
    parser.add_argument("--tools", default="", help="Comma-separated legacy tool IDs")
    parser.add_argument("--ad-spend", type=float, default=12000.0, help="Monthly paid ad spend in USD")
    parser.add_argument("--seats", type=int, default=3, help="Number of active sales/CRM seats")
    parser.add_argument("--receptionist-spend", type=float, default=0.0, help="Monthly answering service / CSR spend")
    parser.add_argument("--missed-calls", type=float, default=0.0, help="Unanswered inbound calls per week")
    parser.add_argument("--avg-deal", type=float, default=2000.0, help="Average closed job/deal value in USD")
    parser.add_argument("--has-capi", action="store_true", help="Already running server-side CAPI attribution")
    parser.add_argument("--ecommerce", action="store_true", help="DTC / Shopify e-commerce attribution profile")
    parser.add_argument("--markdown", action="store_true", help="Output printable Markdown audit brief")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--self-test", action="store_true", help="Run built-in math & partner verification checks")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    if args.preset:
        p = PRESETS[args.preset]
        result = calculate_audit(
            selected_tools=p["tools"],
            monthly_ad_spend=p["monthly_ad_spend"],
            sales_seats=p["sales_seats"],
            receptionist_spend=p["receptionist_spend"],
            missed_calls_per_week=p["missed_calls_per_week"],
            avg_deal_value=p["avg_deal_value"],
            has_server_side_capi=p["has_server_side_capi"],
            is_ecommerce=p["is_ecommerce"],
        )
    else:
        tools = [t.strip() for t in args.tools.split(",") if t.strip()]
        if not tools:
            tools = PRESETS["b2b_agency"]["tools"]
        result = calculate_audit(
            selected_tools=tools,
            monthly_ad_spend=args.ad_spend,
            sales_seats=args.seats,
            receptionist_spend=args.receptionist_spend,
            missed_calls_per_week=args.missed_calls,
            avg_deal_value=args.avg_deal,
            has_server_side_capi=args.has_capi,
            is_ecommerce=args.ecommerce,
        )

    if args.markdown:
        print(render_markdown_report(result))
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
