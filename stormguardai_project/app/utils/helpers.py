from datetime import datetime

def iso_now():
    return datetime.utcnow().isoformat()

def risk_to_badge(level: str) -> str:
    return {
        "Low": "success",
        "Medium": "warning",
        "High": "danger",
    }.get(level, "secondary")
