"""Built-in trusted Indian helpline directory and calm family conversation guide."""

from src.models import HelplineEntry

TRUSTED_INDIAN_HELPLINES: list[HelplineEntry] = [
    HelplineEntry(
        id="tele_manas",
        name="Tele-MANAS",
        number="14416",
        alt_number="1-800-891-4416",
        coverage="All India (20+ languages)",
        availability="24/7",
        cost="Free & Confidential",
        description=(
            "National Tele Mental Health Programme by the Ministry of Health & Family Welfare "
            "(Government of India). Connects callers directly with trained mental health counsellors."
        ),
        categories=["mental_health", "self_harm"],
    ),
    HelplineEntry(
        id="nasha_mukt_bharat",
        name="Nasha Mukt Bharat Helpline",
        number="14446",
        alt_number=None,
        coverage="All India",
        availability="Toll-Free National Support",
        cost="Free & Confidential",
        description=(
            "National Drug De-addiction Helpline by the Ministry of Social Justice & Empowerment "
            "(Government of India) for substance use, withdrawal, and recovery guidance."
        ),
        categories=["substance_abuse"],
    ),
    HelplineEntry(
        id="emergency_112",
        name="Emergency (ERSS)",
        number="112",
        alt_number="108 (Ambulance)",
        coverage="All India",
        availability="24/7",
        cost="Free",
        description=(
            "India's single Emergency Response Support System for immediate medical emergencies, "
            "ambulance dispatch, police assistance, and life-threatening situations."
        ),
        categories=["medical_emergency", "self_harm", "substance_abuse"],
    ),
]

FAMILY_CONVERSATION_GUIDE: dict[str, object] = {
    "title": "Calm Family Conversation Guide",
    "subtitle": "How a family member or trusted friend can respond calmly and safely right now.",
    "opening_lines": [
        "\"I can see you are carrying a lot right now. You do not have to handle this alone — I am right here with you.\"",
        "\"Thank you for telling me. Let's take one slow breath together and figure out the very next safe step.\"",
        "\"Would it be okay if we call 14416 (Tele-MANAS) together on speaker so a trained person can guide us?\"",
    ],
    "do_steps": [
        "Stay physically present (or stay on the phone) and keep your voice calm, slow, and steady.",
        "Listen without interrupting, lecturing, or trying to solve everything in five minutes.",
        "If there is immediate physical danger, overdose, or severe medical symptoms, call 112 right away.",
        "Gently reduce immediate access to unsafe items, medications, or alcohol/substances if safe to do so.",
        "Offer practical comfort first: a glass of water, a quiet seat, and help dialing a verified helpline.",
    ],
    "avoid_steps": [
        "Do not shame, scold, or say things like \"just snap out of it\" or \"others have it worse.\"",
        "Do not argue or confront someone while they are in acute panic, severe distress, or intoxication.",
        "Do not promise to keep life-threatening plans a secret — safety comes before secrecy.",
    ],
}
