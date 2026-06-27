"""Script to run the 20-query evaluation headlessly and save results."""

from src.utils import initialize_system
from tests.evaluation import EvaluationFramework
from pathlib import Path
import json


def main():
    agent = initialize_system()
    evaluator = EvaluationFramework(agent)
    print("Running full evaluation (20 queries)...")
    results = evaluator.run_full_evaluation()
    out = Path('data/evaluation_results.json')
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {out}")


if __name__ == '__main__':
    main()
