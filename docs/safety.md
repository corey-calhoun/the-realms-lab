# Safety

The Realms Lab is for authorized education and controlled practice only. Never attach it to production, school administrative, or public networks.

## Default boundaries

- No bridged adapter, public IP, UPnP, router port forwarding, or public management listener.
- Host-only management and named VirtualBox internal networks.
- NAT only while outbound package access is required.
- nftables forwarding policy defaults to deny and logs drops.
- Generated credentials/state/logs are ignored by Git.

## Instructor responsibilities

Inspect local overrides, confirm management CIDR does not overlap the host, protect credentials, comply with OS licensing, stop labs when unused, and run `isolate` before controlled weakness exercises. Never weaken host firewalls to “make the lab work.”

## If isolation is uncertain

Stop the VMs, disconnect the host from sensitive networks, inspect `VBoxManage showvminfo <vm>`, run preflight, and do not resume until every adapter is NAT, host-only, internal, or disabled. Report any code path that silently creates a bridge as a security vulnerability.
