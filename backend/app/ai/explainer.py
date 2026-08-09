"""
SiteX — AI Explainer
Template-based explanations for MVP.
When Claude API key is configured, enhances with AI-generated contextual fixes.
"""

from typing import Any
from app.core.config import settings


async def generate_explanations(
    mistakes: list[dict],
    tech_data: dict,
    scores: dict,
) -> dict[str, Any]:
    """
    Generate human-friendly explanations for scan results.
    MVP uses template-based explanations.
    """
    # Check if Claude API is available
    if settings.CLAUDE_API_KEY:
        return await _ai_explain(mistakes, tech_data, scores)

    return _template_explain(mistakes, tech_data, scores)


def _template_explain(
    mistakes: list[dict],
    tech_data: dict,
    scores: dict,
) -> dict[str, Any]:
    """Generate template-based explanations."""
    overall = scores.get("overall", {})
    security = scores.get("security", {})
    performance = scores.get("performance", {})

    # Overall summary
    grade = overall.get("grade", "?")
    score = overall.get("score", 0)

    if grade == "A":
        summary = f"Excellent! Your site scored {score}/100. Security and performance are well configured. Only minor improvements possible."
    elif grade == "B":
        summary = f"Good job! Your site scored {score}/100. A few improvements will take it from good to great."
    elif grade == "C":
        summary = f"Your site scored {score}/100. There are several issues that need attention — especially in {'security' if security.get('score', 100) < performance.get('score', 100) else 'performance'}."
    elif grade == "D":
        summary = f"Your site scored {score}/100. Multiple significant issues found. Fixing the critical ones should be your top priority."
    else:
        summary = f"Your site scored {score}/100. There are serious issues that need immediate attention. Start with the critical security issues below."

    # Priority actions
    critical_mistakes = [m for m in mistakes if m["severity"] == "critical"]
    high_mistakes = [m for m in mistakes if m["severity"] == "high"]

    priority_actions = []
    for m in (critical_mistakes + high_mistakes)[:5]:
        priority_actions.append({
            "title": m["title"],
            "why": m["risk"],
            "time": m["time_to_fix"],
            "severity": m["severity"],
        })

    # Time estimate
    total_minutes = 0
    for m in mistakes:
        time_str = m.get("time_to_fix", "10 minutes")
        if "hour" in time_str:
            try:
                hrs = float(time_str.split("-")[0].strip() if "-" in time_str else time_str.split()[0])
                total_minutes += int(hrs * 60)
            except ValueError:
                total_minutes += 60
        elif "minute" in time_str:
            try:
                mins = int(time_str.split()[0])
                total_minutes += mins
            except ValueError:
                total_minutes += 10

    if total_minutes < 60:
        time_estimate = f"{total_minutes} minutes"
    else:
        hours = total_minutes // 60
        mins = total_minutes % 60
        time_estimate = f"{hours}h {mins}m" if mins else f"{hours} hours"

    return {
        "summary": summary,
        "priority_actions": priority_actions,
        "estimated_fix_time": time_estimate,
        "ai_powered": False,
    }


async def _ai_explain(
    mistakes: list[dict],
    tech_data: dict,
    scores: dict,
) -> dict[str, Any]:
    """
    AI-powered explanations using Claude API.
    TODO: Implement when API key is provided.
    """
    # For now, fall back to template
    result = _template_explain(mistakes, tech_data, scores)
    result["ai_powered"] = False
    result["ai_note"] = "Claude AI integration coming soon"
    return result
