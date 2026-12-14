# OPLA worklog

## Final regression and demonstration delivery — 2026-12-14

- Root cause of the service-process failure was fixture mode `0664` under the
  operator's `umask 002`; `bin/opla-service.py` correctly rejected group/other
  writable adapter code. Production validation was unchanged. Tests now copy
  the fixture into the temporary owner-controlled workspace with mode `0600`;
  regression covers umasks `002` and `022`. Source fixture is `0644`.
- Historical fixture gate recorded 1067 tests/15 skips. The authoritative
  operator baseline is **1068 tests PASS, 0 SKIP**; documentation is checked
  separately in the current working tree.
- Demonstration catalog now maps 20 modules to source, tests, safe material and
  OFFLINE/SYNTHETIC/LIVE NOT TESTED status. PostgreSQL operator evidence is
  stateful (`db_customers`, `online,recovery`, ~156 MiB data directory) and is
  preserved as a backup/ownership prerequisite.

## Final engineering gate — 2026-12-14

- Added fail-closed rejection of symlinked scenario report directories and
  parent-path symlinks, with directory-FD publication and regression tests;
  targeted scenario tests: 12/12 PASS.
- Static architecture review recorded Debian 12 image/host paths versus Debian
  13 security-node deployment, `ens3` defaults versus current `ens1`, and the
  two telemetry deployment contexts. No live refactor was applied.
- Intermediate `make ci-offline`: exit 0, 1065 tests, 14 skips; superseded by
  the fixture/umask hardening gate above. Kernel verifier, KVM, live services
  and dashboard remain NOT RUN.

## Final acceptance verification — 2026-12-13

- Branch `development/autonomous-offline`, base `e3a6bee`; pre-existing dirty
  tree preserved. `zlab context` was unavailable because its state database could
  not be opened from the sandbox.
- `python3 .agent-kit/v2/check.py --repo .`: PASS; LIVE declaration BLOCKED.
- `make ci-offline`: PASS; 1057 tests, 14 skips; documentation checker 68 Markdown,
  188 links, 29 CLI examples, 0 errors.
- No VM, libvirt, host network, BPF, live service, external service or attack
  scenario was run. Final report: `docs/FINAL_ACCEPTANCE_REPORT.md`.

## Follow-up verification — 2026-12-10

- Branch: `development/autonomous-offline`; base revision: `e3a6bee`; working
  tree contains pre-existing and current uncommitted project changes.
- `make docs-offline-report` completed and regenerated the factual
  `release-artifacts/offline/OPLA_Offline_Verification_2026-12-10.docx` and
  `.pdf` for Шалашов Захар Константинович.
- SEC-FIX-08 offline review completed after fixes to trusted object ownership,
  declared-only replacement tree and explicit build/receipt paths.
- `make ci-offline`: PASS, 1055 tests, 14 skips; documentation checker: 63
  Markdown files, 188 local links, 29 CLI examples, 0 errors.
- Structural check: PASS with LIVE declaration BLOCKED. No host, VM, network,
  BPF attach, kernel verifier or external service was run.
- `make acceptance-check`: controlled `BLOCKED`, exit 2, with
  `execution_performed=false`; live criteria remain `NOT TESTED`.
- `zlab context` and persistent `zlab note` could not initialize because the
  sandbox exposes `/home/k3rnel_co0n/.local/state` read-only; the limitation is
  recorded in `.agent-kit/STATE.md`.
- Independent documentation/evidence review first found a stale current-manifest
  hash and stale active-task wording; both were corrected. Recheck: all 9 current
  manifest hashes PASS, documentation checker PASS, no live execution.

## Session

- Date: 2026-11-08
- Branch / HEAD: `main` / `e4f2f7de3c19205fb4dbbdbe736720f04e3f4cdf`
- Working tree status: pre-existing untracked `OPLA_Codex_Starter.zip`; project changes listed below
- Scope / phase: Phase 0 baseline and Phase 1 offline P0/P1 live-acceptance correctness

## Verified findings

| ID | Status | Evidence | Impact |
|---|---|---|---|
| P0-01 | CONFIRMED | `ci/live/lib/lifecycle.sh`; `bin/opla-cli.py:COMMANDS` | `ready/start/stop --lab` are rejected by the CLI |
| P0-02 | CONFIRMED | `ci/live/lib/common.sh`; `ci/live/cleanup-stale-labs.sh` | Wrong delete confirmation and masked cleanup failures |
| P0-03 | CONFIRMED | `ci/live/lib/lifecycle.sh` | Failed create selected the last listed lab |
| P0-04 | CONFIRMED | `ci/live/lib/preflight.sh` | `%q` output was not JSON |
| P0-05 | CONFIRMED | `cloud-init/*.yaml`, `ci/live/lib/evidence.sh` | Root SSH was disabled; evidence was silently empty; lab path was wrong |
| P1-01 | CONFIRMED / FIXED OFFLINE | `xdp/xdp_ddos_protect.c: syn_windows` | Ordinary hash state could permanently reject new sources at capacity |
| P1-02 | CONFIRMED / FIXED OFFLINE | `bin/prepare-image.sh` | Backports target was used without declaring the guest repository |
| P1-03 | CONFIRMED / FIXED OFFLINE | `bootstrap.sh` | Default base-image URL uses mutable `bookworm/latest`; pinned SHA-512 now gates publication |
| P1-04 | NOT REPRODUCED IN ACTIVE PATH | `monitoring/bridge.py`, `monitoring/local-bridge.py`, `tests/test_monitoring.py` | Host-side collector has durable bounded outbox/retry; guest-local collector is the Ansible systemd path, not an unused duplicate |
| P0-06 | CONFIRMED / FIXED OFFLINE | `ci/live/run-live-acceptance.sh`, `ci/live/lib/evidence.sh` | Final evidence verification and hash generation were masked with `|| true`, allowing a blocked evidence set to return success |
| P0-07 | CONFIRMED / FIXED OFFLINE | `ci/live/run-live-acceptance.sh`, `ci/live/README.md` | `OPLA_DRY_RUN=1` still entered host probes and then failed without a synthetic result |
| P0-08 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py` | Artifact paths were not constrained to the output tree and mandatory snapshots were not checked |
| P0-09 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py` | Mandatory evidence files could exist without corresponding hash records or size validation |
| P0-10 | CONFIRMED / FIXED OFFLINE | `ci/live/cleanup-stale-labs.sh`, `bin/create-lab.sh` | Stale cleanup filtered by an unused prefix although lab IDs are random; env prefix was also treated as regex |
| P0-11 | CONFIRMED / FIXED OFFLINE | `bin/control.sh`, `bin/cleanup-lab.sh` | Direct legacy `down`/cleanup bypassed the ownership-aware delete workflow and masked resource-stop errors |
| P0-12 | CONFIRMED / FIXED OFFLINE | `bin/lab-cli.py`, `bin/control.sh`, `bin/versions.sh`, `bin/observability-up.sh`, `Makefile` | Operations silently fell back to the latest lab when explicit selection was absent |
| P0-13 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/common.sh`, `ci/live/lib/lifecycle.sh`, `tests/test_ci_live_contracts.py` | Mandatory capture commands masked failures; non-empty stderr could be mistaken for valid evidence |
| P0-14 | CONFIRMED / FIXED OFFLINE | `monitoring/manage.sh`, `ci/live/lib/common.sh`, `tests/test_opla_lab_cli.py` | Direct monitoring lifecycle silently selected `latest`; live cleanup did not bind monitoring stop to the verified lab |
| P0-15 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Evidence verifier accepted hardlinks, allowing an out-of-tree inode to be represented as output-local evidence |
| P0-16 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Verifier trusted manifest evidence status without validating the mandatory evidence-status file or client-probe file type |
| P0-17 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Client continuity verifier counted string/container length instead of requiring a samples list |
| P0-18 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Malformed manifest structures could crash verifier with traceback instead of producing a controlled BLOCKED result |
| P0-19 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Incomplete step records could still trigger verifier exceptions while checking required steps |
| P0-20 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/common.sh`, `tests/test_ci_live_contracts.py` | Cleanup continued to delete a lab after monitoring stop failure |
| P0-21 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Verifier accepted weak manifest identity fields without applying schema patterns |
| P0-22 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Symlinked `OUTPUT_DIR` could make an external directory the accepted evidence root |
| P0-23 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/common.sh`, `tests/test_ci_live_contracts.py` | Live runner wrote into a symlinked `OUTPUT_DIR` before the verifier could reject it |
| P0-24 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Verifier accepted arbitrary non-empty preflight content without parsing required fields |
| P0-25 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Verifier accepted non-JSON bpftool snapshots as non-empty evidence |
| P0-26 | CONFIRMED / FIXED OFFLINE | `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Verifier checked preflight field presence but not KVM/tool/sudo/network gates or resource thresholds |
| P1-05 | CONFIRMED / FIXED OFFLINE | `bin/opla-automation.sh`, `bin/opla-acceptance-check.py`, `tests/test_opla_acceptance_check.py`, `tests/test_opla_automation_probe.py` | Automation and read-only acceptance checker depended on a session-specific `/tmp` Ansible virtualenv path |
| P1-06 | CONFIRMED / FIXED OFFLINE | `docs/*.md`, `docs/evidence/*`, `docs/figures/*`, `tools/check-documentation.py` | Published documentation contained 68 broken local-link errors and referenced absent guides/evidence/diagrams |
| P1-07 | CONFIRMED / FIXED OFFLINE | `Makefile`, `tests/test_make_check_contract.py` | `make check` did not execute the repository's documentation link and CLI-example checker |
| P0-27 | CONFIRMED / FIXED OFFLINE | `xdp/lib.sh`, `tests/test_dual_nic_topology.py` | Direct XDP-family helpers silently resolved an unspecified lab through `state.py --latest` |
| P0-28 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/lifecycle.sh`, `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Acceptance could continue after activation failure because the command was masked and the step was not mandatory |
| P1-08 | CONFIRMED / FIXED OFFLINE | `docs/live-acceptance-runbook.md`, `docs/portfolio.md`, `docs/evidence/local-verification-2026-10-31.md` | CI/PDF tooling referenced absent public documents; private teacher key remains intentionally external |
| P1-09 | CONFIRMED / FIXED OFFLINE | `ci/live/README.md`, `docs/live-acceptance-runbook.md` | Documentation still described activation failure as a harmless Zabbix `SKIPPED` result after activation became fail-closed |
| P0-29 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/preflight.sh`, `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Preflight omitted host tools required by image preparation, lifecycle, SSH evidence and Docker monitoring |
| P0-30 | CONFIRMED / FIXED OFFLINE | `ci/live/lib/preflight.sh`, `ci/live/verify-evidence.py`, `tests/test_ci_live_contracts.py` | Preflight checked `docker` but not `docker compose`, which monitoring actually invokes |
| P1-10 | CONFIRMED / FIXED OFFLINE | `bin/opla-lab-activate.sh`, `Makefile`, `docs/zabbix-guide.md`, `tests/test_opla_lab_cli.py` | Activation had no independent monitoring opt-out despite monitoring being optional |
| P1-11 | CONFIRMED / FIXED OFFLINE | `monitoring/alerts_service.py`, `tests/test_alerts_service.py` | Notification unit installation could follow a pre-existing symlink during `write_text` |
| P1-12 | CONFIRMED / FIXED OFFLINE | `monitoring/manage.sh`, `Makefile`, `bin/opla-cli.py`, `tests/test_opla_lab_cli.py`, `tests/test_opla_unified_cli.py` | Global monitoring shutdown stopped every lab collector and the shared Zabbix/PostgreSQL stack without an explicit global confirmation |

## Changes

| File | Change | Reason |
|---|---|---|
| `ci/live/lib/lifecycle.sh` | Use actual CLI forms, exact create receipt, exact `LAB_DIR` | Prevent mismatched calls and unrelated-lab fallback |
| `ci/live/lib/common.sh` | Make cleanup failures observable and stop before delete on stop failure | Preserve ownership and fail closed |
| `ci/live/cleanup-stale-labs.sh` | Match CLI confirmation and refuse delete after failed stop | Safe manual recovery |
| `ci/live/lib/preflight.sh` | Encode with Python `json.dumps` | Produce valid JSON |
| `ci/live/lib/evidence.sh` | Use `/var/lib/opla/$LAB_ID`, `student` + `sudo -n`, and status file | Align provisioning and mark missing mandatory evidence |
| `ci/live/verify-evidence.py` | Block incomplete mandatory evidence | Prevent false PASS |
| `ci/live/run-live-acceptance.sh` / `ci/live/lib/evidence.sh` | Propagate verifier and hash-generation failures | Make evidence acceptance fail closed |
| `ci/live/run-live-acceptance.sh` / `ci/live/README.md` / `tests/test_ci_live_contracts.py` | Make dry-run non-invasive and explicitly `BLOCKED` | Prevent accidental host probes and false expectations from a simulation |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Reject traversal/symlink artifacts and require non-empty host/VM evidence | Prevent out-of-tree hashing and incomplete acceptance reports |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Require complete unique artifact index with matching sizes and hashes | Prevent untracked mandatory evidence from bypassing integrity checks |
| `ci/live/cleanup-stale-labs.sh` / `ci/live/README.md` / `tests/test_ci_live_contracts.py` | Require one exact lab ID and stop-before-delete | Prevent ambiguous stale-lab selection and regex-driven cleanup |
| `bin/control.sh` / `bin/cleanup-lab.sh` / `tests/test_creation_failure_guard.py` | Disable direct legacy destructive entrypoints | Ensure all deletion goes through the verified secure-delete path |
| `bin/lab-cli.py` / `bin/control.sh` / `bin/versions.sh` / `bin/observability-up.sh` / `tests/test_opla_lab_cli.py` | Require explicit selection or `LAB_DIR`; retain `select latest` only as an explicit action | Prevent stop/XDP/SSH/observability operations from targeting an unrelated latest lab |
| `ci/live/lib/common.sh` / `tests/test_ci_live_contracts.py` | Propagate mandatory capture failures; leave optional capture opt-out explicit | Prevent command errors written to evidence files from satisfying non-empty evidence checks |
| `monitoring/manage.sh` / `ci/live/lib/common.sh` / `tests/test_opla_lab_cli.py` | Require explicit `LAB_DIR` and pass the verified lab path to monitoring stop | Prevent monitoring lifecycle and cleanup from targeting an unrelated latest lab |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Require single-link regular artifact files | Prevent hardlinked external content from entering the accepted evidence tree |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Parse and reconcile `evidence-status.json`; reject unsafe client-probe paths | Prevent manifest/status divergence and untrusted client evidence reads |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Require client continuity samples to be a JSON list | Prevent malformed evidence from satisfying the minimum sample count |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Validate manifest object, steps and core field types before traversal | Keep malformed acceptance input fail-closed with machine-readable BLOCKED output |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Validate complete step records and reject duplicate step names | Prevent malformed or ambiguous lifecycle results from reaching acceptance checks |
| `ci/live/lib/common.sh` / `tests/test_ci_live_contracts.py` | Refuse delete after monitoring stop failure, after attempting lab stop | Prevent deletion while a lab-bound collector may still be active |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Validate schema version, platform, commit digest, lab ID and scenario | Prevent acceptance evidence from being bound to ambiguous or forged run identity |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Require a real non-symlink output root before reading or hashing evidence | Prevent an external directory from being treated as the acceptance output tree |
| `ci/live/lib/common.sh` / `tests/test_ci_live_contracts.py` | Reject symlink/non-directory `OUTPUT_DIR` before creating acceptance subdirectories | Prevent live runner writes outside the intended output tree |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Parse preflight JSON and require its core host/tool measurements | Prevent malformed preflight content from satisfying acceptance evidence |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Parse all mandatory bpftool before/after snapshots as JSON | Prevent text/error output from satisfying kernel evidence requirements |
| `ci/live/verify-evidence.py` / `tests/test_ci_live_contracts.py` | Enforce preflight gate values and RAM/disk thresholds | Prevent a failed host preflight from being represented as acceptance-ready evidence |
| `tests/test_ci_live_contracts.py` | Add offline regression contracts | Cover P0 behavior without a live host |
| `xdp/xdp_ddos_protect.c` | Use `BPF_MAP_TYPE_LRU_HASH` for source windows | Bound source state with kernel eviction |
| `bin/source-map.py` / `tests/test_xdp_scan_policy.py` | Document and test LRU behavior | Keep runtime evidence and source contract aligned |
| `docs/examples/lifecycle-offline-pass.json` | Restore deterministic offline acceptance fixture | Make the existing lifecycle acceptance test runnable |
| `bin/prepare-image.sh` / `tests/test_opla_image_dependencies.py` | Declare Bookworm backports before package installation | Make the Suricata dependency source explicit |
| `bootstrap.sh` / `tests/test_bootstrap_contract.py` | Pin the reviewed Debian cloud-image SHA-512 and persist provenance | Prevent mutable `latest` content from silently entering the lab |
| `docs/*.md`, `docs/user-guide/*.md` | Restore source-backed runtime, platform, readiness, architecture and metrics contracts | Keep static audit and documentation gates executable without claiming live readiness |
| YAML-dependent `tests/test_*.py` | Convert unavailable PyYAML imports into explicit skips; keep Suricata tests selectively skipped | Make offline discovery deterministic while preserving fail-closed production imports |

## Validation

- `bash -n ci/live/lib/{common,lifecycle,preflight,evidence}.sh ci/live/cleanup-stale-labs.sh` — PASS.
- `python3 -m unittest -v tests.test_ci_live_contracts tests.test_opla_unified_cli tests.test_cli_create_interactive tests.test_secure_lab_delete` — PASS, 39 tests.
- Latest `tests.test_ci_live_contracts` run — PASS, 8 tests, including executable failed-stop/no-delete cleanup behavior.
- `python3 -m unittest -v tests.test_xdp_scan_policy tests.test_xdp_fingerprint tests.test_scan_detector` — PASS, 63 tests.
- `make acceptance-offline` — PASS, 67 tests, 2 explicitly skipped because `yaml`/PyYAML is unavailable. No package installation or network access was attempted.
- `python3 -m unittest -v tests.test_monitoring tests.test_monitoring_purge` — PASS, 37 tests, 2 socket tests skipped by environment policy.
- `python3 -m unittest -v tests.test_bootstrap_contract` — PASS; digest format and fail-closed gate verified.
- `python3 -m py_compile ...` — PASS; generated caches were removed after validation.
- `python3 -m unittest -v tests.test_ci_live_contracts tests.test_xdp_scan_policy tests.test_opla_image_dependencies tests.test_bootstrap_contract` — PASS, 44 tests.
- Full `make check` — PASS after P1-11, 919 tests, 40 explicit skips. It now also runs the documentation gate: 59 Markdown files, 173 local links, 29 CLI examples, 0 errors. Skips are PyYAML-dependent modules and sandbox-denied AF_UNIX runtime tests; no live claim is made.
- `make ci-offline` — PASS: platform contract (31 tests), lifecycle acceptance (101 tests, 11 skips), full check (897 tests, 40 skips), packet harness and static checks.
- Latest live-contract regression — PASS, 9 tests; verifier/hash failures are no longer masked.
- `python3 -m unittest -v tests.test_lifecycle_client_continuity` — PASS, 35 tests, 10 explicit PyYAML-dependent skips; direct root invocation is now supported.
- `python3 -m unittest -v tests.test_lifecycle_operations` — PASS, 22 tests; lifecycle sibling imports now work from the repository root.
- `make acceptance-check` — expected BLOCKED, read-only source/fixture preflight; no execution performed. Static contracts pass, while physical host, guest inventory, Ansible environment, known hosts and live components remain untested or unavailable.
- Re-ran `make acceptance-check` on 2026-11-08 — exit 2 as designed; `execution_performed=false`, source contracts PASS, overall status BLOCKED. No VM, SSH, sudo, network or lifecycle action was performed.
- P1-05 validation — `bash -n bin/opla-automation.sh` and 11 targeted acceptance/automation tests PASS; the default is now `$HOME/.local/share/opla-acceptance/ansible-venv`, with `OPLA_ANSIBLE_VENV` preserved as an explicit override.
- P1-06 validation — `python3 tools/check-documentation.py` PASS: 56 Markdown files, 173 local links, 29 CLI examples, 0 errors. `tools/make-figures.py` was not runnable because optional Pillow is unavailable; the two required SVG source diagrams were restored directly and no network/package installation was attempted.
- P1-07 validation — `make check` now includes the documentation gate; the Makefile contract regression was added.
- Aggregated `make ci-offline` — PASS after P1-11: platform contract 31 tests, lifecycle acceptance 101 tests (11 skips), full check 919 tests (40 skips), packet/static checks and documentation gate; kernel verifier, KVM and live Zabbix remain explicitly NOT RUN.
- Re-ran `make ci-offline` on 2026-11-08 after resuming the active goal — PASS: platform 31 tests, lifecycle 101 tests (11 skips), full suite 919 tests (40 skips), packet/static checks and documentation gate; runtime-only checks remain explicitly NOT RUN. `git diff --check` also passes.
- Additional static validation on 2026-11-08 — PASS: `bash -n` across 39 shell scripts and Python `compileall` across runtime/test packages; generated `__pycache__` directories were removed afterward.
- P0-27 validation — `xdp/lib.sh` now fails closed with exit 2 when `LAB_DIR` is absent; a subprocess regression verifies the runtime behavior and explicit-lab readiness tests remain covered.
- P0-28 validation — activation failure is no longer masked; `lab_activate` is a mandatory verifier step and has an offline contract regression.
- P1-08 validation — documentation checker PASS after restoring the three public documents; `docs/teacher-key.md` remains intentionally absent/private.
- P1-09 validation — live README and acceptance runbook now state the actual fail-closed activation contract; no runtime action performed.
- P0-29 validation — preflight and verifier now share an expanded required-tool gate; failed-tool regression fixture updated, with no host probes performed.
- P0-30 validation — preflight emits and verifier requires `docker_compose=ok`; offline failed-gate coverage remains active.
- P1-10 validation — activation defaults to monitoring enabled and accepts only explicit `OPLA_ENABLE_MONITORING=0|1`; no monitoring services were started.
- P1-11 validation — atomic unit writer regression replaces a symlink without modifying its target; systemd and SMTP were not invoked.
- P1-12 validation — `monitoring-down` and `lab-stack-down` require `I_UNDERSTAND_GLOBAL_MONITORING_DOWN` before any stop; 34 targeted CLI/selection tests and full `make check` (921 tests, 40 skips) pass. No monitoring or lab service was stopped.
- P1-12 fail-closed smoke — `make monitoring-down` without confirmation and `make lab-stack-down CONFIRM_GLOBAL=wrong` both returned 2 before invoking Docker, systemd, sudo or lab lifecycle; no host state changed.
- Backup/cleanup boundary audit on 2026-11-08 — no new confirmed bypass found; VM backup/restore, creation rollback and offline prune targeted tests pass (16 tests), with symlink, active-guest and confirmation guards covered. No disk or host resource was changed.
- Notification module validation — `tests.test_alert_delivery` and `tests.test_operations` PASS, 45 tests with 6 environment/dependency skips; SMTP, Zabbix API and systemd user service were not invoked.

## Not tested / blocked

- PyYAML-dependent tests now report explicit SKIPPED when the optional offline dependency is unavailable; production entry points still fail closed when YAML parsing is required.
- `OPLA_DRY_RUN=1 ci/live/run-live-acceptance.sh` — PASS as a safety contract: no host/lifecycle probes, synthetic manifest, verifier result `BLOCKED` with exit 2.
- Live acceptance, sudo, host networking, KVM, VM lifecycle, SSH guests and attack traffic were not run.

## Safety checks

- Host networking unchanged.
- No real VM or lab deletion.
- No secrets exposed.
- No commit/push performed.

## Follow-up verification — 2026-12-07

- Current public `HEAD`: `e3a6bee`; local `main` and `origin/main` are aligned.
- `make ci-offline` — PASS: 1034 tests, 14 explicit skips; no live host, KVM,
  VM, SSH, attack traffic or Zabbix runtime was used.
- Documentation gate in the working tree — PASS: 59 Markdown files, 163 local
  links, 29 CLI examples, 0 errors.
- Documentation gate from a clean `git archive HEAD` — PASS: 54 Markdown files,
  156 local links, 29 CLI examples, 0 errors. This confirms that untracked
  internal verification files are not required by the public tree.
- External ChatGPT conversation link remains inaccessible through available
  connectors; no requirements from it were inferred or fabricated.

## Backup & Restore LIVE acceptance — 2026-12-13

Финальный bundle `final-20261213T145739Z` и recheck log проверены по SHA256:
final evidence 4/4, console logs 2/2, cold backup 12/12. Подтверждены restore
boot/isolation, PostgreSQL restore, row counts 2/2/11, loopback HTTP 200/10703,
cluster stop и shutdown. Направление закрыто PASS; полное сравнение строк и
ACL/owners остаются NOT TESTED. Исходная VM RUNNING, restore VM SHUT_OFF.

## Next action / approval needed

## Package readiness checkpoint — 2026-12-14

Оператор подтвердил `GITHUB_PUBLICATION=PASS` для ветки
`development/autonomous-offline`, HEAD `a8dac168dc218bd12fd035a7153bb2e2baba48e2`.
APT simulation: 133 new, 0 upgraded, 0 removed; iproute2/nftables уже
установлены. Docker Compose в simulation не входил. Capacity recorded as host
34 GiB/root, VM storage 32 GiB, guest root free 5.3 GiB and RAM 3.5 GiB.
Package delivery is NOT TESTED; installation NOT STARTED.

## Feature freeze / release acceptance — 2026-12-14

Feature freeze enabled: only confirmed defect fixes, testing, evidence and
documentation updates are allowed. Current HEAD is `e6866b0`; published commits
are `d24468c`, `a8dac16`, `e6866b0`. Compose-inclusive estimate is 134 packages,
239.12 MiB download, 1266.36 MiB installed and 1505.48 MiB combined. Container
images are excluded. Guest reserve estimate is 3.83 GiB with archives or 4.06
GiB without archives; 2 GiB minimum reserve remains owner-confirmed criterion.

## Next action / approval needed

## Defensive LIVE readiness — 2026-12-14

Статически сопоставлены `ansible/site.yml`, image preparation, Compose и оба
telemetry context. Подготовлен единый безопасный handoff: package delivery,
data-interface ownership, Apache/nginx port decision, bounded fixtures и
rollback. Реальные defensive receipts отсутствуют; FULL LIVE остаётся BLOCKED.

## Next action / approval needed

- Review the offline patch, then explicitly approve a dedicated-host live acceptance run with preflight and evidence retention policy.

## Acceptance execution — 2026-12-14

Безопасные gates: `monitoring/compose.yaml` YAML parse PASS, exit 0;
`docker compose version` FAIL, exit 1 (Compose plugin отсутствует); package
provenance manifest отсутствует; live manifest BLOCKED, 0 artifacts.
`python3 -m unittest -v tests.test_monitoring tests.test_suricata_launcher` —
32 tests, 2 environment skips, exit 0. Это synthetic/offline evidence, не LIVE
acceptance; package delivery/install и component receipts не подтверждены.

## Final release orchestration — 2026-12-14

Current HEAD `7a8baa7e59764a90ddddc1da923a954d37b14061` verified on the published
branch. External REC-01 terminal log/MKV were found and SHA-256 verified; they
remain outside Git. No additional component PASS was inferred. Package manifest,
REC-02…REC-06 and defensive LIVE receipts remain blocked.

## Owner-approved Wave 1 — 2026-12-14

Four real read-only agents completed Wave 1. DevOps rejected a verified package
manifest claim; Security recorded unpinned HTTP backports and live isolation/
port ownership blockers; Architect confirmed Compose internal PostgreSQL and
distinct telemetry contexts; QA identified safe scenario/fixture checks and did
not run live actions. No package was downloaded or installed.

## Host Zabbix observation — 2026-12-14

Operator terminal evidence reports Docker/containerd/Apache2/PostgreSQL active,
33 GiB host storage available, Zabbix server/sender 7.0.22, local HTTP 200 and
API 7.0.22. Running containers are Greenbone, not OPLA Compose; host 10051 is
bound to all addresses. Recorded as HOST OBSERVED/OPERATOR VERIFIED only; guest
Zabbix, synthetic metric, dashboard/history and container provenance remain
NOT TESTED.

## Wave 2 evidence reconciliation — 2026-12-14

Read-only reconciliation confirmed branch/origin HEAD `a636624`. Existing
staging and untracked evidence were preserved. Docker CLI is available, but
`docker compose version` exits 1; no image pull or deployment was attempted.
Greenbone containers are separate from OPLA Compose. Host Zabbix 7.0.22 HTTP/API
results remain HOST OBSERVED/OPERATOR VERIFIED; OPLA Compose storage, provenance,
isolation and target guest receipts remain NOT TESTED/BLOCKED.

## Wave 3 offline provisioning readiness — 2026-12-14

Four real agents completed read-only review. DevOps: package and image acceptance
criteria recorded; Compose runtime remains unavailable. Security: mutable image
tags, unpinned HTTP backports, all-address 10051 and unresolved ownership are
blockers. Architect: preserve PostgreSQL/Apache2/Exim4/Greenbone and choose one
telemetry context; separate monitoring host/volume is the non-disruptive option.
QA: structural/docs/fixture checks PASS; evidence verifier correctly BLOCKED.
No live operation or package/image transfer occurred.

## Wave 3.2 architecture decision — 2026-12-14

Created ADR-001 for the provisionally selected dedicated monitoring host. It
defines proposed 4 vCPU/8 GiB/80 GiB capacity, persistent storage, provenance,
ownership, isolation, telemetry, backup and rollback gates. No implementation
approval or installation authorization was inferred.

## Wave 3.3 operator architecture approval — 2026-12-14

The operator approved ADR-001 and selected the existing verified `opla-runtime`
VM as the monitoring target; the separate-monitoring-host direction is
superseded for this release. Architecture status is APPROVED and target
identity/inventory are OPERATOR VERIFIED. Readiness remains NOT TESTED;
implementation and installation remain unauthorized.
2026-12-13 LIVE-RECEIPT-RECONCILIATION: accepted operator receipts without
rerunning successful checks. Guest Compose Docker 26.1.5/Compose 2.26.1-4 is
healthy, web/API returned 200/7.0.19, provisioning created 49 items, and
`monitoring/local-bridge.py --once` exited 0 with a snapshot in
`/var/log/opla/events.jsonl`. XDP is still `loaded=0, mode=off`; Suricata is
absent; nginx remains untested because Apache2 owns TCP/80. Manifest and
acceptance matrix were reconciled; FULL LIVE remains BLOCKED.

2026-12-14 EXISTING-RUNTIME-ZABBIX-RECEIPT: operator-authenticated read-only
acceptance passed. Zabbix 7.0.19, host shalashovzk/10673, existing OPLA
dashboard 5 pages, and three sequential HTTP history values at 5-second
intervals were confirmed. No dashboard recreation was performed; password was
not persisted. Evidence: `release-artifacts/evidence/zabbix-dashboard-history-20261214.json`.
