"""Gemini 3.5 Flash Lite multimodal analyzer using the official google-genai SDK."""

from __future__ import annotations

import os
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from src.models import AnalysisResult

MODEL_NAME = "gemini-3.5-flash-lite"
INLINE_BYTES_LIMIT = 18 * 1024 * 1024  # Use Files API above 18 MB for audio/video reliability

SYSTEM_INSTRUCTION = """You are Gemini Life Bridge, a calm, empathetic, practical crisis and life-navigation assistant.
Users may give you very messy, panicked, fragmented text, voice recordings, shaky videos, or photos/scans of handwritten notes, medical bills, and prescriptions.

Your job:
1. Carefully read, transcribe, or OCR all provided modalities (text, audio, video, images, PDFs).
2. Extract and structure the chaos into JSON matching the exact schema:
   - detected_situation: clear, compassionate 1-3 sentence summary of what is happening.
   - urgency_level: strictly one of "Low", "Medium", or "High/Crisis".
     Use "High/Crisis" whenever there is self-harm/suicidal risk, severe mental health crisis, substance abuse/overdose/withdrawal, or medical emergency.
   - key_problems: concise list of the core issues (bills, deadlines, symptoms, emotional distress, job/career blockers, etc.).
   - draft_action_plan: 3 to 6 concrete, ordered steps.
     * For High/Crisis situations: prioritize immediate human safety and calling verified Indian helplines (112 for emergencies, 14416 for Tele-MANAS mental health, 14446 for Nasha Mukt Bharat substance abuse), never give dangerous DIY medical advice.
     * For non-crisis stress/career/bill situations: ensure every step is realistic, beginner-friendly (plain language), and FREE (estimated_cost = "Free").
   - risk_categories: list any applicable tags from ["none", "mental_health", "self_harm", "substance_abuse", "medical_emergency"]. Use ["none"] if none apply.

Be accurate, grounded in what the user actually shared, and non-judgmental."""


@dataclass
class MediaInput:
    """Container for an uploaded or recorded media attachment."""

    name: str
    mime_type: str
    data: bytes


def get_gemini_api_key() -> str | None:
    """Load GEMINI_API_KEY from .env and environment variables."""
    load_dotenv(override=False)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        return None
    return api_key


def _upload_large_media(client: genai.Client, media: MediaInput):
    """Upload larger audio/video files via the Gemini Files API and wait until active."""
    suffix = Path(media.name).suffix or ".bin"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(media.data)
        tmp_path = tmp.name

    try:
        uploaded = client.files.upload(
            file=tmp_path,
            config=types.UploadFileConfig(mime_type=media.mime_type, display_name=media.name),
        )
        # Poll briefly while video/audio finishes processing on Gemini servers
        attempts = 0
        while getattr(uploaded.state, "name", str(uploaded.state)) == "PROCESSING" and attempts < 30:
            time.sleep(1.5)
            uploaded = client.files.get(name=uploaded.name)
            attempts += 1

        state_name = getattr(uploaded.state, "name", str(uploaded.state))
        if state_name == "FAILED":
            raise RuntimeError(f"Gemini File API failed while processing '{media.name}'.")
        return uploaded
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass


def analyze_messy_input(
    text_input: str,
    media_inputs: list[MediaInput] | None = None,
    api_key: str | None = None,
) -> AnalysisResult:
    """Send messy multimodal inputs to Gemini 3.5 Flash Lite and return validated AnalysisResult."""
    resolved_key = api_key or get_gemini_api_key()
    if not resolved_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to your .env file (see .env.example) or environment."
        )

    cleaned_text = (text_input or "").strip()
    attachments = media_inputs or []
    if not cleaned_text and not attachments:
        raise ValueError("Please provide messy text, audio, video, or an image/note to analyze.")

    client = genai.Client(api_key=resolved_key)
    contents: list[object] = []
    uploaded_handles = []

    try:
        prompt_header = (
            "Analyze the following messy user input(s). Extract the situation, urgency level, "
            "key problems, risk categories, and a clear draft action plan."
        )
        if cleaned_text:
            contents.append(f"{prompt_header}\n\nUser Text Input:\n{cleaned_text}")
        else:
            contents.append(f"{prompt_header}\n\n(No text typed; analyze the attached media.)")

        for media in attachments:
            if len(media.data) <= INLINE_BYTES_LIMIT:
                contents.append(types.Part.from_bytes(data=media.data, mime_type=media.mime_type))
            else:
                uploaded = _upload_large_media(client, media)
                uploaded_handles.append(uploaded)
                contents.append(uploaded)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=AnalysisResult,
                temperature=0.2,
            ),
        )

        if getattr(response, "parsed", None) is not None and isinstance(response.parsed, AnalysisResult):
            return response.parsed

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return AnalysisResult.model_validate_json(response.text)
    finally:
        for handle in uploaded_handles:
            try:
                client.files.delete(name=handle.name)
            except Exception:
                pass
