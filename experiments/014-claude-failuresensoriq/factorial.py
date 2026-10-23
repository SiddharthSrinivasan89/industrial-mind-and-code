"""Pure descriptive calculations from the reviewed analysis; no model calls."""
from collections import Counter
import itertools
FACTORS = ("asset", "polarity", "option_count")
MODELS = ("claude-sonnet-5-5", "claude-opus-5-5")

def summarize(rows):
    n = len(rows)
    result = {'questions': n, 'responses': 2 * n, 'empty': n == 0, 'small_cell_lt10': 0 < n < 10}
    for outcome, suffix in [('strict_correct', 'correct'), ('format_valid', 'valid')]:
        s = sum(r['sonnet_' + suffix] for r in rows)
        o = sum(r['opus_' + suffix] for r in rows)
        paired = Counter()
        for r in rows:
            sv, ov = r['sonnet_' + suffix], r['opus_' + suffix]
            paired['both' if sv and ov else 'sonnet_only' if sv else 'opus_only' if ov else 'neither'] += 1
        result[outcome] = {'sonnet_count': s, 'opus_count': o,
                          'sonnet_rate': s / n if n else None, 'opus_rate': o / n if n else None,
                          'opus_minus_sonnet_pp': 100 * (o - s) / n if n else None,
                          'paired_counts': {k: paired[k] for k in ['both', 'sonnet_only', 'opus_only', 'neither']}}
    for short in ['sonnet', 'opus']:
        result[short + '_valid_wrong'] = sum(r[short + '_valid_wrong'] for r in rows)
        result[short + '_invalid_format'] = sum(r[short + '_invalid_format'] for r in rows)
    return result


def breakdown(pairs, factors, levels):
    table = []
    for values in itertools.product(*(levels[f] for f in factors)):
        cell = dict(zip(factors, values))
        rows = [r for r in pairs if all(r[f] == value for f, value in cell.items())]
        table.append(dict(cell, **summarize(rows)))
    return table


def contrasts(marginals):
    out = []
    for factor, rows in marginals.items():
        for first, second in itertools.combinations(rows, 2):
            for response in ['strict_correct', 'format_valid']:
                gap1 = first[response]['opus_minus_sonnet_pp']
                gap2 = second[response]['opus_minus_sonnet_pp']
                out.append({'factor': factor, 'response': response,
                            'level_a': first[factor], 'level_b': second[factor],
                            'n_a': first['questions'], 'n_b': second['questions'],
                            'gap_a_pp': gap1, 'gap_b_pp': gap2,
                            'gap_a_minus_gap_b_pp': gap1 - gap2 if gap1 is not None and gap2 is not None else None,
                            'small_cell_lt10': first['small_cell_lt10'] or second['small_cell_lt10']})
    return out


def analyze(pairs):
    levels = {f: sorted({r[f] for r in pairs}) for f in FACTORS}
    marginal = {f: breakdown(pairs, (f,), levels) for f in FACTORS}
    tables = {}
    for length in [2, 3]:
        for factors in itertools.combinations(FACTORS, length):
            tables['__'.join(factors)] = breakdown(pairs, factors, levels)
    grid = tables['asset__polarity__option_count']
    populated = [r for r in grid if not r['empty']]
    result = {'analysis_type': 'POST_HOC_DESCRIPTIVE_FACTORIAL_BREAKDOWN',
              'source_result_sha256': '12369da8394a97dc5bd04182f4af9188dfd98c092fbc99ec11df5bf837d866de',
              'model_order': list(MODELS), 'question_factors': levels,
              'overall': summarize(pairs), 'marginals': marginal, 'cross_classifications': tables,
              'model_factor_pairwise_interaction_contrasts': contrasts(marginal),
              'coverage': {'possible_question_factor_cells': len(grid), 'populated_question_factor_cells': len(populated),
                           'empty_question_factor_cells': len(grid) - len(populated),
                           'possible_model_expanded_cells': 2 * len(grid),
                           'populated_model_expanded_cells': 2 * len(populated),
                           'populated_cells_lt10_questions': sum(r['small_cell_lt10'] for r in populated),
                           'min_populated_cell_n': min(r['questions'] for r in populated),
                           'max_populated_cell_n': max(r['questions'] for r in populated)},
              'inference': 'No ANOVA, p-values, confidence intervals, regression extrapolation or causal effects.',
              'incremental_platform_inference_cost_usd': 0}
    for rows in marginal.values():
        assert sum(r['questions'] for r in rows) == len(pairs)
        for outcome in ['strict_correct', 'format_valid']:
            for short in ['sonnet', 'opus']:
                assert sum(r[outcome][short + '_count'] for r in rows) == result['overall'][outcome][short + '_count']
    for rows in tables.values():
        assert sum(r['questions'] for r in rows) == len(pairs)
    return result

