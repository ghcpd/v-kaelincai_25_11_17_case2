import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(REPO_ROOT))

from test_runner_shared import run_test_suite  # isort: skip


def main() -> bool:
    base_dir = Path(__file__).resolve().parents[1]
    results_file = base_dir / "results" / "results_post.json"
    log_file = base_dir / "logs" / "log_post.txt"
    return run_test_suite(
        project_key="enhanced",
        handler_module_path="Project_B_EnhancedInstallations.handler",
        results_path=results_file,
        log_path=log_file,
    )


if __name__ == "__main__":
    success = main()
    if not success:
        raise SystemExit(1)
