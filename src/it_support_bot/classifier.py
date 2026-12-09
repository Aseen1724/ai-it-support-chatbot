"""Intent and urgency classification for incoming IT support queries."""

from __future__ import annotations

import re

from it_support_bot.models import ClassificationResult, Intent

_INTENT_KEYWORDS: dict[Intent, dict[str, float]] = {
    Intent.VPN: {
        "vpn": 2.5,
        "anyconnect": 2.5,
        "globalprotect": 2.5,
        "tunnel": 2.0,
        "gateway": 1.8,
        "error 412": 2.5,
        "remote access": 1.8,
        "saml": 1.2,
        "okta push": 1.5,
    },
    Intent.PASSWORD_RESET: {
        "password": 2.5,
        "reset": 1.8,
        "locked out": 2.8,
        "lockout": 2.8,
        "account locked": 2.8,
        "forgot": 1.5,
        "expired": 1.5,
        "sspr": 2.5,
        "mfa": 1.3,
        "yubikey": 1.5,
    },
    Intent.ACCESS_REQUEST: {
        "access": 2.2,
        "permission": 2.2,
        "permissions": 2.2,
        "403": 2.2,
        "forbidden": 2.0,
        "github": 1.6,
        "aws": 1.6,
        "gcp": 1.6,
        "jira": 1.5,
        "snowflake": 1.8,
        "shared drive": 2.0,
        "role": 1.2,
        "rbac": 2.0,
    },
    Intent.SOFTWARE_PROVISIONING: {
        "install": 2.0,
        "software": 2.2,
        "license": 2.5,
        "company portal": 2.5,
        "self service": 2.2,
        "jamf": 2.0,
        "vs code": 1.8,
        "docker": 1.8,
        "jetbrains": 2.0,
        "figma": 2.0,
        "adobe": 2.0,
        "slack": 1.5,
        "zoom": 1.5,
    },
    Intent.NETWORK_WIFI: {
        "wifi": 2.6,
        "wi-fi": 2.6,
        "ssid": 2.4,
        "corp-secure": 2.6,
        "ethernet": 2.2,
        "dhcp": 2.2,
        "internet": 1.4,
        "network": 1.8,
        "packet loss": 2.2,
        "dns": 1.5,
        "169.254": 2.5,
    },
    Intent.HARDWARE: {
        "laptop": 2.2,
        "macbook": 2.4,
        "thinkpad": 2.4,
        "monitor": 2.2,
        "dock": 2.2,
        "docking": 2.2,
        "battery": 2.2,
        "charger": 2.2,
        "overheating": 2.4,
        "stolen": 2.8,
        "lost": 2.0,
        "cracked": 2.4,
        "spill": 2.5,
        "power on": 2.2,
    },
}

_URGENCY_PATTERNS = (
    r"\burgent\b",
    r"\bp1\b",
    r"\boutage\b",
    r"\bproduction\s+(down|incident|outage)\b",
    r"\bstolen\b",
    r"\blost\s+(my\s+)?laptop\b",
    r"\bsecurity\s+breach\b",
    r"\bswollen\s+battery\b",
    r"\bcertificate\s+revoked\b",
)


class IntentClassifier:
    """Deterministic weighted-keyword intent and urgency classifier."""

    def classify(self, query: str) -> ClassificationResult:
        """Classify a user query into an IT support intent with confidence."""
        lowered = query.lower().strip()
        if not lowered:
            return ClassificationResult(intent=Intent.UNKNOWN, confidence=0.0)

        scores: dict[Intent, float] = {}
        signals: dict[Intent, list[str]] = {}

        for intent, kw_weights in _INTENT_KEYWORDS.items():
            total = 0.0
            matched: list[str] = []
            for kw, weight in kw_weights.items():
                if re.search(rf"\b{re.escape(kw)}\b", lowered):
                    total += weight
                    matched.append(kw)
            if total > 0:
                scores[intent] = total
                signals[intent] = matched

        urgent = any(re.search(pat, lowered) for pat in _URGENCY_PATTERNS)

        if not scores:
            return ClassificationResult(
                intent=Intent.UNKNOWN,
                confidence=0.2,
                matched_signals=[],
                urgent=urgent,
            )

        best_intent = max(scores, key=lambda k: scores[k])
        best_score = scores[best_intent]
        total_score = sum(scores.values())

        # Combine dominance ratio with absolute match strength for calibrated confidence
        dominance = best_score / total_score if total_score > 0 else 0.0
        strength = min(1.0, best_score / 4.0)
        confidence = round(min(0.99, 0.45 * dominance + 0.55 * strength), 3)

        return ClassificationResult(
            intent=best_intent,
            confidence=confidence,
            matched_signals=signals[best_intent],
            urgent=urgent,
        )
