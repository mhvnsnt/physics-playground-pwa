# GitHub authentication — two different problems, do not conflate them

## 1. Ordinary repository access — WORKING via the connector

- GitHub connection: connected, authenticated as `mhvnsnt`.
- This gives read access (verified: `list_commits`, `get_file_contents`,
  `search_code` all succeeded on both repos in this audit) and, with
  approval, the connector's write tools. It does NOT by itself prove
  Admin permission.
- Use the existing GitHub connection for ordinary repository work.
- Never ask for tokens or app credentials in chat. Never store a token
  in source code or commit a secret.

## 2. GitHub App installation token / autonomous JIT bridge — OPEN

- The report distinguishes this from ordinary access, and the audit
  agrees: a normal repository access token does not automatically
  provide what an autonomous bridge needs, and the existing bridge
  design reportedly requires repository Administration write permission
  for certain operations.
- **Not verified:** that the bridge needs Admin, or that Jay's account
  grants it here. Read access through the connector proves neither.
- Free approach (no purchase, no secret in code):
  - Use the existing connection for ordinary work.
  - Use a repository-scoped fine-grained token where appropriate
    (GitHub Docs: managing personal access tokens — permissions per
    token, least privilege).
  - Give the GitHub App only the permissions needed for its actual
    operations.
  - Keep the autonomous bridge's permission checks FAIL-CLOSED:
    if permission is not proven, the operation does not run, and the
    report says so plainly instead of assuming access.
- If Jay's earlier GitHub SMS codes were rejected ("Two-factor
  authentication failed"), never reuse them, never quote them, never
  store them. A fresh code, for the exact step it was issued for, is
  the only reusable path — and Jay has said he does not currently
  have a fresh code, so that sign-in is blocked, not bypassed.
- Vercel note (separate system): Vercel reauthentication codes go to
  the email shown in Vercel's own dialog; Gmail is not connected to
  Muse, so no protected email lookup is possible until Jay connects
  Gmail or sends codes in chat. Never reuse an old Vercel code.
