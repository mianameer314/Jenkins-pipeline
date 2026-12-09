# Assignment Submission Portal — Jenkins CI/CD Pipeline

**Course:** DevOps for Cloud Computing (CSC418) — Assignment 3  
**Institution:** COMSATS University Islamabad, Attock Campus  
**Instructor:** Mr. Babar Shazad  
**Student:** Mian Ameer Muhammad  
**Registration Number:** `FA23-BAI-021`  

---

## 1. Overview

This repository implements a Continuous Integration (CI) pipeline for the **Assignment Submission Portal** using **Jenkins Controller-Agent Architecture** inside Docker, automated testing with `pytest`, artifact archiving, and automated test report delivery to a local Flask HTTP receiver running outside Docker on port `5001`.

### Naming Convention (`fa23-bai-021`)
| Component | Configured Name |
| :--- | :--- |
| Jenkins Controller Container | `fa23-bai-021-jenkins-controller` |
| Jenkins Agent Container | `fa23-bai-021-jenkins-agent` |
| Jenkins Agent Node Name | `fa23-bai-021-linux` |
| Jenkins Agent Label | `fa23-bai-021-linux` |
| Jenkins Pipeline Job | `fa23-bai-021-assignment-pipeline` |
| Controller Volume | `fa23-bai-021-jenkins-home` |
| Agent Workspace Volume | `fa23-bai-021-agent-workspace` |
| Docker Network | `fa23-bai-021-jenkins-network` |

---

## 2. Project Structure

```text
├── docker/
│   └── agent.Dockerfile          # Custom Jenkins Agent image with Python 3, pip, venv, curl, git
├── static/                       # Portal frontend CSS & JavaScript
├── templates/                    # Portal HTML template
├── tests/
│   └── test_portal.py            # Automated tests (valid submission, missing reg no, invalid URL)
├── app.py                        # Flask Assignment Submission Portal
├── docker-compose.yml            # Multi-container Jenkins Controller + Agent setup with limits
├── Jenkinsfile                   # 7-stage Declarative Pipeline running on Agent
├── receiver.py                   # Local Flask report receiver listening on 0.0.0.0:5001
├── requirements.txt              # Python dependencies
├── run_tests_with_report.py      # Test runner generating test-report.json
└── README.md                     # Setup & execution instructions
```

---

## 3. Running the Portal & Tests Locally

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the Assignment Submission Portal
```bash
python app.py
```
Access the portal in your browser at `http://localhost:5000`.

### Run Automated Tests
```bash
pytest tests/test_portal.py -v
```

### Start the Local Flask Report Receiver (Outside Docker)
```bash
python receiver.py
```
The receiver binds to `0.0.0.0:5001` and listens for `POST /report`. Incoming reports are saved to `test-report.json` and archived in `reports/`.

---

## 4. Jenkins Controller & Agent Setup (Docker)

1. **Start the Jenkins Controller:**
   ```bash
   docker compose up -d jenkins-controller
   ```
2. **Unlock Jenkins:**
   ```bash
   docker exec fa23-bai-021-jenkins-controller cat /var/jenkins_home/secrets/initialAdminPassword
   ```
   Open `http://localhost:8080`, paste the password, install suggested plugins, and create an admin user.
3. **Configure Built-in Executors to 0:**
   Go to **Manage Jenkins** -> **Nodes** -> **Built-In Node** -> **Configure** -> Set **Number of executors** to `0` -> **Save**.
4. **Create the Agent Node:**
   Go to **Manage Jenkins** -> **Nodes** -> **New Node**:
   - **Node name:** `fa23-bai-021-linux` (Permanent Agent)
   - **Number of executors:** `2`
   - **Remote root directory:** `/home/jenkins/agent`
   - **Labels:** `fa23-bai-021-linux`
   - **Launch method:** `Launch agent by connecting it to the controller` (enable WebSocket)
   Copy the generated **Agent Secret**.
5. **Start the Jenkins Agent Container:**
   Create a `.env` file (not committed to Git) with:
   ```env
   JENKINS_AGENT_SECRET=your_copied_secret_here
   ```
   Then run:
   ```bash
   docker compose up -d jenkins-agent
   ```
6. **Create the Pipeline Job:**
   - **New Item** -> Name: `fa23-bai-021-assignment-pipeline` -> **Pipeline**.
   - Under **Build Triggers**, check **Poll SCM** (`* * * * *`).
   - Under **Pipeline**, choose **Pipeline script from SCM** -> **Git** -> Repository URL: `https://github.com/mianameer314/devops-assignment-3.git` -> Branch: `*/main` -> Script Path: `Jenkinsfile`.
