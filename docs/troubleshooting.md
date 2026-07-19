# Troubleshooting

Never “fix” a deployment by enabling a bridged adapter, exposing ports, disabling the host firewall, or running the controller as root. Use `--verbose`, keep the timestamped `.logs/` path, and redact credentials before requesting help.

## 1. Virtualization disabled

- **Symptom:** preflight reports hardware virtualization unavailable; 64-bit guests are absent.
- **Likely cause:** VT-x/AMD-V is disabled in firmware or unavailable to a nested host.
- **Diagnostic:** Linux: `lscpu | grep Virtualization`; Windows: Task Manager → Performance → CPU.
- **Corrective action:** enable virtualization in BIOS/UEFI using vendor documentation; do not guess motherboard menus.
- **Rebuild required:** No; reboot the host, rerun preflight, then resume.

## 2. Hyper-V or VBS conflict

- **Symptom:** VirtualBox reports raw-mode/hypervisor errors or guests run extremely slowly on Windows.
- **Likely cause:** an incompatible VirtualBox version/configuration interacting with Hyper-V/VBS.
- **Diagnostic:** `systeminfo` and `VBoxManage --version`; review VirtualBox logs for `NEM`/hypervisor messages.
- **Corrective action:** update VirtualBox first. Preserve Windows security controls where possible; follow current Oracle/Microsoft compatibility guidance rather than globally disabling VBS.
- **Rebuild required:** Usually no; reboot and retry.

## 3. VirtualBox driver error

- **Symptom:** `Kernel driver not installed`, `VERR_VM_DRIVER_NOT_INSTALLED`, or VM startup fails.
- **Likely cause:** missing/unsigned host kernel modules or a host kernel update.
- **Diagnostic:** Linux: `sudo /sbin/vboxconfig` and `dmesg`; Windows: VirtualBox installer repair and Event Viewer.
- **Corrective action:** reinstall/rebuild modules using the official package instructions; satisfy Secure Boot signing requirements.
- **Rebuild required:** No; start existing VMs after driver repair.

## 4. Vagrant box download failure

- **Symptom:** `vagrant up` fails during box download, checksum, TLS, or timeout.
- **Likely cause:** proxy/DNS interruption, insufficient box cache space, or unavailable box version.
- **Diagnostic:** `vagrant box list`; `vagrant box add bento/ubuntu-24.04 --provider virtualbox`.
- **Corrective action:** verify DNS/proxy/free space, retry the explicit box command, and use a documented local mirror if institutional policy requires it.
- **Rebuild required:** No; resume deployment.

## 5. Insufficient RAM

- **Symptom:** preflight warning/failure, swapping, frozen host, or aborted VM starts.
- **Likely cause:** selected profile exceeds physical memory.
- **Diagnostic:** Linux `free -h`; Windows Task Manager; `./realms preflight --lab realms-micro`.
- **Corrective action:** close applications, use Micro, or move Light to a 16/32 GiB host. Do not reduce guests below documented values without testing.
- **Rebuild required:** Usually no; stop/start with a suitable profile/host.

## 6. Insufficient disk

- **Symptom:** preflight FAIL below critical free space or VDI creation fails.
- **Likely cause:** box cache, snapshots, logs, or other files consume the SSD.
- **Diagnostic:** Linux `df -h .`; Windows drive Properties; `vagrant box list`.
- **Corrective action:** free space safely, remove obsolete boxes/snapshots, or move the repository/VirtualBox machine folder to a larger SSD.
- **Rebuild required:** Only if a virtual disk was corrupted by exhaustion.

## 7. Conflicting host-only network

- **Symptom:** preflight reports overlap or management IPs route to another adapter.
- **Likely cause:** `192.168.56.0/24` already belongs to VPN, container, or VirtualBox host-only configuration.
- **Diagnostic:** Linux `ip -4 route`; Windows `Get-NetRoute -AddressFamily IPv4`; `VBoxManage list hostonlyifs`.
- **Corrective action:** choose an unused private CIDR in ignored `.local/classroom.yml`, update management addresses consistently, then reinitialize runtime.
- **Rebuild required:** Recreate/reload VM network adapters; existing disks can remain.

## 8. VM cannot obtain an IP address

- **Symptom:** a future/student DHCP client has no regional address.
- **Likely cause:** wrong internal network name, DHCP service down, or missing Shire relay.
- **Diagnostic:** `vagrant ssh minas-core -c 'systemctl status dnsmasq'`; inspect `ip addr` and `/var/log/dnsmasq-realms.log`.
- **Corrective action:** verify the client and server share the named internal network. Infrastructure VMs are static. Configure the documented relay before expecting remote Shire DHCP.
- **Rebuild required:** No; repair networking and renew the lease.

## 9. SSH timeout

- **Symptom:** Vagrant waits for SSH or Ansible cannot connect.
- **Likely cause:** VM boot failure, host-only conflict, stale key, or guest networking not ready.
- **Diagnostic:** `vagrant status`; `vagrant ssh-config`; VirtualBox console; `ping 192.168.56.10`.
- **Corrective action:** inspect console/log, reload the VM, and remove only stale machine state after confirming the VM identity.
- **Rebuild required:** Usually no; destroy only when state and VM irreconcilably differ.

## 10. Ansible unreachable

- **Symptom:** `UNREACHABLE!` during Stage 6.
- **Likely cause:** stale generated inventory, Vagrant key/port change, stopped VM, or host Ansible missing.
- **Diagnostic:** `vagrant ssh-config`; inspect `.build/ansible/inventory.yml`; `ansible all -i .build/ansible/inventory.yml -m ping`.
- **Corrective action:** rerun deploy with `--resume` to regenerate inventory, verify Ansible 2.16+, and start stopped VMs.
- **Rebuild required:** No.

## 11. DNS failure

- **Symptom:** `shire-server.realms.test` does not resolve.
- **Likely cause:** dnsmasq inactive, routes missing, or client resolver not pointing to Minas.
- **Diagnostic:** `vagrant ssh minas-core -c 'systemctl status dnsmasq; dig @10.10.10.10 shire-server.realms.test'`.
- **Corrective action:** fix dnsmasq syntax/service, verify `10.10.10.10` reachability, and set the intended lab resolver.
- **Rebuild required:** No; reprovision DNS role if needed.

## 12. Routing failure

- **Symptom:** Minas and Shire hosts cannot ping permitted destinations.
- **Likely cause:** missing static route, forwarding disabled, or nftables denial.
- **Diagnostic:** `./realms validate --category networking`; inspect `ip route`, `sysctl net.ipv4.ip_forward`, and `nft list ruleset` in guests.
- **Corrective action:** start `realms-routes.service`, enable forwarding, and correct declared firewall policy—not by changing policy to accept everything.
- **Rebuild required:** No.

## 13. PowerShell execution policy

- **Symptom:** `realms.ps1 cannot be loaded because running scripts is disabled`.
- **Likely cause:** current process policy blocks the local wrapper.
- **Diagnostic:** `Get-ExecutionPolicy -List`.
- **Corrective action:** `Set-ExecutionPolicy -Scope Process Bypass`, then rerun. This expires with the shell.
- **Rebuild required:** No.

## 14. Python not in PATH

- **Symptom:** launcher says Python was not found.
- **Likely cause:** Python omitted from PATH or unsupported version installed.
- **Diagnostic:** `python3 --version` (Linux) or `py --version` (Windows).
- **Corrective action:** install Python 3.11+; on Windows select Add Python to PATH, then recreate `.venv`.
- **Rebuild required:** No.

## 15. Vagrant not in PATH

- **Symptom:** preflight reports Vagrant missing or command not found.
- **Likely cause:** Vagrant is not installed or terminal predates installation.
- **Diagnostic:** `vagrant --version` and inspect PATH.
- **Corrective action:** install from HashiCorp, close/reopen the terminal, and rerun preflight.
- **Rebuild required:** No.

## 16. Stale Vagrant state

- **Symptom:** Vagrant references a VM that no longer exists or reports duplicate definitions.
- **Likely cause:** VM was deleted through VirtualBox instead of `realms destroy`, or repository moved.
- **Diagnostic:** `vagrant global-status --prune`; compare `VBoxManage list vms` with `providers/virtualbox/.vagrant/machines`.
- **Corrective action:** stop, back up needed disks, run `vagrant global-status --prune`, and remove only confirmed stale local state.
- **Rebuild required:** Often yes for deleted VMs; not for retained disks/state that can be reconciled.

## 17. Locked VM

- **Symptom:** `VERR_VMX_IN_VMX_ROOT_MODE`, session locked, or another process owns the VM.
- **Likely cause:** GUI/headless process still active or previous crash.
- **Diagnostic:** `VBoxManage list runningvms`; host process manager; VirtualBox logs.
- **Corrective action:** close VirtualBox GUI sessions, use `./realms stop`, and reboot only if a stale driver lock remains. Do not delete lock files while processes run.
- **Rebuild required:** No.

## 18. Failed or partial provisioning

- **Symptom:** Stage 6 names a host/role; some services work and others do not.
- **Likely cause:** package network interruption, invalid role configuration, or a guest stopped mid-run.
- **Diagnostic:** open the named `.logs/deploy-*.log`; `./realms validate`; rerun the failing Ansible command shown in verbose logs.
- **Corrective action:** repair the stated cause, then repeat the same deploy command with `--resume`. Roles are intended to be idempotent.
- **Rebuild required:** Usually no; destroy only after repeatable provisioning failure is understood.

## 19. Credential file missing

- **Symptom:** `realms credentials` reports no file after deployment.
- **Likely cause:** deployment failed before Stage 7, local artifacts were removed, or command runs from another clone.
- **Diagnostic:** inspect `.state/build.json`, `.logs/`, and `pwd`/`Get-Location`.
- **Corrective action:** resume deployment from the correct repository. Do not invent credentials that differ from guest hashes.
- **Rebuild required:** Reprovision users if credentials were irretrievably deleted.

## 20. Validation or destroy failure

- **Symptom:** validation reports FAIL, or destroy leaves one VM.
- **Likely cause:** unmet student task/service issue; for destroy, locked VM or stale Vagrant ID.
- **Diagnostic:** category validation plus `vagrant status`, `VBoxManage list runningvms`, and the operation log.
- **Corrective action:** repair the specific validation requirement. For destroy, stop locks and retry `./realms destroy`; manually delete only a VM positively identified by Realms name/UUID.
- **Rebuild required:** Validation: no. Destroy: the failed leftover may need manual removal, but other VMs need not be rebuilt.
