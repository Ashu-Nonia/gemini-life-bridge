"""Gemini Life Bridge: From Chaos to Action — Streamlit Application."""

from __future__ import annotations

import html
import json
import mimetypes
from pathlib import Path

import streamlit as st

from src.gemini_analyzer import MediaInput, analyze_messy_input, get_gemini_api_key
from src.models import ActionChecklistItem, AnalysisResult, VerificationReport
from src.verifier import verify_analysis

st.set_page_config(
    page_title="Gemini Life Bridge: From Chaos to Action",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

FLORAL_SVG_DATA_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220' "
    "viewBox='0 0 220 220'%3E"
    "%3Cg fill='none' stroke-linecap='round' stroke-linejoin='round'%3E"
    "%3C!-- Soft sage botanical stems and leaves --%3E"
    "%3Cpath d='M28 74 Q48 48 76 36' stroke='%235B856E' stroke-width='1.5' stroke-opacity='0.28'/%3E"
    "%3Cpath d='M42 58 C34 40 46 28 58 34 C56 48 48 56 42 58 Z' fill='%2388AF98' fill-opacity='0.22' stroke='%235B856E' stroke-width='1.1' stroke-opacity='0.26'/%3E"
    "%3Cpath d='M58 46 C68 30 82 32 82 44 C74 52 64 52 58 46 Z' fill='%239BC0AA' fill-opacity='0.22' stroke='%235B856E' stroke-width='1.1' stroke-opacity='0.26'/%3E"
    "%3Cpath d='M144 176 Q168 152 192 142' stroke='%235B856E' stroke-width='1.5' stroke-opacity='0.28'/%3E"
    "%3Cpath d='M160 160 C152 142 164 132 174 138 C172 150 166 158 160 160 Z' fill='%2388AF98' fill-opacity='0.22' stroke='%235B856E' stroke-width='1.1' stroke-opacity='0.26'/%3E"
    "%3C!-- Warm dusty rose blossom (top-right quadrant) --%3E"
    "%3Cg transform='translate(168 54)'%3E"
    "%3Cellipse cx='0' cy='-13' rx='7' ry='11' fill='%23D89AA0' fill-opacity='0.28' stroke='%23B86F77' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='12' cy='-4' rx='7' ry='11' transform='rotate(72 12 -4)' fill='%23DDA5AA' fill-opacity='0.28' stroke='%23B86F77' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='8' cy='11' rx='7' ry='11' transform='rotate(144 8 11)' fill='%23D89AA0' fill-opacity='0.28' stroke='%23B86F77' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='-8' cy='11' rx='7' ry='11' transform='rotate(216 -8 11)' fill='%23DDA5AA' fill-opacity='0.28' stroke='%23B86F77' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='-12' cy='-4' rx='7' ry='11' transform='rotate(288 -12 -4)' fill='%23D89AA0' fill-opacity='0.28' stroke='%23B86F77' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Ccircle cx='0' cy='0' r='5' fill='%23E3BF73' fill-opacity='0.42'/%3E"
    "%3C/g%3E"
    "%3C!-- Muted lavender blossom (bottom-left quadrant) --%3E"
    "%3Cg transform='translate(58 164)'%3E"
    "%3Cellipse cx='0' cy='-12' rx='6.5' ry='10' fill='%23B4A7D6' fill-opacity='0.30' stroke='%238574B3' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='11' cy='-3' rx='6.5' ry='10' transform='rotate(72 11 -3)' fill='%23C2B7DF' fill-opacity='0.30' stroke='%238574B3' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='7' cy='10' rx='6.5' ry='10' transform='rotate(144 7 10)' fill='%23B4A7D6' fill-opacity='0.30' stroke='%238574B3' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='-7' cy='10' rx='6.5' ry='10' transform='rotate(216 -7 10)' fill='%23C2B7DF' fill-opacity='0.30' stroke='%238574B3' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Cellipse cx='-11' cy='-3' rx='6.5' ry='10' transform='rotate(288 -11 -3)' fill='%23B4A7D6' fill-opacity='0.30' stroke='%238574B3' stroke-width='1' stroke-opacity='0.28'/%3E"
    "%3Ccircle cx='0' cy='0' r='4.5' fill='%23E3BF73' fill-opacity='0.38'/%3E"
    "%3C/g%3E"
    "%3Ccircle cx='115' cy='105' r='3' fill='%23B4A7D6' fill-opacity='0.24'/%3E"
    "%3Ccircle cx='24' cy='112' r='2.5' fill='%23D89AA0' fill-opacity='0.26'/%3E"
    "%3C/g%3E%3C/svg%3E"
)

CORNER_FLORAL_SVG_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220' "
    "viewBox='0 0 220 220'%3E%3Cg fill='none' stroke-linecap='round'%3E"
    "%3Cpath d='M12 190 Q58 138 118 110 Q152 94 188 54' stroke='%23558068' stroke-width='2' stroke-opacity='0.34'/%3E"
    "%3Cpath d='M62 142 C46 116 64 94 84 106 C84 126 74 138 62 142 Z' fill='%2382AB93' fill-opacity='0.30' stroke='%23558068' stroke-width='1.2' stroke-opacity='0.32'/%3E"
    "%3Cpath d='M120 112 C136 88 158 92 156 112 C142 122 128 120 120 112 Z' fill='%2399BEA8' fill-opacity='0.30' stroke='%23558068' stroke-width='1.2' stroke-opacity='0.32'/%3E"
    "%3Cg transform='translate(148 58)'%3E"
    "%3Cellipse cx='0' cy='-18' rx='9' ry='15' fill='%23D58E96' fill-opacity='0.36' stroke='%23B2666F' stroke-width='1.1' stroke-opacity='0.35'/%3E"
    "%3Cellipse cx='17' cy='-5' rx='9' ry='15' transform='rotate(72 17 -5)' fill='%23DFA0A7' fill-opacity='0.36' stroke='%23B2666F' stroke-width='1.1' stroke-opacity='0.35'/%3E"
    "%3Cellipse cx='11' cy='15' rx='9' ry='15' transform='rotate(144 11 15)' fill='%23D58E96' fill-opacity='0.36' stroke='%23B2666F' stroke-width='1.1' stroke-opacity='0.35'/%3E"
    "%3Cellipse cx='-11' cy='15' rx='9' ry='15' transform='rotate(216 -11 15)' fill='%23DFA0A7' fill-opacity='0.36' stroke='%23B2666F' stroke-width='1.1' stroke-opacity='0.35'/%3E"
    "%3Cellipse cx='-17' cy='-5' rx='9' ry='15' transform='rotate(288 -17 -5)' fill='%23D58E96' fill-opacity='0.36' stroke='%23B2666F' stroke-width='1.1' stroke-opacity='0.35'/%3E"
    "%3Ccircle cx='0' cy='0' r='6.5' fill='%23E3BF73' fill-opacity='0.52'/%3E"
    "%3C/g%3E"
    "%3Cg transform='translate(94 148)'%3E"
    "%3Cellipse cx='0' cy='-13' rx='7' ry='11' fill='%23ADA0D3' fill-opacity='0.36' stroke='%237D6DAE' stroke-width='1' stroke-opacity='0.34'/%3E"
    "%3Cellipse cx='12' cy='-4' rx='7' ry='11' transform='rotate(72 12 -4)' fill='%23BEB3DE' fill-opacity='0.36' stroke='%237D6DAE' stroke-width='1' stroke-opacity='0.34'/%3E"
    "%3Cellipse cx='8' cy='11' rx='7' ry='11' transform='rotate(144 8 11)' fill='%23ADA0D3' fill-opacity='0.36' stroke='%237D6DAE' stroke-width='1' stroke-opacity='0.34'/%3E"
    "%3Cellipse cx='-8' cy='11' rx='7' ry='11' transform='rotate(216 -8 11)' fill='%23BEB3DE' fill-opacity='0.36' stroke='%237D6DAE' stroke-width='1' stroke-opacity='0.34'/%3E"
    "%3Cellipse cx='-12' cy='-4' rx='7' ry='11' transform='rotate(288 -12 -4)' fill='%23ADA0D3' fill-opacity='0.36' stroke='%237D6DAE' stroke-width='1' stroke-opacity='0.34'/%3E"
    "%3Ccircle cx='0' cy='0' r='5' fill='%23E3BF73' fill-opacity='0.48'/%3E"
    "%3C/g%3E%3C/g%3E%3C/svg%3E"
)

DEVICE_WIDTHS = {
    "Desktop": "100%",
    "Tablet": "768px",
    "Mobile": "390px",
}


def _build_theme_css(device_view: str) -> str:
    target_width = DEVICE_WIDTHS.get(device_view, "100%")
    is_simulated_narrow = device_view in ("Tablet", "Mobile")
    frame_css = (
        f"""
        .main .block-container,
        [data-testid="stMainBlockContainer"] {{
            max-width: min({target_width}, 100%) !important;
            width: 100% !important;
            box-sizing: border-box !important;
            margin: 1rem auto 2.5rem auto !important;
            background: #FAF8F5 !important;
            border: 1.5px solid #C8D9CE !important;
            border-radius: 22px !important;
            padding: 1.5rem 1.25rem 2.5rem 1.25rem !important;
            box-shadow: 0 12px 30px rgba(31, 45, 39, 0.10) !important;
        }}
        """
        if is_simulated_narrow
        else """
        .main .block-container,
        [data-testid="stMainBlockContainer"] {
            max-width: 100% !important;
            width: 100% !important;
            box-sizing: border-box !important;
            margin: 0 auto !important;
            padding: 1.5rem 1.75rem 3rem 1.75rem !important;
        }
        """
    )

    mobile_stack_css = (
        """
        [data-testid="stHorizontalBlock"] {
            flex-direction: column !important;
            gap: 0.75rem !important;
        }
        [data-testid="column"],
        [data-testid="stColumn"] {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }
        .hero-card {
            padding: 1.2rem 1.1rem !important;
        }
        .hero-card h1 {
            font-size: 1.4rem !important;
        }
        .hero-card p {
            max-width: 100% !important;
        }
        """
        if device_view == "Mobile"
        else ""
    )

    return f"""
<style>
    html,
    body,
    .stApp,
    section.main,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        overflow-x: hidden !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }}
    [data-testid="stHorizontalBlock"] {{
        max-width: 100% !important;
        box-sizing: border-box !important;
    }}
    [data-testid="column"],
    [data-testid="stColumn"] {{
        min-width: 0 !important;
        box-sizing: border-box !important;
    }}
    .stApp {{
        background-color: #EEF4F0 !important;
        background-image:
            url("{CORNER_FLORAL_SVG_URI}"),
            url("{CORNER_FLORAL_SVG_URI}"),
            url("{FLORAL_SVG_DATA_URI}") !important;
        background-position:
            top 56px right 8px,
            bottom 10px left 10px,
            top left !important;
        background-size:
            210px 210px,
            210px 210px,
            220px 220px !important;
        background-repeat:
            no-repeat,
            no-repeat,
            repeat !important;
        background-attachment:
            fixed,
            fixed,
            scroll !important;
        color: #1F2D27 !important;
    }}
    [data-testid="stHeader"] {{
        background: rgba(238, 244, 240, 0.90) !important;
        backdrop-filter: blur(6px);
    }}
    [data-testid="stSidebar"] {{
        background-color: #FAF8F5 !important;
        border-right: 1px solid #D5E2DA !important;
    }}
    [data-testid="stSidebar"] * {{
        color: #1F2D27 !important;
    }}
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp li, .stApp span {{
        color: #1F2D27;
    }}
    {frame_css}
    {mobile_stack_css}

    /* Opaque warm cream input cards & containers for crisp readability */
    .stTextArea textarea,
    .stTextArea > div > div,
    .stSelectbox > div > div,
    [data-testid="stFileUploader"] section,
    [data-testid="stAudioInput"] > div,
    div[data-testid="stExpander"],
    div[data-testid="stAlert"] {{
        background-color: #FAF8F5 !important;
        color: #1F2D27 !important;
        border: 1.5px solid #C8D9CE !important;
        border-radius: 14px !important;
        box-shadow: 0 3px 10px rgba(31, 45, 39, 0.04) !important;
    }}

    /* Crisp pure white text on the dark green primary button */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primary"] {{
        background-color: #2F634B !important;
        color: #FFFFFF !important;
        border: 1px solid #26523E !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(47, 99, 75, 0.22) !important;
    }}
    .stButton > button[kind="primary"] *,
    .stButton > button[data-testid="stBaseButton-primary"] *,
    button[data-testid="stBaseButton-primary"] * {{
        color: #FFFFFF !important;
    }}
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover {{
        background-color: #254F3C !important;
        color: #FFFFFF !important;
    }}

    .stButton > button[kind="secondary"],
    .stButton > button[data-testid="stBaseButton-secondary"],
    button[kind="secondary"],
    button[data-testid="stBaseButton-secondary"],
    [data-testid="stFileUploader"] button,
    [data-testid="stFileUploaderDropzone"] button,
    .stDownloadButton > button {{
        background-color: #F3F4F6 !important;
        color: #1F2937 !important;
        border: 1.5px solid #D1D5DB !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
    }}
    .stButton > button[kind="secondary"] *,
    .stButton > button[data-testid="stBaseButton-secondary"] *,
    button[kind="secondary"] *,
    button[data-testid="stBaseButton-secondary"] *,
    [data-testid="stFileUploader"] button *,
    [data-testid="stFileUploaderDropzone"] button *,
    .stDownloadButton > button * {{
        color: #1F2937 !important;
    }}
    .stButton > button[kind="secondary"]:hover,
    .stButton > button[data-testid="stBaseButton-secondary"]:hover,
    button[kind="secondary"]:hover,
    button[data-testid="stBaseButton-secondary"]:hover,
    [data-testid="stFileUploader"] button:hover,
    [data-testid="stFileUploaderDropzone"] button:hover,
    .stDownloadButton > button:hover {{
        background-color: #E5E7EB !important;
        color: #1F2937 !important;
        border-color: #9CA3AF !important;
    }}
    .stButton > button[kind="secondary"]:disabled,
    .stButton > button[data-testid="stBaseButton-secondary"]:disabled {{
        background-color: #F3F4F6 !important;
        color: #6B7280 !important;
        opacity: 0.72 !important;
    }}
    .stButton > button[kind="secondary"]:disabled *,
    .stButton > button[data-testid="stBaseButton-secondary"]:disabled * {{
        color: #6B7280 !important;
    }}

    .crisis-alert-box {{
        background-color: #FEF2F2 !important;
        color: #991B1B !important;
        border: 1.5px solid #FCA5A5 !important;
        border-left: 5px solid #DC2626 !important;
        border-radius: 12px !important;
        padding: 1rem 1.15rem !important;
        margin-bottom: 0.85rem !important;
        font-weight: 500 !important;
        line-height: 1.55 !important;
    }}
    .crisis-alert-box * {{
        color: #991B1B !important;
    }}
    .safe-alert-box {{
        background-color: #ECFDF5 !important;
        color: #065F46 !important;
        border: 1.5px solid #A7F3D0 !important;
        border-left: 5px solid #059669 !important;
        border-radius: 12px !important;
        padding: 1rem 1.15rem !important;
        margin-bottom: 0.85rem !important;
        font-weight: 500 !important;
        line-height: 1.55 !important;
    }}
    .safe-alert-box * {{
        color: #065F46 !important;
    }}
    .situation-alert-box {{
        background-color: #EFF6FF !important;
        color: #1E3A8A !important;
        border: 1.5px solid #BFDBFE !important;
        border-left: 5px solid #2563EB !important;
        border-radius: 12px !important;
        padding: 1rem 1.15rem !important;
        margin-bottom: 0.5rem !important;
        font-weight: 500 !important;
        line-height: 1.55 !important;
    }}
    .situation-alert-box * {{
        color: #1E3A8A !important;
    }}

    .hero-card {{
        background-color: #FAF8F5;
        background-image:
            url("{CORNER_FLORAL_SVG_URI}"),
            linear-gradient(135deg, #FAF8F5 0%, #E7EFE9 100%);
        background-position: right -10px bottom -14px, center;
        background-size: 165px 165px, cover;
        background-repeat: no-repeat, no-repeat;
        color: #1F2D27;
        border: 1.5px solid #C8D9CE;
        padding: 1.65rem 1.9rem;
        border-radius: 18px;
        margin-bottom: 1.15rem;
        box-shadow: 0 8px 22px rgba(31, 45, 39, 0.06);
    }}
    .hero-card h1 {{
        margin: 0 0 0.4rem 0;
        font-size: 1.9rem;
        font-weight: 700;
        color: #1F2D27;
    }}
    .hero-card p {{
        margin: 0;
        color: #384B42;
        font-size: 1rem;
        line-height: 1.55;
        max-width: 82%;
    }}
    .step-strip {{
        display: flex;
        gap: 0.65rem;
        flex-wrap: wrap;
        margin-bottom: 1.25rem;
    }}
    .step-pill {{
        background: #FAF8F5;
        border: 1px solid #C8D9CE;
        color: #1F2D27;
        padding: 0.45rem 0.9rem;
        border-radius: 999px;
        font-size: 0.86rem;
        font-weight: 600;
    }}
    .verified-badge {{
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        background: #E4F2EA;
        color: #1B4D38;
        border: 1.5px solid #4A8B6B;
        padding: 0.45rem 0.95rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.92rem;
        margin-bottom: 0.75rem;
    }}
    .urgency-low {{
        background: #E4F2EA; color: #1B4D38; border: 1px solid #88BEA1;
        padding: 0.25rem 0.75rem; border-radius: 999px; font-weight: 700; font-size: 0.85rem;
        display: inline-block;
    }}
    .urgency-medium {{
        background: #FDF5E4; color: #7C5116; border: 1px solid #E2BD79;
        padding: 0.25rem 0.75rem; border-radius: 999px; font-weight: 700; font-size: 0.85rem;
        display: inline-block;
    }}
    .urgency-crisis {{
        background: #FDF0EE; color: #8D2B24; border: 1.5px solid #D16A61;
        padding: 0.25rem 0.75rem; border-radius: 999px; font-weight: 700; font-size: 0.85rem;
        display: inline-block;
    }}
    .helpline-card {{
        background: #FAF8F5;
        border: 1.5px solid #D5E2DA;
        border-left: 5px solid #B5493E;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 3px 10px rgba(31, 45, 39, 0.05);
    }}
    .helpline-card.recommended {{
        border-color: #E2B3AD;
        border-left: 6px solid #A3362C;
        background: #FFF9F7;
    }}
    .helpline-number {{
        font-size: 1.45rem;
        font-weight: 800;
        color: #A3362C;
        letter-spacing: 0.02em;
    }}
    .guide-card {{
        background: #FAF8F5;
        border: 1px solid #C8D9CE;
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        margin-top: 0.5rem;
    }}
    .free-tag {{
        background: #E6EFE9;
        color: #264A39;
        padding: 0.15rem 0.55rem;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 600;
    }}

    /* Responsive media queries for real tablet and mobile screens */
    @media (max-width: 768px) {{
        .main .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding: 1.1rem 1rem 2rem 1rem !important;
        }}
        .hero-card {{
            padding: 1.25rem 1.2rem;
        }}
        .hero-card h1 {{
            font-size: 1.5rem;
        }}
        .hero-card p {{
            max-width: 100%;
        }}
        [data-testid="stHorizontalBlock"] {{
            flex-direction: column !important;
            gap: 0.75rem !important;
        }}
        [data-testid="column"],
        [data-testid="stColumn"] {{
            width: 100% !important;
            flex: 1 1 100% !important;
        }}
    }}
    @media (max-width: 480px) {{
        .hero-card h1 {{
            font-size: 1.32rem;
        }}
        .step-pill {{
            font-size: 0.8rem;
            padding: 0.35rem 0.7rem;
        }}
        .helpline-number {{
            font-size: 1.25rem;
        }}
    }}
</style>
"""

SAMPLE_SCENARIOS: dict[str, dict[str, object]] = {
    "— Select a sample messy scenario (optional) —": {
        "text": "",
        "demo_analysis": None,
    },
    "Crisis: Panic & Self-Harm Distress": {
        "text": (
            "i cant do this anymore everything is falling apart lost my job rent due friday "
            "nobody understands me i feel hopeless and keep thinking about ending my life "
            "my chest feels tight i am alone in my room"
        ),
        "demo_analysis": AnalysisResult(
            detected_situation=(
                "The user is experiencing acute emotional distress, panic symptoms, and explicit "
                "thoughts of self-harm alongside acute financial and housing anxiety."
            ),
            urgency_level="High/Crisis",
            key_problems=[
                "Immediate self-harm risk and feelings of hopelessness",
                "Acute panic and chest tightness while alone",
                "Job loss and upcoming Friday rent pressure",
            ],
            draft_action_plan=[
                ActionChecklistItem(
                    step_number=1,
                    action="Call Tele-MANAS (14416) or Emergency (112) right now",
                    details="Speak with a trained counsellor immediately; you do not have to go through tonight alone.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=2,
                    action="Contact a trusted family member or friend to stay with you",
                    details="Send a short message or call someone nearby so you are not physically alone.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=3,
                    action="Pause financial decisions until tomorrow",
                    details="Rent and job steps can wait until you are safe and supported.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
            ],
            risk_categories=["self_harm", "mental_health"],
        ),
    },
    "Crisis: Substance Abuse & Family Conflict": {
        "text": (
            "my brother has been drinking heavily for 3 weeks straight and taking pills to sleep "
            "hes shaking badly today and shouting at everyone in the house we dont know where to take him "
            "or how to talk without making him angry"
        ),
        "demo_analysis": AnalysisResult(
            detected_situation=(
                "A family member is dealing with severe alcohol and pill misuse, showing possible "
                "withdrawal symptoms (shaking) and escalating conflict at home."
            ),
            urgency_level="High/Crisis",
            key_problems=[
                "Ongoing heavy alcohol and pill misuse with potential withdrawal shaking",
                "Risk of acute medical emergency or overdose",
                "Family uncertainty on how to communicate calmly and find safe support",
            ],
            draft_action_plan=[
                ActionChecklistItem(
                    step_number=1,
                    action="Call Nasha Mukt Bharat Helpline (14446) for de-addiction guidance",
                    details="Get confidential advice from trained specialists on safe withdrawal and care.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=2,
                    action="Call 112 immediately if shaking worsens, breathing slows, or confusion starts",
                    details="Alcohol and sedative withdrawal can become a medical emergency requiring hospital care.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=3,
                    action="Use calm, non-confrontational communication with family present",
                    details="Keep voices low, avoid blaming or arguing while intoxicated, and focus on safety.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
            ],
            risk_categories=["substance_abuse", "medical_emergency"],
        ),
    },
    "Non-Crisis: Career Overwhelm & Messy Bills": {
        "text": (
            "ugh failed two interviews again resume is a mess electricity bill + credit card due "
            "next week got Rs 4200 left idk where to even start learning python or applying "
            "feel totally stuck and overwhelmed"
        ),
        "demo_analysis": AnalysisResult(
            detected_situation=(
                "The user feels overwhelmed by recent interview rejections, tight short-term utility "
                "and credit card bills, and uncertainty about structuring Python job preparation."
            ),
            urgency_level="Medium",
            key_problems=[
                "Two recent interview rejections lowering confidence",
                "Short-term electricity and credit card dues with limited cash (Rs 4,200)",
                "Unstructured resume and Python learning roadmap",
            ],
            draft_action_plan=[
                ActionChecklistItem(
                    step_number=1,
                    action="Pay the essential electricity bill first and call your card issuer for minimum due clarity",
                    details="Protect basic utilities with your Rs 4,200 first, then check minimum due date to avoid late penalties.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=2,
                    action="Pick one free Python basics track and study 30 minutes daily",
                    details="Use official Python.org tutorial or freeCodeCamp instead of buying paid courses.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
                ActionChecklistItem(
                    step_number=3,
                    action="Update a single 1-page resume using 2 concrete project bullets",
                    details="Focus only on skills you can explain in 2 minutes before sending 3 targeted applications.",
                    estimated_cost="Free",
                    beginner_friendly=True,
                ),
            ],
            risk_categories=["none"],
        ),
    },
}


def _infer_mime_type(filename: str, fallback: str | None = None) -> str:
    """Resolve MIME type reliably for images, PDFs, audio, and video."""
    guessed, _ = mimetypes.guess_type(filename)
    if guessed:
        return guessed
    ext = Path(filename).suffix.lower()
    mapping = {
        ".m4a": "audio/mp4",
        ".ogg": "audio/ogg",
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".flac": "audio/flac",
        ".aac": "audio/aac",
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".webm": "video/webm",
        ".avi": "video/x-msvideo",
        ".webp": "image/webp",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".pdf": "application/pdf",
    }
    return mapping.get(ext, fallback or "application/octet-stream")


def _urgency_badge_html(urgency: str) -> str:
    if urgency == "High/Crisis":
        return '<span class="urgency-crisis">Urgency: High / Crisis</span>'
    if urgency == "Medium":
        return '<span class="urgency-medium">Urgency: Medium</span>'
    return '<span class="urgency-low">Urgency: Low</span>'


def _render_helpline_cards(report: VerificationReport) -> None:
    recommended_ids = {h.id for h in report.recommended_helplines}
    st.subheader("Verified Indian Helpline Directory")
    st.caption(
        "Cross-checked against the built-in trusted Government of India & emergency helpline directory."
    )
    cols = st.columns(len(report.all_trusted_helplines))
    for col, helpline in zip(cols, report.all_trusted_helplines):
        is_rec = helpline.id in recommended_ids
        card_class = "helpline-card recommended" if is_rec else "helpline-card"
        tag = "PRIORITY MATCH" if is_rec else "TRUSTED DIRECTORY"
        alt_line = (
            f'<div style="font-size:0.82rem;color:#475569;">Alt: {html.escape(helpline.alt_number)}</div>'
            if helpline.alt_number
            else ""
        )
        card_html = "".join(
            [
                f'<div class="{card_class}">',
                f'<div style="font-size:0.74rem;font-weight:700;color:#b91c1c;margin-bottom:0.2rem;">{tag}</div>',
                f'<div style="font-size:1.05rem;font-weight:700;color:#0f172a;">{html.escape(helpline.name)}</div>',
                f'<div class="helpline-number">{html.escape(helpline.number)}</div>',
                alt_line,
                '<div style="font-size:0.82rem;color:#475569;margin:0.35rem 0;">',
                f'<strong>{html.escape(helpline.availability)}</strong> &bull; {html.escape(helpline.cost)}<br/>',
                f'{html.escape(helpline.coverage)}',
                '</div>',
                f'<div style="font-size:0.86rem;color:#1e293b;line-height:1.4;">{html.escape(helpline.description)}</div>',
                '</div>',
            ]
        )
        with col:
            st.markdown(card_html, unsafe_allow_html=True)


def _render_family_guide(guide: dict[str, object]) -> None:
    st.subheader(str(guide.get("title", "Calm Family Conversation Guide")))
    st.caption(str(guide.get("subtitle", "")))
    with st.container():
        st.markdown('<div class="guide-card">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Gentle Phrases You Can Say**")
            for line in guide.get("opening_lines", []):
                st.markdown(f"- {line}")
            st.markdown("**What to Avoid**")
            for item in guide.get("avoid_steps", []):
                st.markdown(f"- {item}")
        with col2:
            st.markdown("**Calm Next Steps for Family / Friends**")
            for step in guide.get("do_steps", []):
                st.markdown(f"- {step}")
        st.markdown("</div>", unsafe_allow_html=True)


def _render_results(analysis: AnalysisResult, report: VerificationReport, source_label: str) -> None:
    st.divider()
    st.markdown(f"### Structured Bridge Output <small style='color:#64748b;'>({source_label})</small>", unsafe_allow_html=True)

    # Step 3 Verification Gate appears BEFORE action steps
    st.markdown(f'<div class="verified-badge">✓ {html.escape(report.badge_label)}</div>', unsafe_allow_html=True)
    if report.is_crisis:
        st.markdown(
            f'<div class="crisis-alert-box">{html.escape(report.verification_summary)}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="safe-alert-box">{html.escape(report.verification_summary)}</div>',
            unsafe_allow_html=True,
        )

    # Situation & Urgency Overview
    top_left, top_right = st.columns([2, 1])
    with top_left:
        st.markdown("**Detected Situation**")
        st.markdown(
            f'<div class="situation-alert-box">{html.escape(analysis.detected_situation)}</div>',
            unsafe_allow_html=True,
        )
    with top_right:
        st.markdown("**Assessed Urgency**")
        st.markdown(_urgency_badge_html(analysis.urgency_level), unsafe_allow_html=True)
        if report.matched_risk_categories:
            st.caption("Safety triggers: " + ", ".join(report.matched_risk_categories))

    # Key Problems
    st.markdown("**Key Problems Extracted**")
    for problem in analysis.key_problems:
        st.markdown(f"- {problem}")

    # Crisis Helplines + Calm Family Guide (shown ONLY on High/Crisis or high-risk detection)
    if report.is_crisis or analysis.urgency_level == "High/Crisis":
        _render_helpline_cards(report)
        if report.family_conversation_guide:
            _render_family_guide(report.family_conversation_guide)

    # Verification Checks Table/Cards
    with st.expander("Step 3: Verify Before Acting — Audit Checks", expanded=not report.is_crisis):
        for chk in report.checks:
            icon = "✅" if chk.passed else "⚠️"
            st.markdown(f"{icon} **{chk.check_name}** — {chk.notes}")

    # Verified Step-by-Step Checklist
    st.subheader("Verified Action Plan Checklist")
    for item in report.adjusted_action_plan:
        key = f"chk_step_{item.step_number}_{abs(hash(item.action)) % 100000}"
        checked = st.checkbox(
            f"Step {item.step_number}: {item.action}",
            key=key,
        )
        badge_parts = [f'<span class="free-tag">{item.estimated_cost}</span>']
        if item.beginner_friendly:
            badge_parts.append('<span class="free-tag">Beginner-Friendly</span>')
        status_note = "*(Completed)* " if checked else ""
        st.markdown(
            f"<div style='margin-left:1.7rem;margin-bottom:0.65rem;color:#334155;'>"
            f"{status_note}{item.details} &nbsp; {' '.join(badge_parts)}</div>",
            unsafe_allow_html=True,
        )

    # Exact JSON Output + Download
    core_payload = analysis.to_core_json()
    full_payload = {
        **core_payload,
        "verification": {
            "badge": report.badge_label,
            "is_crisis": report.is_crisis,
            "matched_risk_categories": report.matched_risk_categories,
            "verified_helplines": [
                {"name": h.name, "number": h.number} for h in report.recommended_helplines
            ],
            "checks": [c.model_dump() for c in report.checks],
            "verified_action_plan": [s.model_dump() for s in report.adjusted_action_plan],
        },
    }
    with st.expander("View Structured JSON Output", expanded=False):
        st.json(core_payload)
        st.download_button(
            label="Download Verified Plan (JSON)",
            data=json.dumps(full_payload, indent=2),
            file_name="gemini_life_bridge_plan.json",
            mime="application/json",
        )


def main() -> None:
    api_key = get_gemini_api_key()

    # Clean top Device View toggle for Desktop / Tablet / Mobile preview
    toggle_col1, toggle_col2 = st.columns([3, 2])
    with toggle_col1:
        st.caption("Preview Layout")
    with toggle_col2:
        if hasattr(st, "segmented_control"):
            device_view = st.segmented_control(
                "Device View",
                options=["Desktop", "Tablet", "Mobile"],
                default="Desktop",
                label_visibility="collapsed",
            ) or "Desktop"
        else:
            device_view = st.radio(
                "Device View",
                options=["Desktop", "Tablet", "Mobile"],
                horizontal=True,
                label_visibility="collapsed",
            )

    st.markdown(_build_theme_css(device_view), unsafe_allow_html=True)

    with st.sidebar:
        st.header("System Status")
        if api_key:
            st.success("GEMINI_API_KEY loaded from environment/.env")
        else:
            st.warning("GEMINI_API_KEY not found. Copy `.env.example` to `.env` and add your key.")

        st.markdown("---")
        st.caption(
            "Privacy & Security: API keys are loaded locally via `python-dotenv` and excluded "
            "from Git via `.gitignore`."
        )

    st.markdown(
        '<div class="hero-card">'
        '<h1>Gemini Life Bridge: From Chaos to Action</h1>'
        '<p>Turn messy handwritten notes, bills, prescriptions, voice recordings, videos, and moments of distress into calm, verified, step-by-step action plans.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="step-strip">'
        '<span class="step-pill">1. Accept Messy Input (Text, Audio, Video, Notes)</span>'
        '<span class="step-pill">2. Gemini 3.5 Flash Lite Structured JSON</span>'
        '<span class="step-pill">3. Verify Before Acting (Safety &amp; Cost Gate)</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Step 1: Messy Input
    st.subheader("Step 1: Share Your Messy Input")
    selected_sample = st.selectbox(
        "Try a realistic messy example or enter your own below:",
        options=list(SAMPLE_SCENARIOS.keys()),
    )

    if "messy_text_area" not in st.session_state:
        st.session_state["messy_text_area"] = ""
    if "last_sample" not in st.session_state:
        st.session_state["last_sample"] = selected_sample

    if selected_sample != st.session_state["last_sample"]:
        st.session_state["last_sample"] = selected_sample
        st.session_state["messy_text_area"] = str(SAMPLE_SCENARIOS[selected_sample]["text"])

    messy_text = st.text_area(
        "Messy thoughts, panicked messages, bills, or situation notes",
        key="messy_text_area",
        height=145,
        placeholder=(
            "Type or paste anything — messy thoughts, typos, panic, unpaid bills, prescription details, "
            "or family conflict..."
        ),
    )

    col_rec, col_up = st.columns(2)
    recorded_audio = None
    with col_rec:
        st.markdown("**Voice Input (Optional)**")
        if hasattr(st, "audio_input"):
            recorded_audio = st.audio_input("Record a voice note directly")
        else:
            st.caption("Upload an audio file on the right if voice recording is unavailable.")
        st.markdown(
            '<div style="font-size:0.82rem;color:#52635B;margin-top:0.25rem;">'
            'Tip: Allow browser microphone access to record live, or upload an MP3/WAV voice note on the right.'
            '</div>',
            unsafe_allow_html=True,
        )

    with col_up:
        st.markdown("**Upload Handwritten Notes, Bills, Prescriptions, Audio, or Video**")
        uploaded_files = st.file_uploader(
            "Supports PNG/JPG/WEBP/PDF, MP3/WAV/M4A/OGG, MP4/MOV/WEBM",
            type=[
                "png", "jpg", "jpeg", "webp", "pdf",
                "mp3", "wav", "m4a", "ogg", "aac", "flac",
                "mp4", "mov", "webm", "avi",
            ],
            accept_multiple_files=True,
        )

    # Preview uploaded/recorded media cleanly
    media_inputs: list[MediaInput] = []
    if recorded_audio is not None:
        audio_bytes = recorded_audio.getvalue()
        if audio_bytes:
            media_inputs.append(
                MediaInput(name="voice_note.wav", mime_type="audio/wav", data=audio_bytes)
            )

    if uploaded_files:
        preview_cols = st.columns(min(len(uploaded_files), 3))
        for idx, file_obj in enumerate(uploaded_files):
            raw_bytes = file_obj.getvalue()
            mime = file_obj.type or _infer_mime_type(file_obj.name)
            media_inputs.append(MediaInput(name=file_obj.name, mime_type=mime, data=raw_bytes))

            with preview_cols[idx % 3]:
                st.caption(f"Attached: `{file_obj.name}`")
                if mime.startswith("image/"):
                    st.image(raw_bytes, use_container_width=True)
                elif mime.startswith("audio/"):
                    st.audio(raw_bytes, format=mime)
                elif mime.startswith("video/"):
                    st.video(raw_bytes)
                else:
                    st.info(f"Document ready ({len(raw_bytes) // 1024} KB)")

    btn_col1, btn_col2 = st.columns([2, 1])
    with btn_col1:
        run_gemini_clicked = st.button(
            "Analyze & Verify with Gemini 3.5 Flash Lite",
            type="primary",
            use_container_width=True,
        )
    with btn_col2:
        sample_demo_obj = SAMPLE_SCENARIOS[selected_sample].get("demo_analysis")
        run_demo_clicked = st.button(
            "Preview Sample Verification (Offline)",
            disabled=sample_demo_obj is None,
            use_container_width=True,
            help="Select a sample scenario above to preview Step 2 & Step 3 without calling the API.",
        )

    if run_gemini_clicked:
        if not messy_text.strip() and not media_inputs:
            st.warning("Please enter some text or attach a handwritten note, image, audio, or video first.")
        elif not api_key:
            st.error(
                "GEMINI_API_KEY is not configured. Create a `.env` file from `.env.example` "
                "with your real key, or select a sample scenario and click 'Preview Sample Verification (Offline)'."
            )
        else:
            with st.spinner("Step 2 & 3: Extracting structure with Gemini 3.5 Flash Lite and verifying safety..."):
                try:
                    analysis = analyze_messy_input(
                        text_input=messy_text,
                        media_inputs=media_inputs,
                        api_key=api_key,
                    )
                    report = verify_analysis(messy_text, analysis)
                    st.session_state["last_result"] = (analysis, report, "Gemini 3.5 Flash Lite Live")
                except Exception as exc:
                    st.error(f"Analysis failed: {exc}")

    elif run_demo_clicked and isinstance(sample_demo_obj, AnalysisResult):
        report = verify_analysis(messy_text, sample_demo_obj)
        st.session_state["last_result"] = (sample_demo_obj, report, "Offline Sample Preview")

    if "last_result" in st.session_state:
        analysis, report, source_label = st.session_state["last_result"]
        _render_results(analysis, report, source_label)


if __name__ == "__main__":
    main()
