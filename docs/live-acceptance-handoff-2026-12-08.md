# LIVE acceptance handoff

**Current status:** `BLOCKED` / `NOT TESTED`. This document is a preparation
checklist, not authorization and not evidence of a live run.

## Required inputs before any operation

The operator must attach all of the following to the acceptance record:

1. Owner-approved dedicated-host identifier and scope.
2. Fresh read-only host-admission report bound to machine identity.
3. Explicit resource, network and operation allowlist.
4. Stop criteria, rollback owner and recovery order.
5. Original technical assignment and project passport, or a written decision
   that acceptance is limited to currently verified source contracts.
6. Checkout revision and SHA-256 values for the exact artifacts under test.
7. Isolated guest inventory, known-hosts and approved Ansible environment.

The repository declaration [LIVE_SCOPE.json](../.agent-kit/LIVE_SCOPE.json) is
currently `approved: false` with no host, resources, operations, limits or
rollback record. It is not a permission grant and must not be edited as a
substitute for approval.

The operator subsequently reported `opla-runtime` running on `qemu:///system`
with `virbr78`, host `192.168.78.1/24`, guest `192.168.78.10/24`, `ens1` and
previous SSH-key success. These statements require a current timestamped host
manifest and do not authorize execution or replace the historical `virbr77`/
`ens3` records.

## Bounded sequence after approval

1. Export and independently verify host admission.
2. Run `make acceptance-check`; stop if it returns `BLOCKED`.
3. Record the exact `OUTPUT_DIR`, lab ID, revision and source hashes.
4. Run the approved live acceptance command once.
5. Preserve manifest, verification, logs, receipts and hashes before cleanup.
6. Verify XDP identity/attachment, management/data isolation, Suricata/nginx,
   client continuity, monitoring delivery and recovery independently.
7. On failed, unknown or contradictory evidence, stop and retain resources for
   reconciliation. Do not retry destructive cleanup blindly.
8. Perform cleanup only through the verified exact lab identity and record the
   cleanup result separately from experiment results.

## Mandatory acceptance outcomes

Each criterion must be assigned `PASS`, `FAIL`, `PARTIAL`, `NOT TESTED` or
`BLOCKED` with command output and artifact hashes. Offline tests and fixture
results may support source-contract readiness, but cannot be promoted to live
acceptance. No public target, external service, unrestricted sudo, VM or network
operation is authorized by this handoff document.

## Current evidence

- [offline evidence manifest](evidence/offline-session-2026-12-08.json)
- [offline verification report](report-offline-verification-2026-12-08.md)
- [live runbook](live-acceptance-runbook.md)
- [host admission contract](host-admission.md)
- [requirements traceability](requirements-traceability.md)
