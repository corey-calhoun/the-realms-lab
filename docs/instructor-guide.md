# Instructor guide

## Select a mode

Use Build when students must assign addresses, routes, DNS/DHCP, firewall, shares, permissions, connectivity, and diagrams. It creates the VM/adapters and baseline accounts. Guided automates core routes/firewall/users/web/share while leaving selected services/tasks. Complete is for demonstrations, answer-key baselines, or independent practice. Read the exact task map in `labs/<profile>/lab.yml`; do not assume a mode’s name tells every automated item.

## Prepare a class

1. Run preflight on representative hardware and choose Micro for 8 GiB hosts.
2. Run `init`; edit only `.local/classroom.yml`.
3. If policy permits one predictable training password, explicitly enable it in the ignored override. Explain credential risk and rotate between cohorts.
4. Deploy Complete once on instructor hardware, validate, and snapshot `clean-install`.
5. Deploy the intended student mode and issue the task rubric separately.

## Progress without answer disclosure

Use `validate --student-report` for submissions; it hides diagnostic failure detail. Instructors can use category or JSON output privately. Never give students `.build/ansible`, Complete-mode templates, or instructor override files when discovery is graded.

## Reset and collect

Snapshot before each unit. `reset` reprovisions and may overwrite configured services; `restore` returns to a named snapshot; `destroy` removes VMs. Require students to export diagrams, configs permitted by policy, and student reports before reset. Archive only sanitized reports/logs—never credential files.

## Year 1 versus Year 2

Year 1 begins with Build/Guided networking, Linux administration, diagrams, and troubleshooting. The final validated topology becomes the student’s Year 2 foundation. Year 2 identity/security features remain roadmap work; until implemented, add instructor-managed extensions without representing them as repository-supported modes.
