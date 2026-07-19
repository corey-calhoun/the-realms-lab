# Security policy

## Supported version

The `develop` branch is pre-release. Security fixes target the latest published release and `develop`.

## Reporting

Do not open a public issue for a flaw that could expose host networks, leak generated credentials, bypass destructive confirmation, or execute untrusted configuration. Use GitHub private vulnerability reporting for this repository when available. Include the version/commit, host OS, safe reproduction steps, impact, and mitigations. Never include real secrets or student data.

## Scope

Expected lab-only weaknesses and generated training credentials are not vulnerabilities when confined to the documented isolated topology. A vulnerability is a path that breaks isolation, affects the host/production network, leaks secrets outside ignored local paths, or violates an explicit safety guarantee.

## Safe use

Use only authorized systems. Keep bridged networking disabled. Review local overrides. Protect `.build/credentials/`. Destroy obsolete ranges and securely remove local artifacts according to institutional policy.
