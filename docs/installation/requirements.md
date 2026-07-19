# Host requirements

## Realms Micro

4 CPU cores, 8 GiB RAM, 100 GiB free SSD, x86-64 hardware virtualization, VirtualBox 7+, Vagrant 2.3+, Python 3.11+, Git, and Ansible 2.16+ on Linux. Three VMs consume about 2.3 GiB assigned RAM; host overhead still matters.

## Realms Light preview

Minimum 4 cores/8 threads, 16 GiB RAM, and 250 GiB free SSD. Recommended 6 cores/12 threads, 32 GiB RAM, and 500 GiB–1 TiB SSD/NVMe. Do not run the four-region profile on an 8 GiB host.

## Firmware and disk

Hardware virtualization must be enabled in BIOS/UEFI. Use SSD storage. The preflight’s 55 GiB critical disk floor cannot be bypassed; profile recommendations include growth, snapshots, and box cache.
