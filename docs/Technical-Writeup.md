# CaseFlow: Broken Trust
## Technical Challenge Write-up

**Challenge type:** Web Application Security  
**Platform:** Ubuntu Server 24.04 LTS  
**Technology:** Python, Flask, SQLite, HTML/Jinja2

---

## 1. Overview

CaseFlow: Broken Trust is an intentionally vulnerable web-based
CTF challenge. It demonstrates how multiple trust-boundary and
business-logic weaknesses can combine into privilege escalation.

The challenge covers inconsistent JSON parsing, review-token
scope enforcement, and authorization failures in an approval
workflow.

All testing must remain within the authorized, isolated lab.

## 2. Learning Objectives

- Identify duplicate JSON key parsing inconsistencies.
- Understand the difference between validation and processing.
- Investigate review-token scope enforcement.
- Identify missing authorization checks.
- Recommend defensive controls for approval workflows.

## 3. Environment

The application uses Python, Flask, and SQLite on Ubuntu Server.

Default application port: 5000

Lab URL: http://<TARGET_VM_IP>:5000

Replace <TARGET_VM_IP> with the actual address of the target VM.

## 4. Vulnerability Analysis

### 4.1 Duplicate JSON Key Parsing

The manifest validation and processing stages interpret duplicate
JSON keys differently. Validation uses the first value, while
processing uses the last value.

Example manifest:

```json
{
  "classification": "public",
  "classification": "restricted",
  "case_ref": "CF-1042",
  "purpose": "routine-review"
}
```

This inconsistency allows a manifest to pass validation while
the processing stage interprets its classification differently.

### 4.2 Review Token Scope Enforcement

The workflow issues a review token for the designated case.
The approval process does not adequately enforce the token's
intended scope, allowing the workflow to proceed beyond its
intended authorization boundary.

### 4.3 Missing Approval Authorization

The final approval operation promotes the token owner to the
admin role without requiring an independent authorization check.
This creates a privilege-escalation path through the business
workflow.

### 4.4 Combined Impact

When chained together, these weaknesses allow an analyst to
manipulate the manifest workflow, obtain a review token, advance
the approval process, and reach the restricted flag.


## 5. Reproduction Procedure

Perform these steps only in the authorized CaseFlow lab.

### Step 1: Access the Application

Open the lab URL in a browser and confirm that the login
page is accessible.

### Step 2: Authenticate as the Analyst

Use the analyst account provisioned by the challenge setup.
Confirm that the account has analyst-level access.

### Step 3: Inspect the Manifest Workflow

Open the manifest workflow and submit the normal manifest
first. Record the application's response.

### Step 4: Test Duplicate-Key Handling

Submit the authorized challenge manifest containing duplicate
classification keys. Compare the validation result with the
processing result and record any workflow clue displayed.

Expected clue for the designated case:

`approval_queue=CF-1042; workflow=review-token; scope=case-review`

### Step 5: Follow the Review Workflow

Use the discovered workflow information to proceed through
the review-token and approval stages. Record the response
at each stage without including live tokens in shared evidence.

### Step 6: Verify the Final Impact

Confirm whether the workflow changes the account's role and
whether the restricted challenge flag becomes accessible.

Record the observed result and capture screenshots for the
technical evidence section.

## 6. Expected Results

- The normal manifest follows the standard workflow.
- Duplicate JSON keys expose inconsistent interpretation.
- The designated case reveals the review workflow clue.
- The review-token workflow permits progression without the
  intended independent authorization.
- The final workflow can promote the analyst to admin.
- The restricted flag is accessible after successful completion.

Actual results should be confirmed against a fresh challenge
installation before final submission.


## 7. Remediation Recommendations

### 7.1 Reject Duplicate JSON Keys

Use a strict JSON parser that rejects duplicate keys.
Apply the same parsing and validation rules throughout the
application.

### 7.2 Enforce Token Scope

Validate the token owner, target case, intended scope,
expiration, and workflow state at every sensitive operation.

### 7.3 Enforce Independent Authorization

Require an authorized approver for privileged transitions.
Never grant administrator privileges solely because a
workflow token is valid.

### 7.4 Apply Least Privilege

Keep analyst and administrator permissions separate.
Restrict role changes to a dedicated, authorized process.

### 7.5 Add Security Tests

Test duplicate-key rejection, invalid token scope, token
reuse, unauthorized approvals, and attempts to access
restricted resources as an analyst.

## 8. Testing and Validation

Run the development test suite before packaging:

```bash
CASEFLOW_DB_PATH=/tmp/caseflow-test-final.db PYTHONPATH=. python -m unittest discover -s tests -v
```

Check Python syntax:

```bash
python -m py_compile run.py app/*.py scripts/*.py tests/*.py
```

Verify setup and reset behavior using a clean test database.
Confirm that a fresh installation starts without review tokens
or an administrator account created by challenge exploitation.

Record the actual test output and date in the final submission.
Do not report a test as passed unless its result was observed.

## 9. Challenge Flag

The expected flag for this challenge is:

`CASEFLOW{broken_trust_approval_chain}`

The flag should be disclosed in the solution write-up only.
Do not expose it in the participant-facing challenge description.

## 10. Evidence to Include

Capture screenshots showing:

- Application login and analyst access.
- Normal manifest submission.
- Duplicate-key manifest response and workflow clue.
- Review workflow progression.
- Final role change and restricted flag.
- Automated test results and clean setup verification.

Redact passwords, session cookies, secret keys, and live
review tokens before sharing evidence.

