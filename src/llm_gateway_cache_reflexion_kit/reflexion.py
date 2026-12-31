"""Bounded 5-dimension Reflexion loop (generate -> critique -> revise)."""

from __future__ import annotations

from typing import Callable

from .schemas import ReflexionDimensionScore, ReflexionResult, ReflexionRound

FIVE_DIMENSIONS = ("grounding", "completeness", "clarity", "policy_safety", "conciseness")

GeneratorFn = Callable[[str, int, tuple[ReflexionDimensionScore, ...] | None], str]
CriticFn = Callable[[str, str], tuple[ReflexionDimensionScore, ...]]


class BoundedReflexionEngine:
    """Iteratively critiques and revises drafts across 5 explicit quality dimensions."""

    def __init__(self, target_score: float = 0.85, max_iterations: int = 3) -> None:
        if not (0.0 < target_score <= 1.0):
            raise ValueError("target_score must be in (0.0, 1.0]")
        if max_iterations < 1:
            raise ValueError("max_iterations must be >= 1")
        self.target_score = target_score
        self.max_iterations = max_iterations

    def run(self, task_prompt: str, generator: GeneratorFn, critic: CriticFn) -> ReflexionResult:
        rounds: list[ReflexionRound] = []
        last_scores: tuple[ReflexionDimensionScore, ...] | None = None
        final_draft = ""
        converged = False

        for iteration in range(1, self.max_iterations + 1):
            draft = generator(task_prompt, iteration, last_scores)
            scores = critic(task_prompt, draft)
            if len(scores) != 5:
                raise ValueError(f"Critic must return exactly 5 dimension scores (got {len(scores)})")
            agg = round(sum(s.score for s in scores) / len(scores), 4)
            passed = agg >= self.target_score
            rounds.append(
                ReflexionRound(
                    iteration=iteration,
                    draft=draft,
                    dimension_scores=scores,
                    aggregate_score=agg,
                    passed=passed,
                )
            )
            final_draft = draft
            last_scores = scores
            if passed:
                converged = True
                break

        return ReflexionResult(
            final_output=final_draft,
            rounds=tuple(rounds),
            initial_score=rounds[0].aggregate_score,
            final_score=rounds[-1].aggregate_score,
            converged=converged,
        )
