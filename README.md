# 🌿 Gemini Life Bridge: From Chaos to Action

> **Turning messy real-world multimodal distress, handwritten notes, voice memos, and unorganized problems into verified, life-saving actions.**

[![Built with Gemini](https://shields.io)](https://google.dev)
[![Frontend](https://shields.io)](https://streamlit.io)
[![Container](https://shields.io)](https://google.com)

🔗 **Live Interactive Application:** [https://gemini-life-bridge-ac8efpitok8qvkyhmnum7x.streamlit.app/]  
💻 **Repository:** `https://github.com/Ashu-Nonia/gemini-life-bridge`  
👥 **Team:** Ashu-Nonia
🏆 **Event:** PromptWars × In AI Era (Hack2skill)

---

## 🎯 Problem Statement & Solution Overview

In high-stress moments—such as personal crises, substance abuse struggles, medical confusion, or overwhelming career anxiety—people rarely type neat, structured prompts. Real-world distress arrives as **chaotic, fragmented, multimodal inputs**: scribbled journal pages, panicked voice notes, confusing bills, or scattered paragraphs.

**Gemini Life Bridge** acts as an intelligent, safety-verified bridge between human chaos and structured action through a strict **4-stage pipeline**:

1. **Accept Messy Multimodal Input:** Ingests unstructured text, live browser microphone voice recordings, uploaded audio/video files, and photos of handwritten notes, bills, or prescriptions.
2. **Gemini Structured Extraction (`google-genai`):** Uses **Gemini 3.5 Flash Lite** with enforced Pydantic/JSON schema output to parse raw input into `detected_situation`, `urgency_level` (`Low`, `Medium`, `High/Crisis`), `key_problems`, and a `draft_action_plan`.
3. **Verify Before Acting (Deterministic Safety Gate):** Audits every AI response before displaying recommendations. High-risk triggers (self-harm, substance abuse, acute crisis, medical emergencies) dynamically unlock verified Indian crisis helplines and a calm family conversation guide rather than unverified AI advice.
4. **Actionable & Accessible Delivery:** Outputs an interactive step-by-step checklist, expandable raw JSON inspection for technical auditing, and a one-click `.txt` downloadable action plan.

---

## 🏗️ System Architecture

```text
┌───────────────────────────────────────────────────────────────────────┐
│  1. MESSY MULTIMODAL INPUT                                            │
│     • Unstructured Text   • Live Voice Mic   • Handwritten Notes/Docs │
└───────────────────────────────────┬───────────────────────────────────┘
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│  2. GEMINI 3.5 FLASH LITE (google-genai SDK)                          │
│     • Multimodal Vision/Audio/Text Parsing                            │
│     • Enforced Structured JSON Schema Output                          │
└───────────────────────────────────┬───────────────────────────────────┘
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│  3. VERIFY BEFORE ACTING (src/verifier.py)                            │
│     • Keyword & Urgency Audit Gate                                    │
│     • Conditional Injection of Verified Helplines (14416 / 14446 / 112) │
│     • Action Feasibility Check (Free / Beginner-Friendly Tags)        │
└───────────────────────────────────┬───────────────────────────────────┘
                                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│  4. ACCESSIBLE ACTION INTERFACE (app.py)                              │
│     • Low-Stress Botanical Palette   • Desktop / Tablet / Mobile View │
│     • Interactive Checklist          • Downloadable Action Plan (.txt)│
└───────────────────────────────────────────────────────────────────────┘
```

---

## ✨ Key Evaluation Pillars

### 1. 🎨 Interface & Human-Centered Design
* **Low-Stress Visual Psychology:** Designed with a calming sage green (`#EEF4F0`), warm cream (`#FAF8F5`), and soft botanical floral aesthetic with high-contrast charcoal typography (`#1F2D27`) to reduce cognitive overload for distressed users.
* **Progressive Disclosure:** Technical details (such as raw structured JSON output) are tucked inside collapsible drawers so end-users see only calm, actionable guidance while evaluators can inspect the underlying schema in one click.
* **One-Click Demo Presets:** Built-in realistic test scenarios allow immediate evaluation across both high-risk crisis cases and everyday stress cases.

### 2. ♿ Accessibility & Responsiveness
* **Multi-Device Viewport Switcher:** Includes a built-in **Desktop / Tablet (`768px`) / Mobile (`390px`)** preview toggle alongside responsive CSS media queries so the app adapts seamlessly to any screen size.
* **Multimodal Input Flexibility:** Users who struggle to type during an emergency can speak directly via the browser microphone, upload an audio file, or snap a photo of handwritten notes.
* **Offline Portability:** Users can download their verified action plan as a plain-text (`.txt`) file for offline access without needing continuous internet connectivity.

### 3. 🔒 Security & Responsible AI Guardrails
* **Zero Hardcoded Secrets:** API credentials (`GEMINI_API_KEY`) are strictly loaded from isolated environment variables (`.env` locally via `python-dotenv` and encrypted Secrets in cloud deployment), with `.env` excluded via `.gitignore` and `.dockerignore`.
* **XSS & HTML Sanitization:** User-generated content and AI outputs are escaped via Python's `html.escape` before rendering inside custom UI cards.
* **Conditional Crisis Escalation:** Verified Indian emergency resources (**Tele-MANAS: `14416`**, **Nasha Mukt Bharat Helpline: `14446`**, **National Emergency: `112`**) remain hidden during routine queries to avoid alarm fatigue, surfacing dynamically only when high-risk indicators are verified.

### 4. ⚡ Gemini API & Modular Engineering
* **Official SDK Integration:** Built cleanly on the modern `google-genai` SDK targeting `gemini-3.5-flash-lite` for ultra-low latency multimodal inference.
* **Clean Separation of Concerns:**
  * `app.py` — Responsive Streamlit frontend and custom accessible theme engine.
  * `src/gemini_analyzer.py` — Multimodal media handling and Gemini structured JSON generation.
  * `src/verifier.py` — Deterministic safety auditing and verified helpline routing.
  * `src/models.py` — Strongly typed data models for structured inputs and outputs.
  * `tests/` — Automated `pytest` suite validating verification logic and schema integrity.

---

## 🚀 Local Setup & Cloud Run Deployment

### Run Locally
```bash
# 1. Clone the repository
git clone https://github.com/Ashu-Nonia/gemini-life-bridge
cd gemini-life-bridge

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env
# Add your GEMINI_API_KEY inside .env

# 4. Run automated tests & launch app
pytest
streamlit run app.py
```

### Deploy via Docker (Google Cloud Run Ready)
```bash
docker build -t gemini-life-bridge .
docker run -p 8080:8080 -e GEMINI_API_KEY="your_api_key_here" gemini-life-bridge
```
