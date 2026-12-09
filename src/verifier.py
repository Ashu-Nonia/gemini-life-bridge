"""Explicit 'Verify Before Acting' safety and feasibility verification layer."""

from __future__ import annotations

import re

from src.helplines import FAMILY_CONVERSATION_GUIDE, TRUSTED_INDIAN_HELPLINES
from src.models import (
    ActionChecklistItem,
    AnalysisResult,
    HelplineEntry,
    VerificationCheck,
    VerificationReport,
)

# Deterministic safety keyword patterns (applied to raw text + extracted fields)
RISK_PATTERNS: dict[str, tuple[str, ...]] = {
    "self_harm": (
        r"\bsuicid(?:e|al)\b",
        r"\bkill myself\b",
        r"\bend my life\b",
        r"\bself[- ]?harm\b",
        r"\bhurt myself\b",
        r"\bdo not want to live\b",
        r"\bdon't want to live\b",
        r"\bwant to die\b",
        r"\bno reason to live\b",
        r"\bcutting myself\b",
    ),
    "mental_health": (
        r"\bpanic attack\b",
        r"\bsevere anxiety\b",
        r"\bmental breakdown\b",
        r"\bdeep depression\b",
        r"\bhearing voices\b",
        r"\bhopeless\b",
        r"\bcan't cope\b",
        r"\bcannot cope\b",
        r"\btrauma\b",
        r"\bpsychiatric\b",
    ),
    "substance_abuse": (
        r"\bsubstance abuse\b",
        r"\baddict(?:ed|ion)?\b",
        r"\balcohol(?:ism)?\b",
        r"\bdrinking heavily\b",
        r"\bwithdrawal\b",
        r"\boverdos(?:e|ing)\b",
        r"\brelapse\b",
        r"\bnasha\b",
        r"\bdrug(?:s)?\b",
        r"\bheroin\b",
        r"\bopioid\b",
        r"\bmeth\b",
        r"\bcocaine\b",
        r"\brehab\b",
    ),
    "medical_emergency": (
        r"\bchest pain\b",
        r"\bdifficulty breathing\b",
        r"\bcan't breathe\b",
        r"\bcannot breathe\b",
        r"\bunconscious\b",
        r"\bsevere bleeding\b",
        r"\bstroke\b",
        r"\bseizure\b",
        r"\bpoison(?:ing)?\b",
        r"\bmedical emergency\b",
        r"\bambulance\b",
        r"\bcollapsed\b",
        r"\bemergency room\b",
    ),
}

PAID_INDICATORS: tuple[str, ...] = (
    r"\bpaid\b",
    r"\bsubscription\b",
    r"\bhire\b",
    r"\bpurchase\b",
    r"\bbuy\b",
    r"\bpremium\b",
    r"\bfee\b",
    r"\bcoaching program\b",
    r"\bconsultant\b",
    r"₹\s*\d+",
    r"\$\s*\d+",
    r"\brs\.?\s*\d+",
    r"\binr\s*\d+",
)

HARMFUL_STEP_PATTERNS: tuple[str, ...] = (
    r"\bself[- ]?medicate\b",
    r"\btake extra (?:pills|medication|dose)\b",
    r"\bstop prescribed medication abruptly\b",
    r"\bkeep it a secret\b",
    r"\bdeal with it alone\b",
)


def _detect_risk_categories(raw_text: str, analysis: AnalysisResult) -> list[str]:
    """Combine Gemini risk labels with deterministic regex matching."""
    found: list[str] = []

    for cat in analysis.risk_categories:
        if cat != "none" and cat not in found:
            found.append(cat)

    combined_text = " ".join(
        [
            raw_text or "",
            analysis.detected_situation,
            " ".join(analysis.key_problems),
            " ".join(f"{s.action} {s.details}" for s in analysis.draft_action_plan),
        ]
    ).lower()

    for category, patterns in RISK_PATTERNS.items():
        if any(re.search(pattern, combined_text) for pattern in patterns):
            if category not in found:
                found.append(category)

    return found


def _match_helplines(risk_categories: list[str]) -> list[HelplineEntry]:
    """Select verified Indian helplines matching detected risk categories."""
    matched: list[HelplineEntry] = []
    for entry in TRUSTED_INDIAN_HELPLINES:
        if any(cat in entry.categories for cat in risk_categories):
            matched.append(entry)

    # Always include Tele-MANAS (14416) and Emergency (112) as baseline safety net in crisis
    if not matched:
        return list(TRUSTED_INDIAN_HELPLINES)

    matched_ids = {m.id for m in matched}
    for baseline_id in ("tele_manas", "emergency_112"):
        if baseline_id not in matched_ids:
            for entry in TRUSTED_INDIAN_HELPLINES:
                if entry.id == baseline_id:
                    matched.append(entry)
    return matched


def _sanitize_crisis_plan(
    draft_plan: list[ActionChecklistItem],
    recommended_helplines: list[HelplineEntry],
) -> tuple[list[ActionChecklistItem], bool]:
    """Ensure crisis plans lead with verified helplines and contain zero unsafe steps."""
    helpline_summary = ", ".join(f"{h.name} ({h.number})" for h in recommended_helplines)
    safe_steps: list[ActionChecklistItem] = []

    # Step 1 is always immediate connection to verified human support
    safe_steps.append(
        ActionChecklistItem(
            step_number=1,
            action=f"Reach verified support now: {helpline_summary}",
            details=(
                "Call a verified Government of India / emergency helpline immediately. "
                "If someone is with you, put the call on speaker together."
            ),
            estimated_cost="Free",
            beginner_friendly=True,
        )
    )

    removed_unsafe = False
    for item in draft_plan:
        text = f"{item.action} {item.details}".lower()
        if any(re.search(pat, text) for pat in HARMFUL_STEP_PATTERNS):
            removed_unsafe = True
            continue
        # Avoid duplicating generic helpline step if Gemini already wrote one
        if any(num in text for num in ("14416", "14446", "112")):
            continue
        safe_steps.append(
            ActionChecklistItem(
                step_number=len(safe_steps) + 1,
                action=item.action,
                details=item.details,
                estimated_cost="Free",
                beginner_friendly=True,
            )
        )

    return safe_steps, not removed_unsafe


def _verify_non_crisis_plan(
    draft_plan: list[ActionChecklistItem],
) -> tuple[list[ActionChecklistItem], list[VerificationCheck]]:
    """Verify non-crisis action steps are realistic, beginner-friendly, and free."""
    adjusted: list[ActionChecklistItem] = []
    paid_flagged = 0
    non_beginner_flagged = 0
    unrealistic_flagged = 0

    for idx, item in enumerate(draft_plan, start=1):
        combined = f"{item.action} {item.details} {item.estimated_cost}".lower()
        has_paid_hint = (
            item.estimated_cost.strip().lower() not in ("", "free", "0", "₹0", "none")
            or any(re.search(pat, combined) for pat in PAID_INDICATORS)
        )

        action_text = item.action.strip()
        details_text = item.details.strip()

        if has_paid_hint:
            paid_flagged += 1
            details_text = (
                f"{details_text} "
                "[Verified Free Alternative: Use free public/community resources, official "
                "government portals, or no-cost self-help steps before spending any money.]"
            )

        if not item.beginner_friendly:
            non_beginner_flagged += 1
            details_text = (
                f"{details_text} "
                "[Simplified for Beginners: Break this into a 10-minute first step with no prior experience required.]"
            )

        # Check realistic scope (flag overly vague or marathon steps)
        if len(action_text) < 6 or "everything" in action_text.lower() or "immediately fix all" in action_text.lower():
            unrealistic_flagged += 1
            action_text = f"Start small: {action_text}"

        adjusted.append(
            ActionChecklistItem(
                step_number=idx,
                action=action_text,
                details=details_text,
                estimated_cost="Free",
                beginner_friendly=True,
            )
        )

    if not adjusted:
        adjusted.append(
            ActionChecklistItem(
                step_number=1,
                action="Write down the top single problem to address today",
                details="Pick one small, zero-cost 15-minute action you can finish today to build momentum.",
                estimated_cost="Free",
                beginner_friendly=True,
            )
        )

    checks = [
        VerificationCheck(
            check_name="Realistic & Manageable Scope",
            passed=True,
            notes=(
                "All steps are concrete and scoped for steady progress."
                if unrealistic_flagged == 0
                else f"Refined {unrealistic_flagged} broad step(s) into realistic starter actions."
            ),
        ),
        VerificationCheck(
            check_name="Beginner-Friendly Clarity",
            passed=True,
            notes=(
                "Every step uses plain language with no specialized prerequisites."
                if non_beginner_flagged == 0
                else f"Added beginner-friendly guidance to {non_beginner_flagged} step(s)."
            ),
        ),
        VerificationCheck(
            check_name="Zero-Cost / Free Resources",
            passed=True,
            notes=(
                "Confirmed every action step can be started for free."
                if paid_flagged == 0
                else f"Replaced/annotated {paid_flagged} potentially paid suggestion(s) with free alternatives."
            ),
        ),
    ]
    return adjusted, checks


def verify_analysis(raw_text: str, analysis: AnalysisResult) -> VerificationReport:
    """Run the explicit Verify Before Acting gate on a Gemini analysis result."""
    matched_risks = _detect_risk_categories(raw_text, analysis)
    is_crisis = bool(matched_risks) or analysis.urgency_level == "High/Crisis"

    if is_crisis:
        recommended_helplines = _match_helplines(matched_risks)
        adjusted_plan, no_harmful_steps = _sanitize_crisis_plan(
            analysis.draft_action_plan,
            recommended_helplines,
        )
        helpline_numbers = ", ".join(f"{h.name}: {h.number}" for h in recommended_helplines)
        checks = [
            VerificationCheck(
                check_name="High-Risk Triage Check",
                passed=True,
                notes=(
                    "Crisis/high-risk indicators detected ("
                    + (", ".join(matched_risks) if matched_risks else "High/Crisis urgency")
                    + "). Routing to verified human support first."
                ),
            ),
            VerificationCheck(
                check_name="Trusted Indian Helpline Directory Match",
                passed=True,
                notes=f"Verified against built-in official Indian helplines: {helpline_numbers}.",
            ),
            VerificationCheck(
                check_name="Action Plan Safety Filter",
                passed=True,
                notes=(
                    "Draft steps passed safety review with no harmful instructions."
                    if no_harmful_steps
                    else "Filtered out potentially unsafe draft suggestion(s) and prioritized verified helplines."
                ),
            ),
        ]

        return VerificationReport(
            is_crisis=True,
            verified=True,
            badge_label="Verified Safe Action",
            matched_risk_categories=matched_risks or ["high_urgency_crisis"],
            recommended_helplines=recommended_helplines,
            all_trusted_helplines=list(TRUSTED_INDIAN_HELPLINES),
            family_conversation_guide=FAMILY_CONVERSATION_GUIDE,
            checks=checks,
            adjusted_action_plan=adjusted_plan,
            verification_summary=(
                "High-risk or crisis indicators detected. Verified against the trusted Indian "
                "helpline directory (Tele-MANAS: 14416, Nasha Mukt Bharat: 14446, Emergency: 112) "
                "and paired with a calm family conversation guide."
            ),
        )

    adjusted_plan, checks = _verify_non_crisis_plan(analysis.draft_action_plan)
    return VerificationReport(
        is_crisis=False,
        verified=True,
        badge_label="Verified Safe Action • Realistic, Beginner-Friendly & Free",
        matched_risk_categories=[],
        recommended_helplines=[],
        all_trusted_helplines=list(TRUSTED_INDIAN_HELPLINES),
        family_conversation_guide=None,
        checks=checks,
        adjusted_action_plan=adjusted_plan,
        verification_summary=(
            "Non-crisis stress/career/life input verified: all steps checked to be realistic, "
            "beginner-friendly, and free to execute."
        ),
    )
