.PHONY: check bpf three-vm clean purge deps-install deps-remove uninstall vm-check vm-init vm-profile-remove vm-up vm-status vm-inventory vm-ssh vm-stop vm-destroy vm-configure vm-unconfigure ansible-check

CC ?= cc
CLANG ?= clang
BPF_CFLAGS ?= -O2 -g -target bpf
VM_CONFIG ?= $(HOME)/.config/opla-security-lab/vms.toml
VM ?=
PLAYBOOK ?= ansible/site.yml
APPLY ?=
ANSIBLE_ARGS ?=

# Fast local check runs the actual XDP C function against deterministic stubs.
check:
	@tmp=$$(mktemp /tmp/opla-xdp-check.XXXXXX); trap 'rm -f -- "$$tmp"' EXIT; \
	$(CC) -O2 -Wall -Wextra -Werror -Wno-unknown-pragmas -Itests/stubs tests/packet_harness.c -o "$$tmp"; \
	"$$tmp"

# Compile the kernel object. Loading it is a separate, explicit lab operation.
bpf:
	mkdir -p release-artifacts
	@if [ -e release-artifacts/xdp_ddos_protect.o ] || [ -e release-artifacts/xdp_ddos_protect.o.opla-owned ]; then \
	  test -f release-artifacts/xdp_ddos_protect.o && ! test -L release-artifacts/xdp_ddos_protect.o && \
	  test -f release-artifacts/xdp_ddos_protect.o.opla-owned && ! test -L release-artifacts/xdp_ddos_protect.o.opla-owned && \
	  grep -qx opla-bpf-object-v1 release-artifacts/xdp_ddos_protect.o.opla-owned || \
	  { echo 'Refusing unmarked existing BPF output.' >&2; exit 2; }; \
	fi
	$(CLANG) $(BPF_CFLAGS) -I/usr/include/$(shell $(CC) -dumpmachine) -c xdp/xdp_ddos_protect.c -o release-artifacts/xdp_ddos_protect.o
	printf '%s\n' opla-bpf-object-v1 > release-artifacts/xdp_ddos_protect.o.opla-owned

# Starts three temporary KVM guests and writes their serial logs under release-artifacts/.
three-vm:
	python3 deploy/three-vm/run.py

# Validate VM-profile parsing and generated SSH/Ansible configuration without booting guests.
vm-check:
	PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v

# Persistent SSH-capable VMs are separate from the disposable measurement run.
vm-init:
	python3 deploy/vms.py init --config "$(VM_CONFIG)"

vm-profile-remove:
	python3 deploy/vms.py profile-remove --config "$(VM_CONFIG)"

vm-up:
	python3 deploy/vms.py up --config "$(VM_CONFIG)"

vm-status:
	python3 deploy/vms.py status --config "$(VM_CONFIG)"

vm-inventory:
	python3 deploy/vms.py inventory --config "$(VM_CONFIG)"

vm-ssh:
	@test -n "$(VM)" || { echo 'Set VM=name (for example VM=sensor)' >&2; exit 2; }
	python3 deploy/vms.py ssh "$(VM)" --config "$(VM_CONFIG)"

vm-stop:
	python3 deploy/vms.py stop --config "$(VM_CONFIG)"

vm-destroy:
	python3 deploy/vms.py destroy --config "$(VM_CONFIG)"

# Guest changes require an explicit APPLY=1 confirmation. The inventory is generated from the saved VM profile.
vm-configure:
	@test "$(APPLY)" = 1 || { echo 'Set APPLY=1 to configure the selected guests.' >&2; exit 2; }
	ansible-playbook -i "$$(python3 deploy/vms.py inventory --config "$(VM_CONFIG)")" -e opla_apply_guest_setup=true $(ANSIBLE_ARGS) "$(PLAYBOOK)"

vm-unconfigure:
	@test "$(APPLY)" = 1 || { echo 'Set APPLY=1 to remove receipt-tracked OPLA guest packages.' >&2; exit 2; }
	ansible-playbook -i "$$(python3 deploy/vms.py inventory --config "$(VM_CONFIG)")" -e opla_remove_guest_setup=true ansible/uninstall.yml

ansible-check:
	ANSIBLE_CONFIG=ansible/ansible.cfg ansible-playbook --syntax-check -i ansible/inventory/localhost.ini ansible/site.yml
	ANSIBLE_CONFIG=ansible/ansible.cfg ansible-playbook --syntax-check -i ansible/inventory/localhost.ini ansible/uninstall.yml

# Installs only the declared Debian prerequisites and records newly installed packages.
deps-install:
	bash deploy/three-vm/dependencies.sh install

# Removes tracked packages only if APT's plan contains no unowned removals.
deps-remove:
	bash deploy/three-vm/dependencies.sh remove

# Deletes only marked run outputs and the generated BPF object.
purge:
	bash deploy/three-vm/purge.sh

# Full uninstall is two explicit, separately confirmed operations.
uninstall:
	$(MAKE) --no-print-directory purge
	$(MAKE) --no-print-directory deps-remove

clean:
	@if [ -e release-artifacts/xdp_ddos_protect.o.opla-owned ]; then \
	  test -f release-artifacts/xdp_ddos_protect.o.opla-owned && ! test -L release-artifacts/xdp_ddos_protect.o.opla-owned && \
	  grep -qx opla-bpf-object-v1 release-artifacts/xdp_ddos_protect.o.opla-owned && \
	  rm -f -- release-artifacts/xdp_ddos_protect.o release-artifacts/xdp_ddos_protect.o.opla-owned; \
	fi
	-rmdir release-artifacts 2>/dev/null

.PHONY: full-live verify-live
SUITE_DIR ?= docs/evidence/full-20261222
export SUITE_DIR

full-live:
	@test "$$LIVE_ACCEPTANCE" = 1 || { echo "Set LIVE_ACCEPTANCE=1 to start isolated guests" >&2; exit 2; }
	@python3 deploy/three-vm/suite.py --run

verify-live:
	@python3 deploy/three-vm/suite.py --verify "$$SUITE_DIR"
	@python3 deploy/extended/test_replay.py
	@python3 deploy/extended/ports.py --verify docs/evidence/ports-20261223

.PHONY: extended-live
extended-live:
	@test "$(LIVE_ACCEPTANCE)" = 1 || { echo "Requires LIVE_ACCEPTANCE=1"; exit 2; }
	@python3 deploy/extended/run.py --run
