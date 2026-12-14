"""
Evaluation Service and benchmark of all startegies (200 users and K = 10).
Run: python evaluation.py
"""
import argparse
import random
import statistics
import time

from shared import query, execute
from recommend import Recommendations, UserData, all_movies, build_engine


class HomeFeed(Recommendations):
    """The entire home feed as a viewer sees it (all strategies, time limit, fallback), to be
    evaluated and timed like one strategy."""

    def __init__(self, engine):
        """Input: engine (RecommendationEngine). Output: none."""
        self.engine = engine

    def recommend(self, v, k):
        """Takes the strategies and lists them in turns (1st of each, 2nd of each, etc) until k movies.
        Input: v (UserData), k (int). Output: list[int] of up to k movie ids."""
        lists = [ids for ids, _ in self.engine.feed(v, k).values()]
        return list(dict.fromkeys(m for group in zip(*lists) for m in group))[:k]

def strategies_to_evaluate(engine):
    """Everything an analyst can evaluate: each strategy, the fallback and the full home feed.
    Input: engine (RecommendationEngine). Output: dict name -> Recommendations."""
    return {**engine.strategies, "Trending (fallback)": engine.fallback,
            "Home feed (all strategies)": HomeFeed(engine)}

def test_users(n_users, seed=42):
    """Picks MovieLens users with ratings and splits their ratings by time.
    Input: n_users (int), seed (int) so every run uses the same users.
    Output: list of (UserData, set of relevant hidden movie ids)."""
    movies = all_movies()
    ids = [r[0] for r in query("""SELECT datasetUserID FROM MovieLensRatingDataset  GROUP BY datasetUserID HAVING COUNT(*) BETWEEN 20 AND 500""")]
    random.Random(seed).shuffle(ids)
    users = []
    for uid in ids[:n_users * 3]:
        rows = query("""SELECT movieLensMovieID, stars FROM MovieLensRatingDataset
                        WHERE datasetUserID = ? ORDER BY datasetTimestamp, movieLensMovieID""", (uid,))
        cut = int(len(rows) * 0.8)
        relevant = {m for m, stars in rows[cut:] if stars >= 4}
        if relevant:
            users.append((UserData([], [(movies[m], int(s)) for m, s in rows[:cut]], []), relevant))
        if len(users) == n_users:
            break
    return users

def run_evaluation(name, strategy, k=10, n_users=100, users=None):
    """Batch evaluation of one strategy where the result is saved in EvaluationReport.
    Input: name (str), strategy (Recommendations), k (int), n_users (int),
    users (output of test_users, None = pick them now).
    Output: dict with strategy, k, nUsers, precisionAtK, recallAtK, hitRate, avgLatencyMs, p95LatencyMs."""
    users = users or test_users(n_users)
    precision, recall, hit, latency = [], [], [], []
    for v, relevant in users:
        start = time.perf_counter()
        hits = len(set(strategy.recommend(v, k)[:k]) & relevant)
        latency.append((time.perf_counter() - start) * 1000)
        precision.append(hits / k)
        recall.append(hits / len(relevant))
        hit.append(hits > 0)
    report = {"strategy": name, "k": k, "nUsers": len(users),
              "precisionAtK": statistics.mean(precision), "recallAtK": statistics.mean(recall),
              "hitRate": statistics.mean(hit), "avgLatencyMs": statistics.mean(latency),
              "p95LatencyMs": sorted(latency)[int(0.95 * (len(latency) - 1))]}
    execute("""INSERT INTO EvaluationReport (strategy, k, nUsers, precisionAtK, recallAtK, hitRate, avgLatencyMs, p95LatencyMs)
               VALUES (:strategy, :k, :nUsers, :precisionAtK, :recallAtK, :hitRate, :avgLatencyMs, :p95LatencyMs)""", report)
    return report


def print_reports(reports):
    """Prints evaluation results as an aligned markdown table.
    Input: reports (list of dicts like run_evaluation's output, optionally with evaluationDate).
    Output: None."""
    print(f"| {'Date':<19} | {'Strategy':<43} | {'K':>3} | {'Users':>5} | {'Precision@K':>11} | {'Recall@K':>8} | {'Hit Rate':>8} | {'Avg ms':>7} | {'p95 ms':>7} |")
    print(f"|{'-'*21}|{'-'*45}|{'-'*5}|{'-'*7}|{'-'*13}|{'-'*10}|{'-'*10}|{'-'*9}|{'-'*9}|")
    for r in reports:
        print(
            f"| {str(r.get('evaluationDate', 'now')):<19} "
            f"| {r['strategy']:<43} "
            f"| {r['k']:>3} "
            f"| {r['nUsers']:>5} "
            f"| {r['precisionAtK']:>11.3f} "
            f"| {r['recallAtK']:>8.3f} "
            f"| {r['hitRate']:>8.3f} "
            f"| {r['avgLatencyMs']:>7.1f} "
            f"| {r['p95LatencyMs']:>7.1f} |"
        )
###
###
###def print_reports(reports):
###    """Prints evaluation results as a markdown table.
###    Input: reports (list of dicts like run_evaluation's output, optionally with evaluationDate).
###    Output: None."""
###    print("| Date | Strategy | K | Users | Precision@K | Recall@K | Hit Rate | Avg ms | p95 ms |")
###
###    for r in reports:
###        print(f"| {r.get('evaluationDate', 'now')} \t\t| {r['strategy']} \t\t| {r['k']} \t\t| {r['nUsers']} | "
###              f"{r['precisionAtK']:.3f} \t\t| {r['recallAtK']:.3f} \t\t| {r['hitRate']:.3f} \t\t| "
###              f"{r['avgLatencyMs']:.1f} \t\t| {r['p95LatencyMs']:.1f} \t\t|")

def saved_reports():
    """Reads every saved evaluation, oldest to newest.
    Input: none. Output: list of dicts (keys as in run_evaluation's output + evaluationDate)."""
    cols = ["evaluationDate", "strategy", "k", "nUsers", "precisionAtK", "recallAtK",
            "hitRate", "avgLatencyMs", "p95LatencyMs"]
    return [dict(zip(cols, row)) for row in query(f"SELECT {', '.join(cols)} FROM EvaluationReport ORDER BY reportID")]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark the recommendation strategies.")
    parser.add_argument("--users", type=int, default=200, help="number of MovieLens test users")
    parser.add_argument("--k", type=int, default=10, help="length of the recommendation list")
    args = parser.parse_args()
    engine = build_engine()
    users = test_users(args.users)
    reports = [run_evaluation(name, s, args.k, users=users) for name, s in strategies_to_evaluate(engine).items()]
    print_reports(reports)
    print(f"\nHome feed p95 load time {reports[-1]['p95LatencyMs']:.0f} ms -> requirement (< 500 ms) "
          f"{'met' if reports[-1]['p95LatencyMs'] < 500 else 'NOT met'}")
    engine.pool.shutdown(wait=False, cancel_futures=True)
