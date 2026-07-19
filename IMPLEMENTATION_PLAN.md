# The Realms Lab v0.1.0 Implementation Plan

> **For Hermes:** Implement this plan task-by-task using strict RED-GREEN-REFACTOR for Python behavior and logical commits after verified milestones.

**Goal:** Deliver a public, testable first release centered on a functional three-VM Realms Micro VirtualBox/Vagrant deployment, with safe isolated networking, Ansible configuration, generated credentials, validation, lifecycle commands, and documentation suitable for instructors and learners.

**Architecture:** A Python 3.11+ package (`realms_lab`) owns configuration merging, schema validation, preflight, command parsing, process execution, logging, state, credentials, validation, and lifecycle orchestration. The root `realms` launcher and `realms.ps1` wrapper invoke that package. Declarative YAML lab/provider/user files feed a Ruby Vagrantfile through environment variables and a generated runtime YAML file. Vagrant creates three Ubuntu Server VMs; Ansible configures routing, DNS, DHCP, users, services, firewalling, logging, and validation according to Build, Guided, or Complete mode.

**Tech stack:** Python 3.11+, argparse, PyYAML, jsonschema, psutil, pytest, Ruff, Vagrant 2.4+, VirtualBox 7+, Ubuntu 24.04 guests, Ansible Core 2.16+ and POSIX collections, PowerShell wrapper, GitHub Actions.

**Prepared:** 2026-07-19

---

## Current repository and environment

- Branch: `develop`, tracking `origin/develop`.
- Existing tracked content: one-line `README.md`; no useful implementation to preserve beyond repository identity.
- Available locally: Python 3.12.3 and Git 2.43.0.
- Not installed on this development host: VirtualBox, Vagrant, Ansible, yamllint, PowerShell.
- Consequence: Python/unit/configuration behavior can be executed locally. Vagrant syntax can be checked where tooling permits and against official documentation, but an actual VM deployment cannot honestly be certified on this host until VirtualBox, Vagrant, and Ansible are installed. The implementation must make this limitation explicit rather than fabricate deployment results.

## External dependencies

### Host runtime

- Git: repository download/update.
- Python 3.11+: CLI and orchestration.
- Python packages: `PyYAML`, `jsonschema`, `psutil`, `packaging`.
- VirtualBox 7+: local hypervisor.
- Vagrant 2.4+: VM lifecycle and provider integration.
- Ansible Core 2.16+ on Linux/macOS: Linux guest configuration. On Windows, the supported v0.1 path is Ansible local provisioning from the router/control guest rather than requiring native Windows Ansible.

### Development/test

- `pytest`, `pytest-cov`, `ruff`, `yamllint`, and `markdownlint-cli2` in CI.
- PowerShell syntax validation is conditional on `pwsh` availability.

### Guest

- Ubuntu 24.04 LTS Vagrant box (`bento/ubuntu-24.04` by default, configurable and version-pinnable).
- Packages installed/configured by Ansible: `dnsmasq`, `nftables`, `nginx`, `samba`, `rsyslog`, `curl`, and supporting networking utilities.

## Realms Micro topology for v0.1.0

| VM | Management | Lab interfaces | Resources | Responsibilities |
|---|---:|---|---:|---|
| `realms-router` | `192.168.56.10/24` | `10.10.10.1/24`, `10.20.10.1/24` | 1 vCPU, 512 MiB | forwarding, nftables firewall/NAT, route boundary, DHCP relay/server policy, logs |
| `minas-core` | `192.168.56.11/24` | `10.10.10.10/24` | 1 vCPU, 1024 MiB | DNS, DHCP configuration source, Samba, nginx, users, central logs |
| `shire-server` | `192.168.56.12/24` | `10.20.10.10/24` | 1 vCPU, 768 MiB | regional web/share services, users, sample data |

- Adapter 1 is Vagrant NAT only while provisioning/outbound access is enabled.
- Adapter 2 is host-only management; no forwarded ports.
- Additional adapters use named VirtualBox internal networks (`realms-micro-minas`, `realms-micro-shire`).
- Bridged/public adapters and automatic port forwarding are forbidden by schema and Vagrantfile guardrails.
- `isolate` disables adapter 1 after warning/confirmation while preserving management/internal adapters.
- Static guest network configuration is rendered by Ansible. DHCP is provided as an educational service for future clients; the three infrastructure VMs retain static addresses.

## Mode behavior

- **Build:** create VMs/adapters and minimum management reachability; generate a task checklist; do not configure student-owned routing/DNS/DHCP/firewall/services unless locally overridden.
- **Guided:** automate baseline networking and instructor-selected task categories; leave declared student tasks incomplete.
- **Complete:** automate all v0.1 Linux infrastructure and run full validation.
- **Identity/Security/Challenge:** accepted by schema only as future mode descriptors and rejected for deployment with a clear “not implemented in v0.1.0” error.

## Configuration precedence

1. `config/defaults.yml`
2. `config/providers.yml`, `config/networks.yml`, `config/users.yml`, `config/roles.yml`
3. `labs/<lab>/lab.yml`, `inventory.yml`, `users.yml`, `validation.yml`
4. Provider files under `providers/<provider>/`
5. Optional `.local/classroom.yml` generated from `config/classroom.example.yml`
6. Optional path passed with `--config`

Mappings deep-merge; lists replace rather than append to avoid duplicate machines/users. Every merged configuration is schema-validated before a subprocess runs.

---

## Phase 1 — Foundation, CLI, schemas, and Realms Micro declarations

### Task 1: Repository foundation and safe ignore rules

**Files:** create `pyproject.toml`, `requirements.txt`, `.gitignore`, `.editorconfig`, `.yamllint`, package directories, test directories, runtime directory documentation, and executable launchers.

**Steps:**

1. Add tests asserting generated credential/state/build paths are ignored and rooted inside the repository.
2. Run the targeted test and confirm failure before package code exists.
3. Add minimal package/path helpers and ignore rules.
4. Run targeted and full tests.
5. Commit: `Initialize project structure`.

### Task 2: Configuration loading and deep merge

**Files:** create `realms_lab/config.py`, `realms_lab/errors.py`, `realms_lab/schemas.py`, `tests/unit/test_config.py`, and JSON schema documents under `schemas/`.

**Steps:** test missing files, malformed YAML, mapping merge, list replacement, local override precedence, unknown keys, and unavailable future modes one behavior at a time; implement after each observed failure.

**Verification:** `pytest tests/unit/test_config.py -q`.

**Commit:** `Add CLI and configuration loader` after Tasks 2–4.

### Task 3: Declarative global and lab configuration

**Files:** create documented YAML under `config/`, `labs/realms-micro/`, and `labs/realms-light/`.

**Content:** all specified regions/ranges, role/user schemas, Build/Guided/Complete task maps, future mode metadata, resource estimates, VM definitions, expected routes/services, and validation rules. Realms Light is declaratively complete but marked deployment-preview until the four-region provisioning path is exercised.

**Verification:** schema tests load every checked-in YAML file; `yamllint` where available.

### Task 4: CLI parser and command dispatch

**Files:** create `realms_lab/cli.py`, `realms_lab/__main__.py`, `realms`, `realms.ps1`, `tests/unit/test_cli.py`.

**Commands:** help, list, preflight, init, deploy, status, validate, start, stop, restart, snapshot, restore, credentials, reset, destroy, isolate.

**Options:** verbose, quiet, non-interactive, config, force, version; deploy supports `--resume`.

**TDD cases:** valid dispatch, invalid lab/provider/mode, global options before/after subcommand, JSON/student-report validation options, destructive confirmation, non-interactive refusal without force.

### Task 5: Logging and state tracking

**Files:** create `realms_lab/logging_utils.py`, `realms_lab/state.py`, `tests/unit/test_state.py`.

**Behavior:** timestamped operation logs, atomic JSON state writes, stage/machine/error metadata, resume stage, password redaction, recovery hints.

**Verification:** tests assert timestamp format, atomic persistence, malformed state handling, and redaction.

### Task 6: Preflight engine

**Files:** create `realms_lab/preflight.py`, `scripts/preflight.py`, `tests/unit/test_preflight.py`, fixtures for command/version output.

**Checks:** supported OS/architecture, Python, RAM, disk, CPU, virtualization, Git, VirtualBox >=7, Vagrant, Ansible strategy, Python packages, VirtualBox host-only ranges/adapters, resource fit, critical failures.

**Safety:** `--force` may accept warnings but never bypass absent hardware virtualization, unsupported architecture, critically low disk, invalid topology, or missing VirtualBox/Vagrant for deployment.

**Verification:** deterministic injected system probes test PASS/WARNING/FAIL rendering and exit codes.

**Commit:** `Add preflight checks`.

### Task 7: Initialization

**Files:** create `realms_lab/init.py`, `tests/unit/test_init.py`.

**Behavior:** create `.build/credentials`, `.logs`, `.state`, `.local`; copy classroom example only when absent; set restrictive permissions where supported; never overwrite instructor changes.

**Verification:** idempotency and permissions tests.

---

## Phase 2 — VirtualBox provider and three-VM deployment

### Task 8: Safe subprocess runner

**Files:** create `realms_lab/process.py`, `tests/unit/test_process.py`.

**Behavior:** argv lists only, no `shell=True`, checked return codes, streaming/redacted logs, timeout and retry support, actionable errors.

### Task 9: Vagrant runtime generation

**Files:** create `realms_lab/runtime.py`, `providers/virtualbox/Vagrantfile`, `providers/virtualbox/provider.yml`, `providers/virtualbox/networks.yml`, tests and fixtures.

**Behavior:** write `.build/runtime.yml` without secrets; Vagrantfile reads it, validates provider/network types, defines deterministic names/resources/MACs, forbids `public_network`, creates host-only plus internal networks, and disables forwarded SSH port collision correction where safe.

**Verification:** runtime YAML tests; Ruby syntax check if Ruby exists; Vagrant validation when Vagrant becomes available.

**Commit:** `Add VirtualBox provider`.

### Task 10: Deployment stage orchestrator

**Files:** create `realms_lab/deploy.py`, `scripts/deploy.py`, `tests/unit/test_deploy.py`.

**Stages:** config/preflight/directories; box metadata; network safety; VM creation; reachability/retry; Ansible; credentials/sample data; validation/summary.

**Behavior:** record every stage, use `vagrant up --no-provision` then explicit provisioning/configuration, support `--resume`, preserve failure output, never log passwords.

### Task 11: Ansible inventory generation

**Files:** create `realms_lab/ansible.py`, `ansible/ansible.cfg`, `ansible/inventories/.gitkeep`, `ansible/group_vars/`, `ansible/host_vars/`, tests.

**Behavior:** generate `.build/ansible/inventory.yml` from runtime config and `vagrant ssh-config`; use management addresses or Vagrant SSH parameters; no secrets in tracked files.

### Task 12: Base and networking roles

**Files:** create `ansible/site.yml`, `ansible/requirements.yml`, roles `common`, `router`, `firewall`, `logging`, plus templates/handlers/defaults/meta.

**Behavior:** idempotent hostname/hosts/time/packages, netplan for lab adapters, IPv4 forwarding, nftables default-deny forwarding with explicit region policy, controlled outbound masquerade, persistent logs.

**Mode gates:** tags/task variables skip student-owned services in Build/Guided modes.

**Verification:** ansible-lint/syntax-check where available; static YAML tests always.

**Commit:** `Add Ansible networking roles`.

### Task 13: DNS and DHCP roles

**Files:** roles `dns`, `dhcp`; templates for dnsmasq records/scopes.

**Behavior:** authoritative lab suffix (`realms.test`), expected host records, DHCP scopes for regional client ranges without changing infrastructure static IPs, lease/log locations, service validation.

### Task 14: User and credential generation

**Files:** `realms_lab/credentials.py`, `scripts/credentials.py`, role `users`, tests.

**Behavior:** cryptographically secure per-user passwords; optional classroom password only from ignored override; hash before passing to Ansible; output `.build/credentials/realms-credentials.txt` mode 0600; display protection warning; normal logs redact values.

**Verification:** uniqueness/length/policy/path/permissions/no-log-leak tests.

**Commit:** `Add account generation`.

### Task 15: File/web services and sample data

**Files:** roles `file_server`, `web_server`; harmless templates/files under `ansible/roles/*/files/sample_data/`.

**Behavior:** nginx regional pages, Samba public/restricted shares, regional directories, help-desk/inventory/contact/log samples with fictional data and lab-only labels, correct ownership/permissions.

### Task 16: Validation framework

**Files:** `realms_lab/validation.py`, `scripts/validate.py`, role `validation`, tests.

**Behavior:** host/VM status plus guest network/service/user checks; categories; PASS/FAIL/SKIPPED/INCOMPLETE; JSON output; answer-redacted student report; nonzero exit for FAIL.

**Verification:** parser and report-redaction tests against fixture command output.

**Commit:** `Add deployment validation`.

### Task 17: Lifecycle, snapshots, reset, destroy, and isolate

**Files:** `realms_lab/lifecycle.py`; thin scripts `status.py`, `snapshot.py`, `reset.py`, `destroy.py`; tests.

**Behavior:** Vagrant status/up/halt/reload, per-VM snapshots, restore, reset reprovision, destroy `-f` only after controller confirmation, and NAT adapter isolation with post-change host reachability validation. All destructive actions require confirmation unless `--force`; `--non-interactive` refuses without force.

**Commit:** `Add lifecycle and isolation commands`.

---

## Phase 3 — Documentation and expanded declarations

### Task 18: Complete README and policy files

**Files:** replace `README.md`; create `LICENSE` (Apache-2.0 unless repository owner specifies otherwise), `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`, `ROADMAP.md`.

**README:** follow all 30 requested sections; separate novice-focused Windows/Linux instructions; explain dependencies; prominent isolation warning; command table; accurate status and limitations.

**Commit:** `Add documentation` after Tasks 18–20.

### Task 19: Architecture, safety, install, and troubleshooting documentation

**Files:** all requested documents under `docs/`, including 20 troubleshooting entries each with symptom/cause/diagnostic/correction/rebuild fields.

### Task 20: Instructor/student/lab/curriculum documentation

**Files:** instructor guide, student guide, Micro/Light guides, Year 1 mapping, Year 2 roadmap, docs index.

### Task 21: Realms Light declarative profile

**Files:** complete `labs/realms-light/*.yml` and provider-compatible machine declarations for router/minas-core/minas-services/shire/rohan/watchtower.

**Scope statement:** parser/schema/resource/preflight support is v0.1; deployment is beta until exercised on a 16+ GB VirtualBox host. Never claim the complete profile runs well on 8 GB.

---

## Phase 4 — Automated quality gates and release readiness

### Task 22: Unit and configuration tests

**Files:** requested test tree plus fixtures.

**Coverage:** YAML, schemas, users, overlaps, resources, CLI, invalid selections, missing config, credentials paths, confirmations, redaction, state, modes, forbidden bridged networking.

### Task 23: Integration tests without hypervisor side effects

**Behavior:** use fake executables/fixture process runner to exercise deploy staging, resume, failure recovery, command construction, and lifecycle confirmation. Mark real VirtualBox smoke tests separately and skip unless explicitly enabled.

### Task 24: GitHub Actions

**Files:** `.github/workflows/lint.yml`, `test.yml`, `validate-yaml.yml`, issue templates, PR template.

**Behavior:** Python tests/lint, YAML lint/config validation, Markdown lint; no secrets; pinned major action versions.

**Commit:** `Add automated tests` and `Add GitHub Actions`.

### Task 25: Final local verification

Run and record actual output from:

```text
python3 -m compileall realms_lab scripts tests
pytest -q
ruff check .
python3 -m realms_lab --version
./realms help
./realms list
./realms preflight
./realms init
./realms deploy --lab invalid --provider virtualbox --mode complete
./realms deploy --lab realms-micro --provider invalid --mode complete
./realms validate --json
```

Also run when tools exist:

```text
yamllint .
ansible-playbook --syntax-check ansible/site.yml -i <generated inventory>
vagrant validate providers/virtualbox/Vagrantfile
pwsh -NoProfile -Command "[void][scriptblock]::Create((Get-Content -Raw ./realms.ps1))"
```

Expected on the current host: preflight reports explicit FAIL for missing VirtualBox/Vagrant/Ansible; deploy stops before side effects. This is a valid negative-path test, not deployment acceptance.

### Task 26: Security review

- Scan tracked files/history for high-entropy secrets and credential patterns.
- Assert no `public_network`, bridged adapter, port forwarding, UPnP, public IP, generated state, `.vagrant`, box, credential, or local override is tracked.
- Confirm generated credentials are 0600 and redacted.
- Review every subprocess invocation for list argv and checked return code.
- Confirm destructive action semantics.

### Task 27: Logical commits and remote synchronization

- Keep `develop` as the working branch.
- Commit only after matching verification passes.
- Push `develop` after final checks.
- Open a pull request to `main` only when acceptance criteria supported by available evidence are met.
- If real hypervisor deployment remains unexecuted, do not claim all v0.1.0 criteria are met and do not label the PR release-ready; clearly identify the required hardware smoke-test gate.

---

## Test strategy

1. **Unit tests:** pure functions and dependency-injected probes/runners.
2. **Configuration tests:** load and schema-validate every checked-in YAML file.
3. **Integration tests:** fake command binaries and temporary repositories; no VM creation in default CI.
4. **Static infrastructure tests:** reject bridged/public networking and unsafe forwarded-port/customize directives.
5. **Tool syntax tests:** Vagrant, Ansible, YAML, PowerShell when available.
6. **Hardware smoke test:** opt-in, on a VirtualBox 7 host with sufficient RAM/disk; deploy Micro, validate routes/DNS/users/web/share, stop/start, snapshot/restore, isolate, destroy.

## Definition of done for this implementation session

- Phase 1 and the largest viable portion of Phase 2 are implemented and tested locally.
- Realms Micro definitions and Vagrant/Ansible automation are substantive, not success-reporting stubs.
- Missing host hypervisor dependencies produce useful preflight/deploy failures.
- Documentation distinguishes implemented, statically validated, and hardware-tested behavior.
- Work is committed in logical stages without secrets/artifacts.

## Release gate versus implementation gate

The code may be implementation-complete before it is release-certified. Version 0.1.0 must not be called acceptance-complete until a real VirtualBox host proves VM creation, routing, DNS, service, user, lifecycle, and destroy criteria. If this machine remains without VirtualBox/Vagrant/Ansible, the final report will list those specific unexecuted acceptance checks and recommend a dedicated smoke-test host as the next gate.

## Principal risks and mitigations

- **8 GB host pressure:** Micro allocates roughly 2.3 GiB guest RAM and three vCPUs; Light is blocked/warned below declared capacity.
- **Host-only range collision:** detect through `VBoxManage list hostonlyifs` and host interface enumeration; require local override rather than silently changing topology.
- **DHCP on routed internal networks:** infrastructure stays static; dnsmasq scopes serve future clients locally/through explicit relay design, avoiding dependence on DHCP for initial reachability.
- **Windows host Ansible gap:** use Vagrant’s guest/local provisioner strategy or document WSL2 only if tested; never claim native Ansible support without evidence.
- **Vagrant adapter ordering:** explicitly document adapter 1 NAT, adapter 2 management, adapter 3+ internal; validate no bridged/public directives.
- **Credential leakage:** generate locally, hash for transport, 0600 file, ignore paths, redact process/log output.
- **IP overlap:** validate CIDRs against one another and discovered host interfaces before deployment.
- **Uninstalled local dependencies:** exercise negative paths and static checks now; reserve acceptance claims for a real hypervisor test.

## Open decisions with safe defaults

- License defaults to Apache-2.0 because infrastructure/security tooling benefits from an explicit patent grant; change only if the owner selects another license.
- Lab DNS suffix defaults to `realms.test`, which is reserved for testing and configurable.
- Default box is configurable and should be pinned after confirming a currently published VirtualBox-compatible release.
- NAT remains enabled only for provisioning by default; instructors use `realms isolate` after provisioning.
