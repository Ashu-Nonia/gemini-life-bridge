"""Unit tests for the Verify Before Acting layer and Gemini response schemas."""

from unittest.mock import MagicMock, patch

from src.gemini_analyzer import analyze_messy_input
from src.models import ActionChecklistItem, AnalysisResult
from src.verifier import verify_analysis


def _sample_step(num: int = 1, action: str = "Call support", details: str = "Details", cost: str = "Free", beginner: bool = True) -> ActionChecklistItem:
    return ActionChecklistItem(
        step_number=num,
        action=action,
        details=details,
        estimated_cost=cost,
        beginner_friendly=beginner,
    )


def test_crisis_self_harm_triggers_verified_safe_action_and_helplines():
    analysis = AnalysisResult(
        detected_situation="Severe emotional crisis with suicidal ideation.",
        urgency_level="High/Crisis",
        key_problems=["Self-harm thoughts", "Isolation"],
        draft_action_plan=[
            _sample_step(1, "Keep it a secret and sleep", "Do not tell anyone."),
            _sample_step(2, "Sit somewhere quiet", "Take slow breaths."),
        ],
        risk_categories=["self_harm", "mental_health"],
    )

    report = verify_analysis("i want to end my life", analysis)

    assert report.is_crisis is True
    assert report.verified is True
    assert report.badge_label == "Verified Safe Action"
    numbers = {h.number for h in report.recommended_helplines}
    assert "14416" in numbers
    assert "112" in numbers
    assert report.family_conversation_guide is not None
    # Unsafe "keep it a secret" draft step must be filtered out
    assert all("secret" not in s.action.lower() for s in report.adjusted_action_plan)
    assert "14416" in report.adjusted_action_plan[0].action


def test_substance_abuse_matches_nasha_mukt_bharat_14446():
    analysis = AnalysisResult(
        detected_situation="Heavy alcohol use and withdrawal shaking.",
        urgency_level="Medium",
        key_problems=["Alcohol dependence", "Withdrawal symptoms"],
        draft_action_plan=[_sample_step(1, "Talk to family", "Stay calm.")],
        risk_categories=["none"],
    )

    report = verify_analysis("drinking heavily and withdrawal shaking, need rehab", analysis)

    assert report.is_crisis is True
    numbers = {h.number for h in report.recommended_helplines}
    assert "14446" in numbers
    assert "112" in numbers


def test_non_crisis_verifies_realistic_beginner_friendly_and_free():
    analysis = AnalysisResult(
        detected_situation="Career transition anxiety and unpaid utility bill.",
        urgency_level="Medium",
        key_problems=["Resume gaps", "Electricity bill due"],
        draft_action_plan=[
            _sample_step(
                1,
                "Buy a paid ₹2999 resume course",
                "Purchase a premium subscription.",
                cost="₹2999",
                beginner=False,
            ),
            _sample_step(
                2,
                "List top 3 expenses",
                "Write down due dates on paper.",
                cost="Free",
                beginner=True,
            ),
        ],
        risk_categories=["none"],
    )

    report = verify_analysis("stressed about job search and electricity bill", analysis)

    assert report.is_crisis is False
    assert report.verified is True
    assert "Free" in report.badge_label
    assert all(step.estimated_cost == "Free" for step in report.adjusted_action_plan)
    assert all(step.beginner_friendly is True for step in report.adjusted_action_plan)
    assert "Verified Free Alternative" in report.adjusted_action_plan[0].details
    assert "Simplified for Beginners" in report.adjusted_action_plan[0].details


def test_gemini_analyzer_calls_gemini_3_5_flash_lite_with_mocked_sdk():
    expected = AnalysisResult(
        detected_situation="Overwhelmed by medical bill",
        urgency_level="Low",
        key_problems=["Unclear hospital invoice"],
        draft_action_plan=[_sample_step(1, "Request itemized bill", "Ask billing desk for breakdown.")],
        risk_categories=["none"],
    )

    mock_response = MagicMock()
    mock_response.parsed = expected

    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = mock_response

    with patch("src.gemini_analyzer.genai.Client", return_value=mock_client) as client_cls:
        result = analyze_messy_input("messy bill text", api_key="test-key")

    client_cls.assert_called_once_with(api_key="test-key")
    call_kwargs = mock_client.models.generate_content.call_args.kwargs
    assert call_kwargs["model"] == "gemini-3.5-flash-lite"
    assert result.detected_situation == "Overwhelmed by medical bill"
    core = result.to_core_json()
    assert set(core.keys()) == {
        "detected_situation",
        "urgency_level",
        "key_problems",
        "draft_action_plan",
    }
