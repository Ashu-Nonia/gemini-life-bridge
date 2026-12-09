"""Built-in trusted Indian helpline directory and personal calming guide."""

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
    "title": "Your Personal Calming & Safety Guide",
    "subtitle": "Take one slow breath—here is how to ground yourself and stay safe right now.",
    "opening_lines": [
        "Pause and breathe slowly: inhale for 4 seconds, hold for 2, exhale for 6. You do not have to solve everything tonight.",
        "What you are feeling right now is heavy, and pausing to ask for help is already a strong first step.",
        "If you want to text or call someone you trust, you can say: \"I'm feeling really overwhelmed right now and need someone safe to talk to.\"",
    ],
    "do_steps": [
        "Step away from the stressful space or argument and move to a quiet, well-lit, safe room.",
        "Drink a glass of water and sit down somewhere comfortable while your body slows down.",
        "Call 14416 (Tele-MANAS) or 112 right now—a trained, non-judgmental person will listen and guide you step by step.",
        "Reach out to one trusted friend, relative, or mentor so you do not have to carry this alone tonight.",
        "Focus only on getting through the next 10 minutes safely—one small step at a time.",
    ],
    "avoid_steps": [
        "Do not make sudden, permanent decisions while you are in acute emotional pain or panic.",
        "Do not stay isolated in an unsafe spot or keep sharp/harmful items near you.",
        "Do not turn to alcohol, substances, or self-harm to numb what you are feeling.",
        "Do not blame yourself or replay painful arguments—focus only on your immediate safety right now.",
    ],
}
