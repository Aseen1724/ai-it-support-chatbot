"""Prompt testing and evaluation harness for continuous accuracy & latency tracking."""

from __future__ import annotations

import json
import math
from pathlib import Path

from it_support_bot.agent import ITSupportAgent
from it_support_bot.config import Settings, get_settings
from it_support_bot.models import EvalCaseResult, EvalSummary, Intent


def run_evaluation(
    cases_path: Path | None = None,
    settings: Settings | None = None,
    output_path: Path | None = None,
) -> EvalSummary:
    """Execute the prompt evaluation suite and return aggregated metrics."""
    cfg = settings or get_settings()
    target_cases = cases_path or cfg.eval_cases_path
    raw_cases = json.loads(target_cases.read_text(encoding="utf-8"))

    agent = ITSupportAgent(settings=cfg)
    results: list[EvalCaseResult] = []

    for idx, case in enumerate(raw_cases):
        session_id = f"eval-{idx}"
        resp = agent.ask(case["prompt"], session_id=session_id)

        expected_intent = Intent(case["expected_intent"])
        expected_escalated = bool(case.get("expected_escalated", False))
        expected_kws = [kw.lower() for kw in case.get("expected_keywords", [])]

        answer_lower = resp.answer.lower()
        if expected_kws:
            hits = sum(1 for kw in expected_kws if kw in answer_lower)
            kw_recall = round(hits / len(expected_kws), 3)
        else:
            kw_recall = 1.0

        results.append(
            EvalCaseResult(
                case_id=case["case_id"],
                prompt=case["prompt"],
                expected_intent=expected_intent,
                predicted_intent=resp.intent,
                intent_correct=resp.intent == expected_intent,
                expected_escalated=expected_escalated,
                predicted_escalated=resp.escalated,
                escalation_correct=resp.escalated == expected_escalated,
                keyword_recall=kw_recall,
                latency_ms=resp.latency_ms,
            )
        )

    total = len(results)
    latencies = sorted(r.latency_ms for r in results)
    p95_idx = max(0, math.ceil(0.95 * total) - 1) if total else 0

    summary = EvalSummary(
        total_cases=total,
        intent_accuracy=round(sum(r.intent_correct for r in results) / total, 4) if total else 0.0,
        escalation_accuracy=(
            round(sum(r.escalation_correct for r in results) / total, 4) if total else 0.0
        ),
        avg_keyword_recall=(
            round(sum(r.keyword_recall for r in results) / total, 4) if total else 0.0
        ),
        avg_latency_ms=round(sum(latencies) / total, 2) if total else 0.0,
        p95_latency_ms=latencies[p95_idx] if latencies else 0.0,
        provider=cfg.llm_provider,
        results=results,
    )

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(summary.model_dump_json(indent=2), encoding="utf-8")

    return summary
