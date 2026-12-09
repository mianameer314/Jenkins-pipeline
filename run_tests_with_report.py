"""
Automated Test Runner & Structured JSON Report Generator
COMSATS University Islamabad, Attock Campus
DevOps for Cloud Computing (CSC418) - Assignment 3 (Jenkins CI)

Executes the automated test suite, collects Jenkins build & Git metadata,
writes 'test-report.json' with actual pass/fail counts and failure messages,
and optionally posts the report to the local Flask receiver.
"""

import argparse
import datetime
import json
import os
import sys
import time
import unittest
import urllib.request


class StructuredTestResult(unittest.TestResult):
    """Collects per-test results and failure messages."""

    def __init__(self):
        super().__init__()
        self.recorded_tests = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.recorded_tests.append({
            "name": test._testMethodName,
            "class": test.__class__.__name__,
            "result": "PASSED",
            "failure_message": None
        })

    def addFailure(self, test, err):
        super().addFailure(test, err)
        exc_type, exc_val, _ = err
        msg = f"{exc_type.__name__}: {str(exc_val)}"
        self.recorded_tests.append({
            "name": test._testMethodName,
            "class": test.__class__.__name__,
            "result": "FAILED",
            "failure_message": msg.strip()
        })

    def addError(self, test, err):
        super().addError(test, err)
        exc_type, exc_val, _ = err
        msg = f"{exc_type.__name__}: {str(exc_val)}"
        self.recorded_tests.append({
            "name": test._testMethodName,
            "class": test.__class__.__name__,
            "result": "ERROR",
            "failure_message": msg.strip()
        })


def run_and_report(strict_exit: bool = True):
    print("=" * 65)
    print("Executing Automated Test Suite & Generating JSON Report...")
    print("=" * 65)

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir="tests", pattern="test_*.py")

    collector = StructuredTestResult()
    start_time = time.time()
    suite.run(collector)
    elapsed_time = round(time.time() - start_time, 3)

    total_tests = collector.testsRun
    failed_count = len(collector.failures) + len(collector.errors)
    passed_count = total_tests - failed_count
    overall_status = "PASSED" if failed_count == 0 else "FAILED"

    # Jenkins & Git environment metadata
    job_name = os.getenv("JOB_NAME", "fa23-bai-021-assignment-pipeline")
    repo_url = os.getenv("GIT_URL", os.getenv("GITHUB_REPOSITORY", "fa23-bai-021/devops-assignment-3"))
    branch_name = os.getenv("GIT_BRANCH", os.getenv("GITHUB_REF_NAME", "main"))
    commit_sha = os.getenv("GIT_COMMIT", os.getenv("GITHUB_SHA", "local-dev-commit"))
    build_number = os.getenv("BUILD_NUMBER", os.getenv("GITHUB_RUN_ID", "local-run"))
    agent_name = os.getenv("NODE_NAME", "fa23-bai-021-linux")
    execution_time = datetime.datetime.now(datetime.timezone.utc).isoformat()

    report_data = {
        "student_reg": "FA23-BAI-021",
        "job_name": job_name,
        "repository": repo_url,
        "branch": branch_name,
        "commit_sha": commit_sha,
        "build_number": str(build_number),
        "agent_name": agent_name,
        "execution_timestamp": execution_time,
        "elapsed_seconds": elapsed_time,
        "overall_status": overall_status,
        "summary": {
            "total": total_tests,
            "passed": passed_count,
            "failed": failed_count
        },
        "tests": collector.recorded_tests
    }

    report_path = "test-report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4)

    print(f"\n[+] Test Report saved to: {report_path}")
    print(f"    Status: {overall_status} | Total: {total_tests} | Passed: {passed_count} | Failed: {failed_count}")

    receiver_url = os.getenv("RECEIVER_URL", "").strip()
    if receiver_url:
        print(f"\n[*] Dispatching test report to receiver: {receiver_url}")
        try:
            payload_bytes = json.dumps(report_data).encode("utf-8")
            req = urllib.request.Request(
                receiver_url,
                data=payload_bytes,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "Jenkins-Agent-CI"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                print(f"[+] Successfully delivered report! Receiver response HTTP {resp.status}")
        except Exception as exc:
            print(f"[!] Warning: Could not deliver report to receiver: {exc}")

    print("=" * 65)

    if strict_exit:
        sys.exit(0 if overall_status == "PASSED" else 1)
    sys.exit(0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run tests and generate test-report.json")
    parser.add_argument(
        "--always-save",
        action="store_true",
        help="Always exit 0 after generating test-report.json (useful when Jenkins Test stage already recorded failure)."
    )
    args = parser.parse_args()
    run_and_report(strict_exit=not args.always_save)
