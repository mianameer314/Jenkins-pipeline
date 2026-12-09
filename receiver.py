"""
Local Flask Report Receiver
COMSATS University Islamabad, Attock Campus
DevOps for Cloud Computing (CSC418) - Assignment 3

Listens on 0.0.0.0:5001 outside Docker for incoming test reports from the Jenkins Agent,
saves the payload to 'test-report.json', archives a copy in 'reports/', and logs the summary.
"""

from flask import Flask, request, jsonify
import datetime
import json
import os
import sys

app = Flask(__name__)


@app.route("/", methods=["GET"])
@app.route("/status", methods=["GET"])
@app.route("/report", methods=["GET"])
def status():
    """Health/status endpoint to verify the receiver is online."""
    return jsonify({
        "receiver": "DevOps Assignment 3 Flask Report Receiver",
        "student_reg": "FA23-BAI-021",
        "status": "online",
        "ready": True,
        "listening_for": "POST /report"
    }), 200


@app.route("/report", methods=["POST"])
def receive_report():
    """Receive JSON test report from Jenkins Agent and save locally."""
    report_data = request.get_json(silent=True)
    if not report_data:
        return jsonify({"status": "error", "message": "Empty or invalid JSON payload"}), 400

    output_file = "test-report.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4)

    archive_dir = "reports"
    os.makedirs(archive_dir, exist_ok=True)
    timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_file = os.path.join(archive_dir, f"test-report_{timestamp_str}.json")
    with open(archive_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4)

    overall_status = report_data.get("overall_status", "UNKNOWN")
    summary = report_data.get("summary", {})
    total = summary.get("total", 0)
    passed = summary.get("passed", 0)
    failed = summary.get("failed", 0)

    print("\n" + "=" * 70)
    print(f"[RECEIVER] New Test Report Received at: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print(f" Job / Repo   : {report_data.get('job_name', report_data.get('repository', 'Unknown'))}")
    print(f" Branch       : {report_data.get('branch', 'Unknown')}")
    print(f" Commit SHA   : {report_data.get('commit_sha', 'Unknown')}")
    print(f" Build Number : {report_data.get('build_number', report_data.get('run_id', 'Unknown'))}")
    print(f" Jenkins Agent: {report_data.get('agent_name', 'Unknown')}")
    print(f" Status       : >>> {overall_status} <<< (Total: {total}, Passed: {passed}, Failed: {failed})")
    print("-" * 70)
    print(" Individual Test Results:")
    for t in report_data.get("tests", []):
        t_name = t.get("name")
        t_res = t.get("result")
        fail_msg = t.get("failure_message")
        bullet = "[OK]" if t_res == "PASSED" else "[FAIL]"
        print(f"   {bullet} {t_name:<45} : {t_res}")
        if fail_msg:
            print(f"        -> Reason: {fail_msg}")
    print("-" * 70)
    print(f" Saved to file : {os.path.abspath(output_file)}")
    print(f" Archived to   : {os.path.abspath(archive_file)}")
    print("=" * 70 + "\n")

    return jsonify({
        "status": "success",
        "message": "Report received and saved as test-report.json",
        "saved_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }), 200


if __name__ == "__main__":
    port = 5001
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass

    print("=" * 70)
    print("[*] DevOps Assignment 3 Flask Report Receiver Starting...")
    print(f"[*] Binding to : 0.0.0.0:{port}")
    print(f"[*] Endpoint   : http://localhost:{port}/report")
    print(f"[*] Docker URL : http://host.docker.internal:{port}/report")
    print("=" * 70)
    app.run(host="0.0.0.0", port=port, debug=False)
