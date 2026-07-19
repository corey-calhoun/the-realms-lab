# Linux installation

Primary hosts are Ubuntu 22.04 and 24.04 LTS x86-64.

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip ansible
```

Use Oracle’s current VirtualBox Ubuntu repository instructions at <https://www.virtualbox.org/wiki/Linux_Downloads> when Ubuntu does not provide VirtualBox 7+. Use HashiCorp’s current Vagrant instructions at <https://developer.hashicorp.com/vagrant/install>. Verify, do not assume package versions:

```bash
python3 --version
git --version
VBoxManage --version
vagrant --version
ansible-playbook --version
```

Then clone, `chmod +x realms`, create `.venv`, install `requirements.txt`, and follow README quick start. Add your user to any distribution-required VirtualBox group only according to the package documentation, then sign out/in. Do not run `realms` with sudo; doing so creates root-owned state and uses the wrong VirtualBox profile.
