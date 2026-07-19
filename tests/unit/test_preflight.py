from dataclasses import replace

from realms_lab.preflight import CheckStatus, HostFacts, run_preflight


def healthy_facts() -> HostFacts:
    return HostFacts(
        os_name="Linux",
        architecture="x86_64",
        cpu_cores=8,
        ram_gib=32,
        free_disk_gib=500,
        virtualization=True,
        commands={
            "git": "2.43.0",
            "VBoxManage": "7.1.4",
            "vagrant": "2.4.3",
            "ansible-playbook": "2.17.5",
        },
        host_networks=("192.168.1.0/24",),
    )


def test_healthy_micro_preflight_passes() -> None:
    result = run_preflight(healthy_facts(), lab="realms-micro", management_cidr="192.168.56.0/24")
    assert not result.failures
    assert any(c.status is CheckStatus.PASS for c in result.checks)


def test_missing_virtualization_is_hard_failure_not_forceable() -> None:
    facts = healthy_facts()
    facts = replace(facts, virtualization=False)
    result = run_preflight(facts, lab="realms-micro", management_cidr="192.168.56.0/24")
    failure = next(c for c in result.failures if "virtualization" in c.message.lower())
    assert failure.hard is True


def test_light_warns_on_eight_gib_host() -> None:
    facts = healthy_facts()
    facts = replace(facts, ram_gib=8)
    result = run_preflight(facts, lab="realms-light", management_cidr="192.168.56.0/24")
    assert any(c.status is CheckStatus.WARNING and "16" in c.message for c in result.checks)


def test_management_network_conflict_fails() -> None:
    facts = healthy_facts()
    facts = replace(facts, host_networks=("192.168.56.0/24",))
    result = run_preflight(facts, lab="realms-micro", management_cidr="192.168.56.0/24")
    assert any(
        c.status is CheckStatus.FAIL and "conflict" in c.message.lower() for c in result.checks
    )


def test_occupied_common_lab_port_is_reported_as_warning() -> None:
    facts = replace(healthy_facts(), occupied_ports=(53,))
    result = run_preflight(
        facts,
        lab="realms-micro",
        management_cidr="192.168.56.0/24",
    )
    assert any(c.status is CheckStatus.WARNING and "53" in c.message for c in result.checks)
