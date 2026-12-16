.PHONY: check bpf three-vm clean purge deps-install deps-remove uninstall

CC ?= cc
CLANG ?= clang
BPF_CFLAGS ?= -O2 -g -target bpf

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
