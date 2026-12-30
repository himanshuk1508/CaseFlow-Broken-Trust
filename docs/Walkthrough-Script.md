# CaseFlow: Broken Trust
## Video Walkthrough Script

## 1. Introduction

Introduce CaseFlow: Broken Trust as an original web application
security CTF challenge built with Flask and SQLite on Ubuntu
Server 24.04 LTS.

Explain that the challenge demonstrates how multiple workflow
and authorization weaknesses can combine into privilege escalation.

## 2. Environment

Show the target VM and the application login page.
Briefly identify the application technology and lab environment.

Do not show passwords, secret keys, or session cookies.

## 3. Analyst Access

Log in using the analyst account provisioned by the challenge.
Show the initial access level and available workflow.

## 4. Manifest Validation

Submit the normal manifest and explain the expected behavior.
Then demonstrate the duplicate-key manifest in the authorized lab.

Explain that the validation and processing stages interpret
duplicate JSON keys differently.

Show the workflow clue associated with case CF-1042.

## 5. Review and Approval Workflow

Follow the challenge's review workflow and explain the role of
the review token and its intended scope.

Demonstrate how missing scope enforcement and independent
approval checks allow the workflow to advance improperly.

Redact live tokens from screenshots and recorded footage.

## 6. Impact

Show the resulting role change and restricted challenge flag.
Explain why a valid workflow token should not independently
authorize an administrator privilege change.

## 7. Remediation

Summarize the key defensive measures:

- Reject duplicate JSON keys.
- Apply consistent parsing and validation.
- Enforce token scope and expiration.
- Require independent authorization for privileged actions.
- Apply least privilege and add security regression tests.

## 8. Conclusion

Summarize the trust-boundary and business-logic lessons.
Confirm that all testing was performed in the authorized lab.

## Recording Checklist

- [ ] Browser text is readable.
- [ ] Each workflow stage is shown in order.
- [ ] Narration explains the security impact.
- [ ] Live tokens and secrets are hidden.
- [ ] Final result matches the technical write-up.
- [ ] Video is reviewed before submission.

