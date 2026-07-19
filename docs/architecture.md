# Architecture

## Control flow

The root `realms`/`realms.ps1` launchers invoke `realms_lab.cli`. Configuration loads in this order: global defaults and registries; selected lab files; selected provider files; ignored `.local/classroom.yml`; explicit `--config`. Mappings deep-merge and lists replace. Invalid lab/provider/mode/network data stops before external commands.

## Providers and Vagrant

Provider YAML declares minimum versions and adapter policy. Python writes secret-free `.build/runtime.yml`. `providers/virtualbox/Vagrantfile` reads only that runtime file and refuses bridged or forwarded-service requests. Vagrant defines deterministic VM names, resources, management addresses, internal network names, and MACs. Adapter 1 is temporary NAT, adapter 2 is host-only management, and adapters 3+ are internal networks.

## Ansible

After `vagrant up --no-provision`, the controller parses `vagrant ssh-config` into ignored inventory. Ansible roles configure common packages, users, logging, forwarding, nftables, dnsmasq, DHCP scopes, Samba, nginx, and guest validation markers. Role tags implement mode differences. Generated password hashes live in an ignored mode-0600 extra-vars file; user tasks use `no_log`.

## Networking

Micro has one router attached to Minas and Shire internal networks. Servers have explicit routes through the router. nftables defaults forwarding to deny, allows declared inter-region traffic and controlled outbound traffic, and logs drops. DNS uses `realms.test`. Infrastructure addresses are static; DHCP pools are for future clients. The Shire DHCP scope needs an explicit relay before remote clients can use it.

## State, logging, and resume

`.state/build.json` records selected lab/provider/mode, completed stage, status, and sanitized failure. Writes are atomic. `.logs/<operation>-<timestamp>.log` preserves command output through redaction. `deploy --resume` reuses state, but v0.1 still reruns idempotent preparation and Vagrant operations before continuing; it is recovery-oriented, not a perfect stage skip.

## Validation

The host validator consumes Vagrant machine-readable status and runs narrowly scoped guest commands through `vagrant ssh`. Results are PASS/FAIL/SKIPPED/INCOMPLETE. JSON retains details; student mode hides failure answers. Validation observes—it never repairs.

## Credentials

Python `secrets` creates passwords. Plaintext is written only to `.build/credentials/realms-credentials.txt`; bcrypt hashes are supplied to Ansible. Classroom passwords are accepted only from ignored local overrides.

## VM lifecycle

Vagrant handles up/halt/reload/snapshot/restore/destroy. The controller requires exact confirmation for reset/destroy/isolate unless `--force` is supplied. Isolation halts VMs, removes adapter 1 through VBoxManage, and restarts them directly while preserving host-only/internal adapters.
