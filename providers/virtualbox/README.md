# VirtualBox provider

This provider targets VirtualBox 7+ through Vagrant. Adapter 1 is Vagrant NAT for controlled provisioning, adapter 2 is host-only management, and adapters 3+ are named internal networks. The Vagrantfile aborts if runtime configuration asks for bridged networking or forwarded ports. Run `./realms isolate` after provisioning to disable NAT.
