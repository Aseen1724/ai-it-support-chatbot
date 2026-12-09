"""Unit tests for intent and urgency classification."""

from it_support_bot.classifier import IntentClassifier
from it_support_bot.models import Intent


def test_classifies_vpn_issue() -> None:
    clf = IntentClassifier()
    res = clf.classify("My Cisco AnyConnect VPN is stuck with Error 412")
    assert res.intent == Intent.VPN
    assert res.confidence >= 0.6
    assert not res.urgent


def test_classifies_password_lockout() -> None:
    clf = IntentClassifier()
    res = clf.classify("My account is locked out after failed password attempts")
    assert res.intent == Intent.PASSWORD_RESET
    assert res.confidence >= 0.6


def test_detects_urgency_on_stolen_laptop() -> None:
    clf = IntentClassifier()
    res = clf.classify("Urgent: my corporate MacBook laptop was stolen!")
    assert res.intent == Intent.HARDWARE
    assert res.urgent is True


def test_unknown_query_returns_low_confidence() -> None:
    clf = IntentClassifier()
    res = clf.classify("Can we order pizza for Friday lunch?")
    assert res.intent == Intent.UNKNOWN
    assert res.confidence < 0.45
