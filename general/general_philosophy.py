from typing import List, Optional, Dict

"""
general_philosophy.py

A small, reusable representation of a general business philosophy suitable for
a multi-focus venture (interior home goods, affordable real estate, charitable
programs focused on women and children). Provides a default philosophy and a
simple builder to produce a concise, shareable statement.

No PII or sensitive data included.
"""


DEFAULT_VALUES = [
    "Respect",
    "Affordability",
    "Quality",
    "Dignity",
    "Transparency",
    "Sustainability",
    "Community-first"
]

DEFAULT_CHARITABLE_FOCUS = [
    "programs supporting women and children",
    "housing stability and safe shelter",
    "skills training and economic opportunity"
]


DEFAULT_PHILOSOPHY: Dict[str, str] = {
    "vision": (
        "To cultivate homes and communities where dignity, safety, and opportunity "
        "are accessible to all."
    ),
    "mission": (
        "Design and deliver thoughtfully made home goods, develop and steward "
        "affordable housing solutions, and direct resources to community-led "
        "charities that uplift women and children."
    ),
    "elevator_pitch": (
        "A values-driven venture combining accessible home design, responsible "
        "affordable real estate, and focused charitable giving to strengthen "
        "families and neighborhoods."
    ),
    "commitments": (
        "Operate with transparency and fiscal responsibility; prioritize affordability "
        "and quality; measure impact; center the needs and voices of served communities."
    ),
    "principles": (
        "1) People-first decisions\n"
        "2) Preserve dignity and privacy\n"
        "3) Sustainable and cost-conscious design\n"
        "4) Collaborate with trusted local partners\n"
        "5) Continuous improvement through feedback"
    ),
    "charitable_policy": (
        "Allocate a defined portion of profits or time to vetted community organizations "
        "focused on women and children, prefer partnerships that emphasize measurable outcomes, "
        "and avoid publicizing beneficiary PII."
    ),
    "operations_overview": (
        "Use ethical sourcing for home goods, employ transparent tenant selection and support "
        "for affordable housing projects, and maintain simple, auditable donation and grant "
        "records."
    )
}


def build_philosophy(
    business_types: Optional[List[str]] = None,
    values: Optional[List[str]] = None,
    charitable_focus: Optional[List[str]] = None
) -> Dict[str, str]:
    """
    Return a tailored philosophy dictionary merging defaults with lightweight
    customizations. All inputs are optional; function is deterministic and safe
    for use in templates, README, or onboarding notes.
    """
    bp = dict(DEFAULT_PHILOSOPHY)  # copy
    if values:
        bp["values"] = ", ".join(values)
    else:
        bp["values"] = ", ".join(DEFAULT_VALUES)

    if business_types:
        bp["audience"] = " / ".join(business_types)
        bp["elevator_pitch"] = (
            f"{bp['elevator_pitch']} Focus areas: {bp['audience']}."
        )

    if charitable_focus:
        bp["charitable_focus"] = "; ".join(charitable_focus)
        bp["charitable_policy"] = (
            f"Priorities: {bp['charitable_focus']}. " + bp["charitable_policy"]
        )
    else:
        bp["charitable_focus"] = "; ".join(DEFAULT_CHARITABLE_FOCUS)

    return bp


def formatted_summary(philosophy: Optional[Dict[str, str]] = None) -> str:
    """
    Return a short human-readable summary suitable for an about page or pitch.
    """
    p = philosophy or build_philosophy()
    parts = [
        f"Vision: {p.get('vision')}",
        f"Mission: {p.get('mission')}",
        f"Values: {p.get('values')}",
        f"Commitments: {p.get('commitments')}",
        f"Charitable focus: {p.get('charitable_focus')}",
        f"Operations: {p.get('operations_overview')}",
    ]
    return "\n\n".join(parts)


if __name__ == "__main__":
    # Example usage (safe, no PII)
    custom = build_philosophy(
        business_types=["Interior home goods", "Affordable real estate", "Charitable giving"],
        values=["Affordability", "Safety", "Design with purpose"]
    )
    print(formatted_summary(custom))