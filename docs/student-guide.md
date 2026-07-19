# Student guide

The lab represents a small enterprise WAN. Minas Tirith is headquarters and central services; The Shire is a routed branch; `realms-router` controls paths and policy. Light later adds Rohan field operations and Watchtower IT/monitoring.

## Daily use

1. From the repository, run `./realms start` (Windows: `.\realms.ps1 start`).
2. Check `status`; access a VM with `vagrant ssh <name>` from the provider context or use instructor-provided SSH guidance.
3. Work only on assigned tasks. Keep a change log: time, host, command/config, expected result, actual result, rollback.
4. Run `validate --category networking|users|services|security` as you progress.
5. Stop with `./realms stop` before shutting down the host.

Protect `.build/credentials/realms-credentials.txt`; do not submit, screenshot, email, or commit it. Do not enable a bridge or connect the lab to production/school networks. Document IPs, interfaces, routes, DNS/DHCP decisions, firewall intent, tests, failures, and corrections.

When asking for help, provide the failing validation ID, host name, recent change, diagnostic output, and `.logs/<timestamp>.log` path after checking it contains no secrets. Do not say only “it does not work,” and never paste passwords.
