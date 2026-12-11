# Security Policy

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Report them privately through
[GitHub Security Advisories](https://github.com/avinashkranjan/Amazing-Python-Scripts/security/advisories/new).
Include the affected script or file, how to reproduce the problem, and its impact.
We aim to reply within 7 days.

## Scope

- The `aps` tool and library (`amazing_scripts/`), the tooling in `tools/` and `.husky/`, and the GitHub workflows.
- Scripts that put their users at risk, for example by leaking credentials, running untrusted input as shell commands, or using insecure defaults.

Scripts in `Security/` are educational tools for **authorised** testing only.
Reports that only say a security tool "can be misused" are out of scope.

## Secrets

Never commit API keys, tokens or passwords. If you find one in the repository,
report it privately as described above so that it can be revoked.
