#!/usr/bin/env python3
"""
Artificial implementation of standard and paired bootstrap resampling for machine translation.

Adapted from "Statistical Significance Tests for Machine Translation Evaluation"
"""

import random
import matplotlib.pyplot as plt


def compute_standard_bootstrap_resampling(n_samples: int, n_resamples: int):
    """
    Compute the standard bootstrap resampling algorithm for a BLEU score.

    Given a test result of m BLEU, we want to compute, with a confidence q (or 
    p-value = 1 - q), that the true score lies in an interval [m - d, m + d].

    This is a partial implementation and includes 'TODO' in areas where code
    needs to be modified or added.

    Parameters:
    ------------------
    n_samples (int):
        The number of random samples from the test set.
    n_resamples (int):
        The number of resamples based on each random sample (mini testset).

    Returns:
        means
        confidence_intervals
        probability coverage
    """
    confidence_intervals = []
    means = []
    # Round gives more stable results per bankers convergence versus int()
    d = round(n_resamples * 0.05 / 2)

    # True score on entire (preferrably large) dataset
    true_score, _ = generate_random_samples(size=1, compare=False)

    # Algorithm
    for _ in range(n_samples):
        # TODO: Gather indices from population test split

        scores = []
        for _ in range(n_resamples):
            # Simulate artificial BLEU scores
            sample, _ = generate_random_samples(size=1)

            # TODO: Resample based on mini testset
            scores.append(sample[0])

        # Sort to eliminate top and bottom BLEU scores (a.k.a. outliers)
        scores.sort()
        mean = sum(scores) / len(scores)

        confidence_intervals.append((scores[d], scores[n_resamples-d-1]))
        means.append((mean))

    # Check if near-true test score lies within the estimated confidence intervals
    within = []
    for ci_i in confidence_intervals:
        lo, hi = ci_i
        correct = 1 if lo <= true_score[0] <= hi else 0
        within.append(correct)

    coverage_probability = sum(within) / len(within)
    print(f"Coverage probability of test score: {coverage_probability * 100}%")

    return means, confidence_intervals, coverage_probability

def plot_bootstrap_sample(means: list[float], conf_int: list[tuple[float]]):
    # Annotate each sample
    x = list(range(1, len(means)+1))

    # Transpose and subtract the confidence intervals and the mean
    yerr = [
        [mean - lower for mean, (lower, _) in zip(means, conf_int)],
        [upper - mean for mean, (_, upper) in zip(means, conf_int)]
    ]

    ebc = plt.errorbar(
        x, means,
        yerr=yerr,
        fmt='_',
        linestyle='none',
        capsize=3,
        color='grey')

    ebc[-1][0].set_linestyle('--')
    ebc[-1][0].set_linewidth(1.0)

    plt.xlabel("sample")
    plt.ylabel("95% range for %BLEU")

    segments = ebc[-1][0].get_segments()
    xmin = segments[0][0][0]
    xmax = segments[-1][0][0]

    # Plot the 'true score' (or in this situation, the mean)
    plt.hlines(y=0.5, xmin=xmin, xmax=xmax, linestyle='-', color='grey')
    plt.show()


def compute_paired_bootstrap_resampling(n_samples: int):
    """
    Compute the paired bootstrap resampling algorithm for competing BLEU scores.

    Given a small collection of n translated sentences, we repeatedly (n_samples)
    create new artificial testsets by drawing sentences with replacement from the 
    collection (evaluation set).

    For each set, we compute the evaluation metric score for both systems. We treat
    which systems performs better. The percentage one system outperforms the other
    system is then concluded to better with xx% statistical significance.

    This is a partial implementation and includes 'TODO' in areas where code
    needs to be modified or added.

    Parameters:
    ------------------
    n_samples (int):
        The number of random samples from the test set.

    Returns:
        a_score
        b_score
        win_rate
    """
    a_score = []
    b_score = []
    wins = [0, 0, 0]

    # Algorithm
    for _ in range(n_samples):
        # TODO: Gather indices of size n (with replacement) across n_samples (repeats)

        # Simulate artificial BLEU scores for comparision
        a, b = generate_random_samples(size=1)

        if a > b:
            wins[0] += 1
        elif a < b:
            wins[1] += 1
        else:
            wins[2] += 1
        a_score.append(a[0])
        b_score.append(b[0])

    win_rate = [x/sum(wins) for x in wins]
    print(f"Win ratio: a={win_rate[0]}, b={win_rate[1]}, tie={win_rate[2]}")
    if win_rate[0] > win_rate[1]:
        print(f"System A outperforms System B with {win_rate[0]}% statistical significance.")
    elif win_rate[0] < win_rate[1]:
        print(f"System B outperforms System A with {[win_rate[1]]}% statistical significance.")

    # Compute mean
    a_mean = sum(a_score) / len(a_score)
    b_mean = sum(b_score) / len(b_score)

    # Sort scores for 95% percentile
    a_sort = sorted(a_score)
    b_sort = sorted(b_score)

    # Better to round b/c bankers convergence — check how int works but more stable!
    d = round(n_samples * 0.05 / 2)

    print(f"sys_a: {a_mean}, 95% confidence interval: [{a_sort[d]}, {a_sort[n_samples-d-1]}]")
    print(f"sys_a: {b_mean}, 95% confidence interval: [{b_sort[d]}, {b_sort[n_samples-d-1]}]")

    return a_score, b_score, win_rate

def plot_paired_bootstrap_sample(a_score: list[float], b_score: list[float],
                                win_rate: list[float]):
    statistical_significance = max(win_rate)

    wins_x, wins_y = [], []
    losses_x, losses_y = [], []
    ties_x, ties_y = [], []

    for i, (a, b) in enumerate(zip(a_score, b_score)):
        if a > b:
            wins_x.append(i)
            wins_y.append(a)
        elif a < b:
            losses_x.append(i)
            losses_y.append(b)
        else:
            ties_x.append(i)
            ties_y.append(a)

    plt.scatter(wins_x, wins_y, color='blue', marker='+')
    plt.scatter(losses_x, losses_y, color='red', marker='x')
    plt.scatter(ties_x, ties_y, color='black', marker='_')

    plt.axhline(y=statistical_significance, linestyle='-', color='grey')
    plt.xlabel("samples")
    plt.ylabel("statistical significance")
    plt.show()


def generate_random_samples(size: int, compare: bool =True) -> tuple[list[float], list[float]]:
    baseline = [random.uniform(0, 1) for _ in range(size)]
    experiment = []

    if compare:
        experiment = [random.uniform(0,1) for _ in range(size)]

    return baseline, experiment


if __name__ == '__main__':
    averages, intervals, coverage = compute_standard_bootstrap_resampling(
        n_samples=100, n_resamples=1_000
    )
    plot_bootstrap_sample(averages, intervals)
    print()
    sys_a, sys_b, ratios = compute_paired_bootstrap_resampling(n_samples=100)
    plot_paired_bootstrap_sample(sys_a, sys_b, ratios)
