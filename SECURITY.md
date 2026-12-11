# Security policy

Report suspected vulnerabilities through [GitHub's private reporting form](https://github.com/ay-mich/klados/security/advisories/new). Include the Klados revision, OS, Git and Python versions and a reproduction using disposable repositories. Omit real paths, private branch names, secrets and proprietary source. If private reporting is unavailable, request a private contact channel in an issue without disclosing the vulnerability.

## Trust boundaries

Run the latest release with a trusted Git executable and trusted local repositories. Klados reads Git metadata and asks Git to inspect checkouts. A registered worktree can be outside the requested directory. Git configuration can specify external programs such as clean filters. This tool does not sandbox Git.

Keep JSON exports private. They can contain absolute paths, refs, commit IDs and timestamps. Klados has no telemetry service or credential store.

Inventory and preview commands never request removal. Keep the one-path confirmation, fail-closed checks and Git's own removal protections in place. Stop concurrent writers and save important files before using removal. Filesystem checks cannot make the operation atomic.
