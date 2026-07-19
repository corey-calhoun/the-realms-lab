# The Realms Lab

[![Tests](https://github.com/corey-calhoun/the-realms-lab/actions/workflows/test.yml/badge.svg)](https://github.com/corey-calhoun/the-realms-lab/actions/workflows/test.yml)
[![Lint](https://github.com/corey-calhoun/the-realms-lab/actions/workflows/lint.yml/badge.svg)](https://github.com/corey-calhoun/the-realms-lab/actions/workflows/lint.yml)
![Version](https://img.shields.io/badge/version-0.1.0--development-orange)

The Realms Lab is an open-source, Middle-earth-inspired networking and cybersecurity training environment designed for students, instructors, and independent learners. Unlike cyber ranges that begin with a completed vulnerable environment, The Realms Lab is built around a progressive learning model. Students first deploy, configure, document, and troubleshoot a multi-region enterprise-style WAN. The same environment can later be expanded with centralized identity, user accounts, security controls, monitoring, and controlled attack-and-defense scenarios. The project provides repeatable VirtualBox and Vagrant-based deployments so learners can build, reset, validate, and reuse the lab without manually recreating every virtual machine.

> [!WARNING]
> **Authorized, isolated training only.** The Realms Lab is intended only for authorized education, personal practice, and controlled cyber-range use. Some future scenarios may contain intentionally weak configurations. Do not deploy the lab on production networks. Do not connect lab systems directly to the public internet. Do not enable bridged networking unless you fully understand the consequences. The default deployment uses isolated VirtualBox networks to reduce the chance of exposing training systems.

## 1. Educational purpose

Year 1 learners build and understand virtualization, addressing, routing, DNS, DHCP, firewalling, WAN links, segmentation, troubleshooting, validation, and documentation. Year 2 work will extend the same student-owned environment with identity, IAM, logging, monitoring, authorized security analysis, incident response, and hardening. Offensive scenarios are not the initial purpose.

## 2. Inspiration and distinction from GOAD

The project is inspired by the automated deployment experience of GOAD, the Game of Active Directory, but it serves a different initial purpose. GOAD provides an intentionally vulnerable Active Directory environment for penetration-testing practice. The Realms Lab begins with networking fundamentals and infrastructure administration. Security scenarios are introduced only after students understand the architecture they are responsible for defending.

The Realms Lab does not copy GOAD code, documentation, branding, files, or implementation. The shared ideas are limited to repeatable deployment, profiles, declarative configuration, resettable environments, and a command-driven experience.

## 3. Major features

- Three-VM Realms Micro topology for resource-constrained hosts
- Declarative YAML lab, network, machine, user, role, task, and validation definitions
- VirtualBox 7+ VM lifecycle through Vagrant
- Ubuntu Server configuration through Ansible
- Build, Guided, and Complete learning modes
- Isolated host-only and VirtualBox internal networks by default
- Controlled NAT only for provisioning; `isolate` removes NAT afterward
- Secure local credential generation with Git-ignored, mode-0600 output
- Preflight PASS/WARNING/FAIL checks and staged deployment state
- Human, JSON, category, and answer-redacted student validation reports
- Confirmed reset, destroy, restore, and isolation operations

## 4. Project status

Version 0.1.0 is under active development. Realms Micro automation is implemented and statically/unit tested. A real VirtualBox hardware smoke test is still required before the project is called release-certified. Realms Light configuration is a preview: resource checks and declarations exist, but its four-region deployment has not been certified. Identity, Security, Challenge, Windows VM, dynamic routing, VPN, and Active Directory features are roadmap items—not completed features.

## 5. Available lab profiles

### Realms Micro

- Regions: Minas Tirith and The Shire
- VMs: `realms-router` (512 MiB), `minas-core` (1,024 MiB), `shire-server` (768 MiB)
- Host minimum: 4 CPU cores, 8 GiB RAM, 100 GiB free SSD
- Base deployment does not require Windows

### Realms Light (preview)

- Regions: Minas Tirith, The Shire, Rohan, and The Watchtower
- Six declared Linux VMs; optional workstations are future work
- Host minimum: 4 cores/8 threads, 16 GiB RAM, 250 GiB free SSD
- Recommended: 6 cores/12 threads, 32 GiB RAM, 500 GiB–1 TiB SSD/NVMe

**Do not expect the complete four-region lab to perform adequately on an 8 GiB host.** Use Realms Micro instead.

## 6. Supported host platforms

- Primary: Ubuntu 22.04 LTS and Ubuntu 24.04 LTS on x86-64
- Windows 10/11 x86-64: launcher and preflight support; deployment certification is pending
- macOS Intel: best effort; Apple Silicon is not supported by this VirtualBox/x86 guest release

## 7. Required software

- **Git** downloads the repository and future updates.
- **Python 3.11+** runs the `realms` controller and validates configuration.
- **VirtualBox 7+** is the local hypervisor that runs the virtual machines.
- **Vagrant 2.3+** creates, starts, stops, snapshots, and destroys the VMs repeatably.
- **Ansible Core 2.16+** configures Ubuntu networking, users, and services from the host on Linux.
- **Python virtual environments** isolate project Python packages from the operating system.
- **YAML** is the human-readable format used for topology and classroom settings.

See [requirements](docs/installation/requirements.md) before installation.

## 8. Quick start

Linux:

```bash
git clone https://github.com/corey-calhoun/the-realms-lab.git
cd the-realms-lab
chmod +x realms
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./realms preflight
./realms init
./realms deploy --lab realms-micro --provider virtualbox --mode complete
./realms validate
./realms status
```

Windows PowerShell:

```powershell
git clone https://github.com/corey-calhoun/the-realms-lab.git
cd the-realms-lab
Set-ExecutionPolicy -Scope Process Bypass
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\realms.ps1 preflight
.\realms.ps1 init
.\realms.ps1 deploy --lab realms-micro --provider virtualbox --mode complete
.\realms.ps1 validate
.\realms.ps1 status
```

The execution-policy setting applies only to the current PowerShell process. Never disable execution policies globally for this project.

## 9. Windows installation

1. Confirm Realms Micro hardware: 4-core CPU, 8 GiB RAM, 100 GiB free SSD. Realms Light needs 4 cores/8 threads, 16 GiB RAM, and 250 GiB free SSD.
2. Open Task Manager → Performance → CPU and verify **Virtualization: Enabled**. If disabled, enable virtualization in BIOS/UEFI; consult the computer vendor because menus differ.
3. Install Git from <https://git-scm.com/download/win>.
4. Install Python 3.11+ from <https://www.python.org/downloads/windows/> and select **Add Python to PATH**.
5. Install VirtualBox 7+ from <https://www.virtualbox.org/wiki/Downloads>.
6. Install Vagrant from <https://developer.hashicorp.com/vagrant/install>.
7. Clone: `git clone https://github.com/corey-calhoun/the-realms-lab.git`, then `cd the-realms-lab`.
8. Run `Set-ExecutionPolicy -Scope Process Bypass` in this PowerShell session only.
9. Run `.\realms.ps1 preflight`.
10. Run `.\realms.ps1 init`.
11. Deploy: `.\realms.ps1 deploy --lab realms-micro --provider virtualbox --mode complete`.
12. Validate: `.\realms.ps1 validate`.
13. Status: `.\realms.ps1 status`.
14. Credential location: `.\realms.ps1 credentials`.
15. Stop: `.\realms.ps1 stop`.
16. Restart later: `.\realms.ps1 start`.

Native Windows Ansible execution remains a release limitation. See [Windows installation](docs/installation/windows.md) before deployment.

## 10. Linux installation

Ubuntu 22.04/24.04 are primary. Package availability changes, so verify current vendor instructions instead of assuming every Ubuntu repository has the latest VirtualBox/Vagrant build.

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip ansible
```

Install VirtualBox 7+ using Oracle’s current Ubuntu instructions or a verified Ubuntu package, then check `VBoxManage --version`. Install Vagrant using HashiCorp’s current instructions, then check `vagrant --version`. Full details and vendor links: [Linux installation](docs/installation/linux.md).

```bash
git clone https://github.com/corey-calhoun/the-realms-lab.git
cd the-realms-lab
chmod +x realms
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./realms preflight
./realms init
./realms deploy --lab realms-micro --provider virtualbox --mode complete
./realms validate
./realms status
./realms credentials
./realms stop
./realms start
```

## 11. Command reference

| Command | Purpose |
|---|---|
| `./realms help` | Show command and option help. |
| `./realms list` | List labs, providers, modes, and implementation status. |
| `./realms preflight [--lab …]` | Check OS, CPU, RAM, disk, virtualization, tools, and network conflicts. |
| `./realms init` | Create ignored `.build/`, `.logs/`, `.state/`, `.local/`, and classroom override. |
| `./realms deploy --lab realms-micro --provider virtualbox --mode complete` | Run staged deployment. Add `--resume` after correcting a failed stage. |
| `./realms status` | Show Vagrant VM status. |
| `./realms validate [--category networking]` | Run progress checks; users, services, and security are also valid categories. |
| `./realms validate --json` | Machine-readable results. |
| `./realms validate --student-report` | Hide diagnostic answers instructors may reserve. |
| `./realms start` / `stop` / `restart` | Control lab power state. |
| `./realms snapshot --name clean-install` | Save all-VM Vagrant snapshot. |
| `./realms restore --name clean-install` | Confirm and restore a snapshot. |
| `./realms credentials` | Show the protected credential file location, not passwords. |
| `./realms reset` | Confirm and reprovision the deployed environment. |
| `./realms destroy` | Confirm and destroy VMs. Add `--force` for intentional automation. |
| `./realms isolate` | Confirm, halt VMs, remove NAT adapter 1, and restart through VirtualBox. |

Global options are `--verbose`, `--quiet`, `--non-interactive`, `--config PATH`, `--force`, `--help`, and `--version`. Destructive non-interactive commands require `--force`.

## 12. Lab modes

- **Build:** creates VMs and adapters, keeps management access, creates users, and leaves addressing/routing/DNS/DHCP/firewall/share tasks for students. A task map lives in `labs/*/lab.yml`.
- **Guided:** automates hostnames, routes, firewall, users, web/share, and logging while leaving selected DNS/DHCP/permission work.
- **Complete:** automates the complete v0.1 Linux network and services.
- **Identity, Security, Challenge:** schema/configuration placeholders only. Deployment rejects unsupported modes rather than pretending success.

Instructors can alter task declarations in `.local/classroom.yml` without changing tracked files.

## 13. Network regions and default topology

| Region | Summary | Active Micro networks |
|---|---|---|
| Minas Tirith | `10.10.0.0/16` | Primary `10.10.10.0/24`; management `10.10.20.0/24`; servers `10.10.30.0/24` |
| The Shire | `10.20.0.0/16` | Users `10.20.10.0/24`; services `10.20.20.0/24` |
| Rohan | `10.30.0.0/16` | Light preview users/services |
| Watchtower | `10.40.0.0/16` | Light preview administration/monitoring |
| Future regions | `10.50.0.0/16`–`10.80.0.0/16` | Rivendell, Isengard, Mirkwood, Mordor |

Management defaults to `192.168.56.0/24`; WAN transit is reserved at `172.16.0.0/16`. Every range is configurable. Micro uses router addresses `10.10.10.1` and `10.20.10.1`, `minas-core` at `10.10.10.10`, and `shire-server` at `10.20.10.10`. See [architecture](docs/architecture.md).

## 14. Credentials and secrets

`deploy` uses the Python `secrets` module to generate passwords and stores the plaintext copy only at `.build/credentials/realms-credentials.txt` with mode 0600 where POSIX permissions exist. Password hashes passed to Ansible are under ignored `.build/ansible/`. Normal logs redact password/token patterns.

For a predictable classroom password, run `init`, edit `.local/classroom.yml`, set `allow_predictable_passwords: true`, and set `predictable_password`. That file is ignored. Never edit tracked `config/classroom.example.yml` with a real credential.

## 15. Validation

Validation checks VM state, routing/forwarding, DNS, web, users, and nftables. `FAIL` means a requirement is unmet, `SKIPPED` means not applicable, and `INCOMPLETE` means a student task or future feature is not finished. Validation never repairs configuration automatically.

## 16. Stopping, starting, and snapshots

Use `./realms stop` before shutting down the host. Use `./realms start` to resume and `restart` after networking changes. Create a known-good point with `snapshot --name clean-install`, and restore it with `restore --name clean-install`. Stop or snapshot before risky exercises.

## 17. Resetting and destroying

`reset` reprovisions VMs and can alter student work; `destroy` removes VMs. Both ask for exact confirmation. `--non-interactive` refuses unless `--force` is also supplied. Destroy does not silently delete credentials/logs so instructors can archive them; protect or securely remove those local files afterward.

## 18. Isolation and outbound NAT

The provider never creates bridged adapters. Adapter 1 is Vagrant NAT during package provisioning; adapter 2 is host-only management; adapters 3+ are VirtualBox internal networks. No application/service ports are published to external interfaces. After provisioning, `./realms isolate` disables NAT adapter 1. Isolation currently restarts VMs directly with `VBoxManage`; review [known limitations](ROADMAP.md) before subsequent Vagrant lifecycle operations.

## 19. Troubleshooting

Start with:

```bash
./realms preflight
./realms status
./realms validate --category networking
./realms --verbose status
```

Logs are timestamped under `.logs/`. Do not paste credentials into issues. The full symptom/cause/diagnostic/correction/rebuild matrix is in [troubleshooting](docs/troubleshooting.md).

## 20. Instructor usage

Choose Build mode for student-owned network configuration, Guided for scaffolded work, and Complete for demonstrations or a known-good baseline. Store classroom overrides only under `.local/`. Collect `--student-report` output when answers should remain hidden. See the [instructor guide](docs/instructor-guide.md).

## 21. Student usage

Protect the credential file, stop VMs cleanly, keep network diagrams and change notes, validate one category at a time, and provide the timestamped log path—not passwords—when requesting help. See the [student guide](docs/student-guide.md).

## 22. Project roadmap

Near-term gates are a real VirtualBox Micro smoke test, deployment corrections, Windows-host strategy, Realms Light four-region exercise, richer validation, and task checklists. Later work includes Active Directory/Identity mode, monitoring/Security mode, Challenge mode, dynamic routing, VPN backup links, and optional Windows clients. See [ROADMAP.md](ROADMAP.md).

## 23. Contributing

Use the `develop` branch, tests first, safe defaults, no secrets, and focused commits. Infrastructure changes must include validation and must not add bridged/public networking defaults. See [CONTRIBUTING.md](CONTRIBUTING.md).

## 24. Security policy

Do not report lab credentials as vulnerabilities. Privately report code paths that expose host/production networks, leak generated secrets, or bypass destructive confirmation. See [SECURITY.md](SECURITY.md).

## 25. License

Apache License 2.0. See [LICENSE](LICENSE).

## 26. Disclaimer

This project is an independent educational work. Middle-earth place names are used as nominative thematic labels; no endorsement by rights holders is claimed. The software is provided without warranty. Users are responsible for authorization, isolation, licensing of guest operating systems, and compliance with institutional policies.
