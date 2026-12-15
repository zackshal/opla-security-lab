# OPLA tasks

OPLA-SEM-CI (Codex). Сборка учебного архива зависит от portable, configuration
и bpf-build. Локально проверяется целостность архива. GitLab pipeline обновлённой
ревизии и полноценная live-приёмка ожидают отдельного запуска.

OPLA-NOTIFY-07 (Codex, offline PASS, live NOT TESTED). Зависимость —
установленный образ receiver. Проверены фильтр Action, две фазы и очистка
в tests/test_zabbix_notifications_acceptance.py. Для live нужны две
связанные с alert.get квитанции и успешная очистка.

## RELEASE_ACCEPTANCE_MODE

FEATURE FREEZE active for the current release: no new modules, CLI commands,
architecture entities, skills, hooks, subagents or optional refactors. Only
confirmed defect fixes, evidence collection, testing and documentation updates
are permitted.

## Active

- CURRENT-CYCLE-RESULT: `OFFLINE_ACCEPTANCE=PASS`;
  `COMPONENT_FUNCTIONAL_ACCEPTANCE=PASS` в пределах выполненных проверок;
  `FULL_LIVE_ACCEPTANCE=BLOCKED`. Полная многомашинная полигонная приёмка —
  отдельный незавершённый эксплуатационный этап.

- FINAL_LIVE_ACCEPTANCE-2026-12-13: correlation/incident processing completed
  on safe synthetic data (29 correlator tests PASS; 28 service-process tests
  PASS; zero failures/errors/skips). Existing `ci/live/verify-evidence.py`
  returned BLOCKED because the mandatory preflight, lifecycle, before/after and
  client-continuity bundle is absent. FULL_LIVE_ACCEPTANCE remains BLOCKED.

- WAVE-3.3-MONITORING-PLACEMENT-2026-12-14: operator approved ADR-001 and
  selected the existing verified `opla-runtime` VM. The separate-monitoring-host
  direction is superseded for this release. Target identity/inventory are
  operator-verified; readiness, package delivery and installation remain
  untested/unauthorized.

- ACCEPTANCE-EXECUTION-2026-12-14: local safe checks completed. Compose YAML
  parse PASS (exit 0); Docker Compose command unavailable (exit 1); package
  provenance manifest absent; live manifest BLOCKED with 0 artifacts. Synthetic
  monitoring/Suricata contracts: 32 tests, 2 environment skips, exit 0.
  Runtime installation and LIVE receipts remain blocked.

- PACKAGE-PROVENANCE-2026-12-14: host apt metadata manifest created at
  `docs/evidence/package-readiness-manifest-20261214.json`. Candidate metadata
  is PARTIAL only; `.deb` artifacts, dependency closure, SBOM and delivery are
  not verified. Docker Compose plugin has no candidate.

- HOST-ZABBIX-OBSERVATION-2026-12-14: operator verified host Zabbix 7.0.22
  service, local HTTP 200 and API 7.0.22; Docker storage has 33 GiB available.
  Greenbone containers are not OPLA Compose. Guest Zabbix, synthetic metric,
  dashboard/history and container image provenance remain NOT TESTED; port 10051
  exposure on 0.0.0.0 requires isolation review.

- WAVE-2-EVIDENCE-RECONCILIATION-2026-12-14: current HEAD, staging and
  operator host evidence reconciled. Docker CLI is present but Compose runtime
  fails exit 1; Greenbone containers are not OPLA Compose. Status: PARTIAL;
  package/image provenance, Compose storage, isolation and target component
  receipts remain blocked.

- WAVE-3-OFFLINE-PROVISIONING-2026-12-14: four real agents completed read-only
  provisioning review. Compose YAML PASS, Compose runtime BLOCKED (exit 1),
  package metadata PARTIAL, image tags mutable, storage/image overhead unknown,
  and host/guest service ownership preserved. QA checks PASS; no installation,
  pull, restart or live test performed.

- WAVE-3.2-MONITORING-HOST-ADR-2026-12-14: dedicated monitoring host
  provisionally selected; ADR-001 records proposed capacity, storage,
  provenance, ownership, isolation and rollback gates. Status: READY FOR
  OPERATOR REVIEW; implementation/install authorization not granted.

- FINAL-RELEASE-ORCHESTRATION-2026-12-14: current published HEAD verified as
  `7a8baa7e59764a90ddddc1da923a954d37b14061`. REC-01 external terminal log/MKV
  are available and hashed; no raw recording is staged. Status: PARTIAL/BLOCKED
  pending package manifest and defensive LIVE receipts.

- PACKAGE-READINESS-CHECKPOINT-2026-12-14: publication and APT dependency
  resolution are PASS; package delivery is NOT TESTED and installation is NOT
  STARTED. Host/guest capacity and the missing Compose/Zabbix image estimate
  are recorded in `docs/deployment.md`.

- RELEASE-CHECKPOINT-2026-12-14: published commits `d24468c`, `a8dac16`,
  `e6866b0`, `7a8baa7`; current checkout HEAD is
  `a636624ac009a549f9b4a24638e16ee607a5fe42`.
  Compose-inclusive estimate is 134 packages, 239.12 MiB download, 1266.36
  MiB installed and 1505.48 MiB combined. `PACKAGE_SIZE_ESTIMATION=PASS`;
  container image footprint is excluded. Delivery NOT TESTED; installation
  NOT STARTED.

- DEFENSIVE-LIVE-ACCEPTANCE: prepare operator-controlled Debian 13 provisioning
  and collect XDP, Suricata, nginx, Zabbix and selected telemetry receipts.
  Status: BLOCKED pending authorization and package delivery; no live component
  PASS is claimed.

- LIVE-EVIDENCE-INGEST-2026-12-13: operator host/guest bundle checksum-verified
  16/16 and represented by the intentionally BLOCKED
  `docs/evidence/live-observed-manifest-20261213.json`. Functional defensive
  evidence remains operator-owned; backup and restore acceptance is PASS.

- COLD-BACKUP-2026-12-13: full disk backup, image integrity, content
  equivalence, read-only inspection and original-VM post-restart health are
  PASS. Restored-VM boot, database restore, row-count comparison, HTTP recovery
  and controlled shutdown are PASS. Full row-content and ACL/ownership checks
  remain NOT TESTED.

- INDEPENDENT-RESTORE-2026-12-13: restore boot, image checks, network isolation,
  database restore, row counts, loopback HTTP recovery and controlled shutdown
  PASS; restore hashes 6/6, console logs 2/2 and final evidence 4/4 PASS.

- RESTORE-CLAIM-RECONCILIATION: closed by final operator bundle; final evidence
  4/4 and console logs 2/2 were verified. Historical failures remain recorded.

- LIVE-DEPLOYMENT-PREREQS: storage layout and apt dependency simulation are
  recorded (24 GiB QCOW2, 7.53 GiB root, ~16 GiB unallocated, 133 packages).
  Package delivery and partition/filesystem changes remain BLOCKED pending
  authorization; full disk backup, restore and original-VM health are evidenced.

- FINAL-ENGINEERING-COMPLETION-2026-12-14: reconcile provisioning contracts,
  update existing acceptance/demo documents, and record the final regression
  gate (operator offline 1068/0; service runtime 28/28; moved adapter PASS).
  Status: PARTIAL/BLOCKED; engineering gate PASS,
  guest provisioning and all mandatory LIVE evidence remain operator-owned.

- CURRENT-STATE-RECONCILIATION-2026-12-13: reconcile operator runtime facts
  against historical blockers and update existing handoff documents. Status:
  PARTIAL/BLOCKED pending fresh host-preflight evidence and LIVE_SCOPE approval.

- OPERATIONAL-DEMO-HANDOFF-2026-12-13: execute safe local CLI/scenario/report
  checks and record actual results. Status: PARTIAL; CLI/resource/scenario
  checks completed, service-socket demo blocked by sandbox AF_UNIX policy,
  host/runtime components remain for operator execution.

- LIVE-DEMO-HANDOFF-2026-12-13: prepared the module acceptance matrix, bounded
  demonstration runbook, factual readiness report and live acceptance report.
  Acceptance: exact permissions and missing evidence documented; no scope flag
  changed and no live action performed. Status: BLOCKED pending operator scope.

- FINAL-ACCEPTANCE-2026-12-13: offline engineering and release acceptance
  completed; final report written. Acceptance: current offline gate and
  structural diagnostics recorded, live limitations explicit. Status: PARTIAL
  because LIVE_SCOPE is not approved and mandatory live evidence is absent.

- STAND-AUDIT-2026-12-10: preserve factual passport and isolated live-scope plan
  for the discovered BWA/Kali/CHR materials. Acceptance: distinguish historical
  runtime evidence from current state, exclude host Wi-Fi/home network, and do not
  execute VM/network/exploit actions.
- LIVE-PREFLIGHT-01: execute the new read-only host preflight on the owner’s
  Debian host from the checkout; record current `audit-lab`, resources, image
  inventory and protected `csu-*` state before any overlay or VM operation.
  Required command: `bash ci/live/host-preflight-opla.sh`.
- CANDIDATE-INSPECT-01: candidate inspection is complete; Debian 13.5 x86_64,
  ext4 root, no backing chain and stable SHA-256 are confirmed. Guest tools and
  runtime readiness remain pending before overlay/domain creation.
- OPLA-RUNTIME-PREP-01: run the dedicated host launcher after reviewing its
  generated XML; it creates only `opla-lab`/`opla-runtime` and a 24-GiB overlay
  backed by the verified candidate.

## Blocked

- OPLA-RUNTIME-START-01: initial host start was blocked by qemu uid 64055
  lacking traversal/read permission on the dedicated overlay path. The
  launcher now repairs only the dedicated runtime path before retry; repeat
  `bash ci/live/prepare-opla-runtime.sh start` on host.

- Live dedicated-host acceptance is now owner-authorized in bounded scope, but
  host access and exact VM/interface identity remain unverified in this sandbox.
- The source technical-assignment PDF is absent from the checkout. The tracked
  traceability matrix can be reviewed, but its source citation and original checksum
  cannot be independently revalidated here.

## Completed

- OPLA-RUNTIME-START-02 (2026-12-11): host successfully started `opla-runtime`
  with one `vnet0` NIC on `opla-lab`. Launcher start was made idempotent after
  libvirt-owned overlay caused a repeated-start chmod failure.

- SEC-FIX-10 (2026-12-11): replaced nginx configuration check-then-install
  staging with root-held descriptor validation and atomic publication. Targeted
  staging tests, shell syntax, structural check and full offline gate pass;
  guest/live race behavior remains NOT TESTED.

- SCENARIO-FIX-01 (2026-12-10): scenario simulation now accepts
  `OPLA_SCENARIO_REPORT_DIR`, allowing deterministic offline/CI execution when
  the operator home is read-only. Regression and simulation pass; no live
  actions are enabled.
- SEC-FIX-09 (2026-12-10): XDP load now attempts fail-closed cleanup of the
  attachment and known pins if receipt creation fails after attach. Regression,
  syntax, structural and full offline gates pass; kernel/runtime rollback is
  still NOT TESTED.

- AUDIT-2026-12-10 (current continuation): three independent read-only audits
  confirmed the expanded matrix, `make ci-offline` PASS with 1055 tests and 14
  skips, structural check PASS, documentation checker 0 errors, and live status
  BLOCKED. Residual TOCTOU/provenance findings remain open.

- AGENTKIT-INT-01 (2026-12-08): integrated V2_WORKFLOW.md and V2_PROFILE.md into
  AGENTS.md without removing existing rules. Codex CLI 0.166.0 strict startup passed
  in an isolated temporary CODEX_HOME; eight role TOMLs and nine Skills were found.
  Real parallel read-only agents completed configuration, skill, hook and state audits.
  Hook registration was not enabled because the example schema is not locally verified;
  no trust bypass was used. `/goal` remains documented as interactive-only and
  `codex resume --last` was confirmed available.

- Completed the four-agent environment inventory on 2026-12-07. See the ENV entries in .agent-kit/TASKS.md.

- Verified P0-01 through P0-05 against current HEAD.
- Added offline regressions for CLI contracts, lab-ID provenance, JSON encoding, cleanup failure handling and incomplete evidence.
- Confirmed and fixed P1-01 offline: source-window map now uses kernel LRU eviction; added regression coverage.
- Restored the missing deterministic lifecycle offline fixture; lifecycle offline gate now passes with two explicit PyYAML skips.
- Confirmed and fixed P1-02 offline: image preparation now declares Bookworm backports before installing Suricata.
- Confirmed and fixed P1-03 offline: `bootstrap.sh` now rejects a changed `latest` image unless the reviewed SHA-512 pin is explicitly updated.
- Verified P1-04 in the active collector: durable retry is already implemented and covered; legacy `monitoring/local-bridge.py` remains separate.
- Restored the documentation contracts required by runtime audit, platform admission,
  readiness, metrics and target service boundaries; all documentation/runtime audit checks pass.
- Normalized YAML-dependent tests to explicit `unittest` skips when PyYAML is unavailable;
  production code still fails closed when the dependency is required.
- Confirmed and fixed P0-06 offline: live verifier and artifact hash failures now propagate
  instead of being hidden by `|| true`.
- Confirmed and fixed P0-07 offline: dry-run now bypasses host probes/lifecycle and emits an
  explicit non-acceptance `BLOCKED` result.
- Confirmed and fixed P0-08 offline: verifier confines artifact paths to the output tree,
  rejects symlinks/traversal, and requires mandatory snapshots to be non-empty.
- Confirmed and fixed P0-09 offline: every mandatory evidence file must have a unique hash
  record with matching size and digest.
- Confirmed and fixed P0-10 offline: stale cleanup now requires one exact lab ID and never
  discovers/deletes by an environment-controlled prefix.
- Confirmed and fixed P0-11 offline: direct legacy `control.sh down` and `cleanup-lab.sh`
  are disabled; destructive cleanup is routed through secure ownership verification.
- Confirmed and fixed P0-12 offline: operational paths now require explicit lab selection or
  `LAB_DIR`; only the explicit `lab select latest` action can resolve the latest lab.
- Fixed direct-root lifecycle test invocation: the client-continuity suite now treats its
  optional PyYAML fixture dependency as explicit skips instead of a sibling-import failure.
- Normalized lifecycle sibling imports so `test_lifecycle_operations` and artifact fixtures
  are runnable as package modules from the repository root.
- Confirmed and fixed P0-13 offline: mandatory live evidence captures now propagate command
  failures; optional captures must opt out explicitly.
- Confirmed and fixed P0-14 offline: direct monitoring lifecycle requires explicit `LAB_DIR`,
  and live cleanup binds monitoring stop to the verified lab path.
- Confirmed and fixed P0-15 offline: evidence verification rejects hardlinks as well as
  symlinks and traversal paths.
- Confirmed and fixed P0-16 offline: verifier parses `evidence-status.json` and rejects
  unsafe client-probe files instead of trusting manifest status alone.
- Confirmed and fixed P0-17 offline: verifier requires client continuity `samples` to be a
  JSON list before counting measurements.
- Confirmed and fixed P0-18 offline: verifier structurally validates malformed manifests and
  returns controlled `BLOCKED` output without a traceback.
- Confirmed and fixed P0-19 offline: verifier validates complete, unique lifecycle step records
  before checking required steps.
- Confirmed and fixed P0-20 offline: cleanup now refuses lab deletion after monitoring stop
  failure, while still attempting to stop the lab.
- Confirmed and fixed P0-21 offline: verifier applies manifest identity patterns for schema,
  platform, commit, lab ID and scenario.
- Confirmed and fixed P0-22 offline: verifier rejects a symlinked `OUTPUT_DIR` before reading
  or hashing any acceptance files.
- Confirmed and fixed P0-23 offline: live runner rejects symlink/non-directory `OUTPUT_DIR` before
  creating logs or evidence directories.
- Confirmed and fixed P0-24 offline: verifier parses preflight JSON and requires its core
  measurements before accepting evidence.
- Confirmed and fixed P0-25 offline: verifier parses all mandatory bpftool before/after
  snapshots as JSON.
- Confirmed and fixed P0-26 offline: verifier enforces preflight KVM/tool/sudo/network gates
  and resource thresholds, not just field presence.
- Confirmed and fixed P1-05 offline: automation and acceptance preflight no longer depend on
  a session-specific `/tmp` Ansible virtualenv path; the deterministic user-local default is
  still overrideable with `OPLA_ANSIBLE_VENV`.
- Confirmed and fixed P1-06 offline: documentation links referenced absent source-backed
  guides, evidence records and diagrams; restored the linked contracts and made the
  documentation checker pass without claiming live readiness.
- Confirmed and fixed P1-07 offline: `make check` omitted the documentation link/CLI gate;
  the main offline check now runs `tools/check-documentation.py`.
- Confirmed and fixed P0-27 offline: `xdp/lib.sh` still selected `state.py --latest` for
  direct XDP/Suricata/source-map helpers; it now requires an explicit `LAB_DIR`.
- Confirmed and fixed P0-28 offline: live acceptance masked `lab activate` failure and did
  not require a passing activation step in the evidence verifier.
- Confirmed and fixed P1-08 offline: runbook, portfolio and historical verification paths
  referenced by CI/PDF tooling were absent; restored public source-backed documents while
  leaving the private teacher key intentionally external.
- Confirmed and fixed P1-09 offline: live README described masked Zabbix activation semantics
  that were no longer true after P0-28 fail-closed activation.
- Confirmed and fixed P0-29 offline: live preflight did not gate several tools required by
  bootstrap, image preparation, QEMU lifecycle, SSH evidence and Docker monitoring.
- Confirmed and fixed P0-30 offline: preflight checked the Docker binary but not the Compose
  plugin actually required by the monitoring lifecycle.
- Confirmed and fixed P1-10 offline: activation always enabled monitoring; it now has an explicit
  `OPLA_ENABLE_MONITORING=0` opt-out while retaining the full-profile default.
- Confirmed and fixed P1-11 offline: notification service installation followed an existing unit
  symlink; unit writes are now atomic and replace the link itself safely.
- Confirmed and fixed P1-12 offline: global `monitoring-down` stopped every lab collector and
  the shared Zabbix/PostgreSQL stack without a distinct confirmation; it now requires an exact
  global token before any lab or shared-monitoring stop.
- Ran read-only `make acceptance-check`: expected `BLOCKED` with no execution; source contracts
  pass, while dedicated-host and guest runtime prerequisites remain unverified.
- Reconciled C4 architecture/platform wording and report evidence guidance against the
  current tree; added a project architecture ADR record and clarified the unavailable
  source PDF in the requirements matrix.
- Hardened secure lab deletion receipt reads against symlinks, hardlinks, unsafe
  permissions, oversized or concurrently changed files; added regression coverage.
- Restricted offline source discovery to regular project files and pruned common
  generated/dependency directories; added source-discovery regressions.
- Fixed SEC-FIX-07: `xdp/deploy.sh` now rejects symlinked, hardlinked or
  group/world-writable staging helpers before privileged installation; targeted
  regression and shell syntax checks pass.
- Completed ARCH-SYNC-02: ADR distinguishes implemented offline service runtime
  from target production boundaries, and deployment documentation models the
  host-side monitoring bridge, SSH collector and localhost Zabbix endpoints.
- Added `docs/report-offline-verification-2026-12-08.md` with actual commands,
  exit codes, offline evidence, traceability statuses and explicit missing-input
  limitations; it is not presented as a substitute for the original assignment.
- Exported the factual offline report to editable DOCX using the locally available
  `python-docx`; SHA-256 is recorded in the session evidence note and PDF remains
  unavailable because `reportlab` is not installed.
- Tested LibreOffice headless PDF conversion twice; both attempts returned exit 1
  without an output file, so PDF remains NOT GENERATED rather than claimed.
- Added a deterministic black-and-white matplotlib PDF fallback from the factual
  report source; generated 3-page A4 PDF and verified its file type and page count.
- Added `docs/evidence/offline-session-2026-12-08.json` recording actual revision,
  command outcomes, artifact SHA-256 values and explicit non-live limitations.
- Added `docs/practical-work-registry.md` mapping the five locally documented FOS
  exercises to implementation, offline evidence and honest PARTIAL/NOT TESTED
  statuses; original-TЗ equivalence is not claimed.
- Added `docs/live-acceptance-handoff-2026-12-08.md` consolidating host admission,
  scope, stop/rollback, evidence-preservation and non-authorization requirements.
- Ran `make engineering-check`: 26 tests PASS; policy scenarios correctly retain
  explicit blocked return codes and no policy modification.
- Historical final `make ci-offline` rerun after the earlier additions passed 1051 tests with 14
  skips; report and manifest counts were synchronized to this result.
- Added reproducible `make docs-offline-report` target for local factual DOCX/PDF
  export; it performs no VM, host, network or LIVE operation.
- SEC-FIX-08 partial implementation: XDP paths now use a constrained per-lab
  staging directory, propagate receipt paths through load/unload/policy, and
  validate directory/object identity; targeted 64 and full 1051-test gates pass.
- SEC-FIX-08 follow-up: privileged promotion now validates root-owned destination
  directories, uses complete writes plus fsync, and syncs parent directories;
  8 staging/security tests and the full 1051-test gate pass.
- Added `tests/test_report_exporters.py`; DOCX and PDF exporters now have
  deterministic non-empty artifact regression checks (2/2 PASS).
- ADMISSION-FIX-01: corrected Docker Host Admission handling for valid `null`
  IPAM on `host`/`none`, bounded canonical rootful-socket completeness, and
  prevented PID-1 namespace equality from being treated as host attestation;
  87 Host Admission tests pass.
- Full offline gate after ADMISSION-FIX-01: `make ci-offline` passed 1055 tests
  with 14 skips; documentation checker passed with 0 errors.
- Current academic/evidence synchronization: report source, practical-work
  registry and current DOCX/PDF manifest were reviewed; historical 2026-12-08
  manifest remains explicitly immutable history.
- SEC-FIX-08 transaction hardening: deploy now builds a complete replacement
  tree and publishes it with fail-closed Linux `renameat2(RENAME_EXCHANGE)`;
  load uses the root-owned promoted object and retains staging only for receipt.
  Targeted staging/security tests pass 8/8; full offline gate passed 1055 tests
  with 14 skips; independent follow-up review passed for the reviewed paths.
- 2026-12-13 offline regression: `make ci-offline` passed 1057 tests with 14
  skips; documentation checker reported 0 errors. LIVE remains NOT TESTED.
- OPLA-RUNTIME-DEBUG-01 remains active: owner-host ICMP to `192.168.78.10`
  passed, but the overlay was subsequently reported missing by `start`; the
  TCP capture therefore collected 0 packets and cannot establish guest SSH.
  Require a read-only host inventory of the overlay/domain before any recovery.
- SEC-FIX-11: closed the confirmed XDP deploy staging-directory pathname TOCTOU
  by opening the validated staging directory with `O_DIRECTORY|O_NOFOLLOW` and
  reading payloads relative to its FD; targeted security tests passed 8/8 and
  the full offline gate passed 1057 tests with 14 skips.
- OPLA-RUNTIME-FIX-02: fixed first-run resource detection in
  `ci/live/prepare-opla-runtime.sh`; free space is now measured on the existing
  parent mount before the dedicated root is created. Full offline gate after
  the fix: 1057 tests, 14 skips, documentation checker 0 errors.
- OPLA-RUNTIME-FIX-03: the extracted candidate journal showed `e1000` renamed
  to `ens3`, while the prior generated domain used `virtio`; owner-host capture
  showed ARP requests without guest replies. The domain template now requests
  `e1000` to match the observed guest driver/interface. Live retest remains
  pending and is not a readiness result.
- OPLA-RUNTIME-READINESS-01: owner-host LIVE check passed after provisioning
  `ens1`: ping reached `192.168.78.10`, SSH public-key login succeeded, guest
  reported `ens1 UP 192.168.78.10/24`, and both `networking` and `ssh` were
  active. This is partial runtime readiness only; component, isolation,
  recovery and full acceptance checks remain outstanding.
- OPLA-RUNTIME-COMPONENTS-01: owner-host evidence records successful offline
  installation of 33 packages from the local bundle, `LOCAL_PACKAGE_CHECK=PASS`,
  `DOCKER_COMPOSE_INSTALL=PASS`, Docker Compose `2.26.1-4`, and active
  `docker`, `containerd`, `ssh`, `apache2`, and PostgreSQL services. Guest root
  reported 4.6 GiB free afterward. Docker workload, isolation and recovery
  acceptance remain untested.
## Runtime acceptance update — 2026-12-13

- [x] Preserve Zabbix, HTTP and guest telemetry receipts: Compose health/API,
  49 provisioned items, localhost 8080/10051, and local-bridge one-shot exit 0.
- [ ] XDP live acceptance: obtain object identity, verifier, attach and bounded
  counters; current snapshot is `loaded=0`, `mode=off`.
- [ ] Suricata live acceptance: install/validate the approved package and
  collect service plus benign EVE control-event evidence.
- [ ] nginx live acceptance: validate a reviewed configuration on an approved
  non-80 local port; preserve Apache2 TCP/80.
