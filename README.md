# CaseFlow: Broken Trust

## Overview

CaseFlow: Broken Trust is an intentionally vulnerable, web-based Capture The Flag (CTF) challenge built with Python, Flask, and SQLite.

The challenge focuses on trust-boundary failures, authorization weaknesses, and business-logic flaws across a multi-stage web exploitation path.

## Learning Objectives

- Understand inconsistent JSON parsing and validation.
- Investigate review-token scope and authorization checks.
- Analyze weaknesses in privileged approval workflows.
- Practice identifying and documenting broken access control.
- Understand how multiple logic flaws can combine into an exploitation chain.

## Technology Stack

- Ubuntu Server 24.04 LTS
- Python 3
- Flask
- SQLite
- HTML and Jinja2
- Git

## Project Structure

```text
CaseFlow/
├── app/
│   ├── templates/
│   ├── __init__.py
│   ├── database.py
│   ├── manifest.py
│   ├── users.py
│   └── workflow.py
├── data/
├── instance/
├── scripts/
│   ├── setup_challenge.py
│   └── reset_challenge.py
├── tests/
├── requirements.txt
├── run.py
└── README.md
```

Local database files, secret keys, and virtual-environment files should not be committed to version control.

## Requirements

- Ubuntu Server 24.04 LTS or a compatible Linux environment
- Python 3 and `venv`
- Git
- A terminal and web browser

## Installation

Clone or copy the project into the target Ubuntu environment, then enter its directory.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Initial Setup

Run the setup script:

```bash
PYTHONPATH=. python scripts/setup_challenge.py
```

Follow the prompts to configure the analyst username and password. Use a unique password and keep it secure.

The script initializes the application database and creates the analyst account. The application secret key is stored locally and should not be shared or committed to Git.

## Start the Application

Run:

```bash
python run.py
```

By default, the Flask application listens on port 5000.

Open the application in a browser using the target VM's IP address:

```text
http://<TARGET_VM_IP>:5000
```

Replace `<TARGET_VM_IP>` with the actual IP address assigned to the Ubuntu VM.

Stop the development server with `Ctrl+C`.

## Reset the Challenge

Run:

```bash
PYTHONPATH=. python scripts/reset_challenge.py
```

The reset script restores the configured challenge analyst's role, clears review tokens, and removes the known development admin account if present.

Back up any data you need before resetting.

## Run the Tests

Use a separate temporary database so automated tests do not modify the main challenge database:

```bash
CASEFLOW_DB_PATH=/tmp/caseflow-test.db PYTHONPATH=. \
python -m unittest discover -s tests -v
```

The test suite covers authentication, role-based access, manifest validation, review-token handling, and the approval workflow.

To rerun tests from a clean temporary database, remove that test database first:

```bash
rm -f /tmp/caseflow-test.db
```

Then run the test command again.

## Security Notice

This application is intentionally vulnerable and is intended only for authorized security training, controlled CTF environments, and assessment.

Do not expose it to the public internet or deploy it with real user data. Run it in an isolated lab environment.

## Author and Assessment Notes

This project is developed as an original web security challenge. Document the verified setup procedure, test results, and challenge behavior as part of the assessment deliverables.
