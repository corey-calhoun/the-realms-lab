# Realms Micro

Micro is the supported first profile for 8 GiB-class x86-64 hosts. It creates `realms-router`, `minas-core`, and `shire-server`. The router joins internal Minas (`10.10.10.0/24`) and Shire (`10.20.10.0/24`) networks. Management uses host-only `192.168.56.0/24`. Complete mode configures routes, DNS, DHCP scopes, nftables, users, nginx, Samba, and logs. Build mode leaves student networking/service tasks; Guided automates a baseline. Infrastructure is static; the remote DHCP scope needs a relay before future client VMs can obtain leases.
