# CaseFlow: Broken Trust
## Evidence Checklist

Capture evidence from a fresh, working challenge environment.
Use readable screenshots and keep them in a dedicated folder.

## 1. Environment and Setup

- [ ] Ubuntu Server version and application startup.
- [ ] Application login page accessible in the browser.
- [ ] Clean setup verification output.
- [ ] Test suite output and Python syntax-check output.

## 2. Challenge Workflow

- [ ] Analyst account logged in successfully.
- [ ] Normal manifest submission and response.
- [ ] Duplicate-key manifest submitted.
- [ ] Workflow clue displayed for case CF-1042.
- [ ] Review-token stage reached.
- [ ] Approval workflow response recorded.
- [ ] Final role change demonstrated.
- [ ] Restricted challenge flag displayed.

## 3. Evidence Handling

- [ ] Screenshots are numbered in workflow order.
- [ ] Each screenshot has a short caption in the write-up.
- [ ] Passwords and session cookies are not visible.
- [ ] Secret keys and live review tokens are redacted.
- [ ] Target IP addresses are included only when appropriate
      for the authorized lab submission.
- [ ] Screenshots correspond to the final tested version.

## 4. Suggested Screenshot Names

1. `01-login.png`
2. `02-analyst-dashboard.png`
3. `03-normal-manifest.png`
4. `04-duplicate-key-result.png`
5. `05-review-workflow.png`
6. `06-approval-result.png`
7. `07-final-flag.png`
8. `08-test-results.png`
9. `09-clean-setup.png`

## 5. Final Review

- [ ] All screenshots are readable.
- [ ] No secrets or reusable tokens are exposed.
- [ ] Evidence matches the technical write-up.
- [ ] Only intended source files and documentation are packaged.

