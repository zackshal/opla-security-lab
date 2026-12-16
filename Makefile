.PHONY: check bpf three-vm clean

CC ?= cc
CLANG ?= clang
BPF_CFLAGS ?= -O2 -g -target bpf

# Fast local check runs the actual XDP C function against deterministic stubs.
check:
	$(CC) -O2 -Wall -Wextra -Werror -Wno-unknown-pragmas -Itests/stubs tests/packet_harness.c -o /tmp/opla-xdp-check
	/tmp/opla-xdp-check
	rm -f /tmp/opla-xdp-check

# Compile the kernel object. Loading it is a separate, explicit lab operation.
bpf:
	mkdir -p release-artifacts
	$(CLANG) $(BPF_CFLAGS) -I/usr/include/$(shell $(CC) -dumpmachine) -c xdp/xdp_ddos_protect.c -o release-artifacts/xdp_ddos_protect.o

# Starts three temporary KVM guests and writes their serial logs under release-artifacts/.
three-vm:
	python3 deploy/three-vm/run.py

clean:
	rm -f release-artifacts/xdp_ddos_protect.o
	-rmdir release-artifacts 2>/dev/null
