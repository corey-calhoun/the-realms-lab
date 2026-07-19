# Windows installation

1. Verify Micro (4 cores, 8 GiB RAM, 100 GiB SSD) or Light (4c/8t, 16 GiB, 250 GiB SSD) capacity.
2. Task Manager → Performance → CPU must say `Virtualization: Enabled`; otherwise consult the PC vendor for BIOS/UEFI guidance.
3. Install Git, Python 3.11+ (`Add Python to PATH`), VirtualBox 7+, and Vagrant.
4. Clone the repository and enter it.
5. Use `Set-ExecutionPolicy -Scope Process Bypass`; this affects only the current shell.
6. Create `.venv`, install `requirements.txt`, then run `.\realms.ps1 preflight` and `init`.
7. Deploy Micro, validate, inspect status/credentials, stop, and restart using commands in README.

Do not globally disable PowerShell policy. Hyper-V/VBS can conflict with VirtualBox on some systems; preserve security features when possible and use a supported VirtualBox configuration. Native Windows Ansible deployment is not yet release-certified, so treat a preflight Ansible failure as real—not as a warning to bypass.
