"""Extraction metrics with explicit failures, finite denominators and no fuzzy oracle."""

import math
import statistics

from benchmarks.extraction.corpus import Fact


def score_case(case, predictions, *, valid_output):
    """Match distinct predictions to declared facts; failed empty outputs never pass."""
    keys = {Fact(**{key: fact[key] for key in ('subject', 'predicate', 'object')}).key()
            for fact in predictions}
    matched = [bool(label.keys() & keys) for label in case.required]
    matching_keys = set().union(*(label.keys() for label in case.required))
    # Multiple equivalent predictions for one gold slot do not increase true positives.
    tp = sum(matched) if valid_output else 0
    fp = len(keys - matching_keys) if valid_output else 0
    redundant = max(0, len(keys & matching_keys) - tp) if valid_output else 0
    fp += redundant
    forbidden = sum(bool(label.keys() & keys) for label in case.forbidden) if valid_output else 0
    return dict(
        true_positive=tp, false_positive=fp, false_negative=len(case.required) - tp,
        required=len(case.required), predicted=len(keys) if valid_output else 0,
        forbidden_candidates=forbidden,
        exact=valid_output and tp == len(case.required) and fp == 0,
        all_required=valid_output and bool(case.required) and tp == len(case.required),
        negative_correct=valid_output and not case.required and not keys,
    )


def ratio(numerator, denominator):
    """Use null for an undefined ratio rather than claiming zero or perfect accuracy."""
    return None if denominator == 0 else numerator / denominator


def percentile(values, fraction):
    """Nearest-rank percentile; include every completed case, including extraction failures."""
    return None if not values else sorted(values)[max(0, math.ceil(len(values) * fraction) - 1)]


def complete_sum(values):
    """Unknown counters propagate to totals; never total only the successful subset."""
    return None if not values or any(value is None for value in values) else sum(values)


def summarize(rows, *, document_track=False):
    """Describe extraction fidelity and coordinator costs without claiming downstream accuracy."""
    count = len(rows)
    if not count:
        raise ValueError('cannot summarize an empty run')
    scores = [row['score'] for row in rows]
    tp = sum(score['true_positive'] for score in scores)
    fp = sum(score['false_positive'] for score in scores)
    fn = sum(score['false_negative'] for score in scores)
    positive = [score for score in scores if score['required']]
    negative = [score for score in scores if not score['required']]
    latencies = [row['wall_ms'] for row in rows]
    known_rss = [row['coordinator_rss_bytes'] for row in rows if row['coordinator_rss_bytes'] is not None]
    return dict(
        cases=count, valid_outputs=sum(row['status'] == 'valid' for row in rows),
        failed_outputs=sum(row['status'] != 'valid' for row in rows),
        true_positive=tp, false_positive=fp, false_negative=fn,
        precision=ratio(tp, tp + fp), recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn),
        exact_case_accuracy=ratio(sum(score['exact'] for score in scores), count),
        required_fact_coverage=ratio(tp, sum(score['required'] for score in scores)),
        complete_required_cases=ratio(sum(score['all_required'] for score in positive), len(positive)),
        negative_case_accuracy=ratio(sum(score['negative_correct'] for score in negative), len(negative)),
        forbidden_candidates=sum(score['forbidden_candidates'] for score in scores),
        retries=sum(max(0, len(row['attempts']) - 1) for row in rows),
        prompt_tokens=complete_sum([row['prompt_tokens'] for row in rows]),
        generated_tokens=complete_sum([row['generated_tokens'] for row in rows]),
        prompt_counter_coverage=sum(row['prompt_tokens'] is not None for row in rows),
        generated_counter_coverage=sum(row['generated_tokens'] is not None for row in rows),
        mean_wall_ms=statistics.mean(latencies), median_wall_ms=statistics.median(latencies),
        p95_wall_ms=percentile(latencies, .95),
        # The first call is not automatically a cold start; model residency is unknown.
        first_request_wall_ms=latencies[0],
        subsequent_median_wall_ms=statistics.median(latencies[1:]) if len(latencies) > 1 else None,
        sampled_coordinator_rss_max_bytes=max(known_rss) if len(known_rss) == count else None,
        worker_inference_ram_bytes=None,
        note='Extraction only; no admission, graph retention, retrieval or answer accuracy measured. '
             'RSS is sampled coordinator Python only, not peak worker/model RAM. ' +
             ('Cases are correlated excerpts from public documents, not independent workload replications. '
              'Strict label matches are not a semantic completeness or current-law determination.'
              if document_track else
              'Cases are synthetic template instances, not independent workload replications.'),
    )
