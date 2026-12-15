# Session checkpoint

2026-12-15 OPLA-SEM-CI. a938f12 dirty. make ci-offline exit 0, 1091 tests.
GitLab 3012859225 failed on older main. Live evidence dry run only.

2026-12-15 OPLA-NOTIFY-07. development/autonomous-offline a938f12, dirty.
Offline make check passed (1085 tests). Live delivery pending operator run.

2026-12-14 semester materials update: expanded `docs/semester-work/` with
evidence-grounded theoretical, architectural, implementation, methodology,
results, limitations and educational content. Added
`opla-semester-analysis.ipynb` for read-only JSON/evidence exploration and
infographic generation. Notebook JSON/syntax and smoke execution PASS in the
project analysis environment. `make semester-export` produced 229 files with
manifest and SHA256SUMS; archive integrity and secret/heavy-artifact exclusion
checked. Current offline gate is 1093 tests PASS; Zabbix action delivery and
full live acceptance remain BLOCKED/NOT TESTED according to receipts.

2026-12-14 placement update: operator selected the existing verified
`opla-runtime` VM as the OPLA monitoring target; the separate-monitoring-host
direction is superseded for this release. Architecture status is APPROVED;
target identity and inventory are OPERATOR VERIFIED, while readiness remains
NOT TESTED. The 2 GiB reserve and 3.3 GiB theoretical envelope do not prove
container readiness. Implementation and installation remain unauthorized;
FULL LIVE remains BLOCKED.

2026-12-14 final engineering gate. Report output symlink rejection was added to
the scenario runner with directory-FD regression coverage; targeted scenario
tests passed 12/12. Operator final `make ci-offline` exited 0 with 1068 tests passed
and 0 skipped; service process runtime passed 28/28; documentation checker reported 74 Markdown files, 294 local links, 29 CLI
examples and 0 errors. Kernel verifier, KVM, live services and dashboard were
not run. Architecture review retained the Debian/interface/telemetry deployment
decisions as operator/runtime blockers; no live refactor was applied.

2026-12-14 LIVE-DEPLOYMENT-PREREQS: operator reports 24 GiB QCOW2, 7.53 GiB
root, 480 MiB swap, ~16 GiB unallocated on MBR/DOS with an extended partition,
and backing image `debian_slave.qcow2`. APT simulation resolves 133 new packages,
0 upgrades and 0 removals; delivery/install is not verified. Do not expand or
repartition root. Require a verified backing-chain backup and separate
filesystem/secondary-disk approval before provisioning.

2026-12-14 BACKUP-EVIDENCE: operator reports PostgreSQL logical backup PASS for
`db_customers` in custom format, `pg_restore --list` PASS and SHA256SUMS 2/2
PASS for a 32 KiB directory; verified SSH/SCP host transfer, host backup
integrity 2/2, libvirt domain/network/storage metadata PASS and libvirt metadata
integrity 3/3. The evidence bundle is 16/16 checksummed. FULL_VM_BACKUP and
actual restore remain NOT TESTED; recovery state unchanged.

2026-12-14 SSH-verified provisioning audit. Operator evidence confirms the
running Debian 13/KVM guest (`shalashovzk`, kernel 6.12.90, `ens1`
192.168.78.10/24), active networking/SSH, ED25519 host-key verification through
a trusted console and successful interactive SSH login. ICMP does not respond;
this conflicts with an earlier 0%-loss note and is recorded as UNKNOWN pending
fresh capture. Static provisioning review found the guest lacks bpftool, clang,
Suricata, nginx, Zabbix and OPLA/XDP/BPF units. Apache owns TCP/80 and
PostgreSQL listens on 5432. Ansible site.yml targets Debian 13, while host
installer/image bootstrap paths include Debian 12 assumptions; Docker Compose,
reviewed BPF object, separate data interface and port ownership remain
prerequisites. Matrix, runbook and blockers were updated. No deployment,
package/service/VM/network operation was performed.

2026-12-14 final engineering review. Targeted scenario tests passed 10/10 after
adding fail-closed rejection of symlinked report directories; path simulation
remained execution-disabled. Static architecture review confirmed distinct
Debian 12/13 host/image/security-node paths, hard-coded `ens3` defaults versus
reported guest `ens1`, and Ansible telemetry using legacy `local-bridge.py`
instead of the documented active `bridge.py`. These require an operator/runtime
decision; no broad live refactor was applied before host evidence.

2026-12-14 operator runtime provisioning inventory. Reported guest `opla-runtime`
is running Debian 13 with kernel 6.12.90, hostname `shalashovzk`, `ens1`
192.168.78.10/24, active networking/SSH, zero failed units and successful SSH
host-key verification. Apache2 listens on TCP/80 and PostgreSQL on TCP/5432;
nginx, Suricata and Zabbix are inactive, no OPLA/XDP/BPF systemd units match,
and bpftool/clang/Suricata/nginx/Zabbix executables are absent from PATH. Static
repository review shows Ansible `site.yml` targets Debian 13 and installs
python3/PyYAML/bpftool/iproute2/nftables/nginx/suricata, Docker Compose
monitoring and OPLA XDP/telemetry units; `install-host.sh` remains Debian 12
host-only. Guest is therefore an unprovisioned or partially configured base
image, not an accepted OPLA runtime. Matrix, runbook and blockers were updated;
no deployment, package installation, service change or VM operation performed.

2026-12-13 evidence-driven acceptance continuation. Four-agent read-only wave
reviewed the existing module matrix, runtime evidence and assets/demo. Matrix
coverage is broadly consistent but omits distinct scan-detector, client
continuity, host-admission/preflight and activation dependencies; backup scope
is broad and practical-work source paths are not exact. Existing demo assets
remain historical/synthetic; service transcript source hashes are stale against
the current tree and must not be presented as current evidence. Safe functional
inspection found a scenario runner defect: a trusted `scenarios/<id>.yaml` path
was rejected. Fixed only `bin/opla-scenario-runner.py` and its regression tests
to normalize trusted paths and reject symlink-loop errors fail-closed. Targeted
scenario tests PASS 8/8; path simulation PASS with actual_execution=false and
telemetry_collected=false. No full gate or live action repeated.

2026-12-13 final acceptance verification. Structural check PASS and `make
ci-offline` PASS with 1057 tests and 14 skips; documentation checker reports 0
errors. LIVE_SCOPE remains approved=false, so live runtime, KVM, network, BPF,
services, backups and guest SSH were not tested. Added
`docs/FINAL_ACCEPTANCE_REPORT.md`. `zlab context` could not open its sandbox
state database. Existing dirty changes were preserved.

2026-12-10 downloaded-image inventory. `/home/k3rnel_co0n/Documents/Сгущенка`
contains Kali 2026.2 VirtualBox 7z (3,922,416,160 bytes; `7z t` PASS; VDI
16,168,322,048 bytes; 2 CPU/2048 MiB/NAT), `Lab_VMs.rar` (16,631,966,154 bytes;
listing shows DC01/Win7/Win10 VDI plus snapshots; 7-Zip integrity test blocked by
unsupported RAR5 method), and megasync Debian package (not a VM). No `.crdownload`
currently exists. No source image was changed or extracted. OPLA guest remains
unselected because project requires Debian 12/13 x86_64 and Linux kernel/XDP
contract; Kali/Windows/BWA are not substitutes. Added downloaded inventory and
separate OPLA runtime deployment plan.

2026-12-10 host evidence correction. User supplied direct Debian-host output:
`/dev/kvm` exists with user ACL, libvirt is active, `audit-lab` is active, and
`csu-pilot`/`csu-test` are persistent, shut off, 1 vCPU/1 GiB, each with one NIC
on `debian-lab-mgmt`. The previous no-KVM statement applies only to the Codex
sandbox and was corrected in the passport and BLOCKERS. Codex did not run host
commands directly. Read-only source review found only a generic `virt-install`
import helper for audit-lab; no current Kali/BWA start script. No VM was started,
registered, modified, or given a new disk. VM role selection remains pending XML,
seed and snapshot inspection on the host.

2026-12-10 authorized read-only inventory attempt. Execution boundary was verified:
UID 1000 inside `codex-linux-sandbox`, hostname `daco0n`, not a full host session.
`/dev/kvm` absent, netlink denied, and `virsh` failed on read-only libvirt lock;
no VM/network/BPF action occurred. Processes showed only the Codex sandbox, and
`ss` could not obtain network state. Updated the stand passport with exact failures
and ordinary-terminal read-only commands for `virsh` domains/XML/networks/leases/
snapshots, interfaces, ports and resources. Runtime plan remains pending those
commands and an explicit rollback checkpoint.

2026-12-10 stand discovery. Read-only inspection found `/home/k3rnel_co0n/Documents/аудит_защищенности`
with QEMU/libvirt audit-lab materials, extracted Kali 2026.3 qcow2, OWASP BWA split
VMDK/overlays, and separate CHR/The Dude artifacts. Historical runtime evidence is
kept distinct from current state: current managed context lacks libvirt/KVM access.
Inspected `/home/k3rnel_co0n/Downloads/Telegram Desktop/1-15`: 17 files, numbered
works 1–10 and 12–15, missing 11, duplicate variants of 3. Added a factual passport,
declarative isolated `docs/live-scope-audit-lab.json`, and assignment inventory.
No scripts, VMs, network changes, BPF attach, or exploit scenarios were run.

2026-12-10 continuation. Compliance, security and QA agents independently reviewed
the expanded traceability. `make --no-print-directory ci-offline` returned exit 0:
1055 tests, 14 skips, documentation 63 Markdown/188 links/29 CLI/0 errors;
structural diagnostics and `git diff --check` passed. Matrix was expanded for host
admission, lifecycle phases, evidence provenance, reproducibility, licensing, five
practical works and report package. No source or live infrastructure action was
performed. Descriptor-relative staging and authenticated evidence remain separate
follow-up work because current findings require coordinated multi-file design.

2026-12-10 audit continuation. Three independent read-only agents reviewed
requirements/compliance, security and QA. Current `make ci-offline` returned exit 0
with 1055 tests and 14 skips; documentation checker reported 0 errors and structural
diagnostics remained PASS with LIVE BLOCKED. The 2026-12-08 report's 1051-test count
is historical and was not rewritten. Security follow-up remains open for pathname
TOCTOU in `xdp/deploy.sh` and unauthenticated archived fingerprint provenance.
No live, VM, kernel, network or external-service action was performed.

2026-12-08 Agent Kit v2 integration. Baseline branch `development/autonomous-offline`,
commit `e3a6bee`; pre-existing dirty tracked and untracked changes preserved. Added v2
workflow/profile precedence and safety rules to the project `AGENTS.md`. Installed
`codex-cli 0.166.0`: isolated `--strict-config ... --help` passed (exit 0), and all
eight role TOMLs parsed successfully. Inventory found all nine expected Skills, with
no duplicate names or conflicting payload definitions. Four named read-only agents ran
in parallel and returned reports for config, skills, hooks and state.

Hook integration is intentionally NOT ENABLED: `hooks.example.json` uses an unverified
registration schema for this CLI; existing handlers were not touched and no trust
bypass was used. `hook.py` is advisory and non-mutating by inspection. `python3
.agent-kit/v2/check.py --repo .` returned exit 0 with LIVE declaration BLOCKED and no
missing files. `codex resume --help` confirmed `--last`; interactive `/goal` is only
documented in local goal files and was not claimed as independently executable.

Original assignment/passport remain absent; LIVE, external services, VM/KVM, kernel,
network and hook execution remain NOT TESTED or BLOCKED.
2026-12-07. Environment inventory completed on development/autonomous-offline at e3a6bee360963de0a568eedd0b7271a1582dd7e3 with pre-existing tracked and untracked changes. The dispatcher showed /root/architecture, /root/security, /root/compliance and /root/qa running concurrently. All four returned final reports. See ENV tasks in TASKS.md.

Static inspection confirmed C4 documentation, a privileged XDP helper invoked from a deployment staging directory, the historical specification digest and 105 Python test modules. Original specification and passport verification remains blocked. Tests, CI and live infrastructure were outside this diagnostic run. Changes were confined to the task, blocker and session records.

2026-12-07 continuation. Four read-only audits completed. Architecture PASS with runtime limitation. Security found a high-severity mutable /tmp/xdp-build/runtime-guard.py execution path. DevOps marked CI reproducibility PARTIAL because CI images and APT packages are floating. QA ran python3 tests/check.py at exit 0: 1042 tests, 14 skips, YAML syntax, shell/Python syntax and packet harness PASS. Documentation checker returned 0 errors. Implementer promoted the guard to root-owned /usr/local/lib/opla/runtime-guard.py, added ownership/mode/link checks before unload, and added tests/test_xdp_staging_security.py. Independent review PASS. No commit was created. Existing user changes remain present. Live guest, sudo, VM, XDP, network, CI, and external services remain NOT TESTED or BLOCKED.

2026-12-07 live-mode admission attempt. Read-only agents confirmed that no authorized dedicated-host identifier, scope, network/resource allowlist, stop criteria, rollback authorization, or original TЗ/passport exists locally. Project profile and workflow prohibit sudo, host networking, external access, VM lifecycle and live infrastructure. Safe dry-run returned controlled BLOCKED with exit 2. make acceptance-check returned BLOCKED with exit 2. Acceptance-focused unit tests passed 28/28. No live operation was attempted.

2026-12-07 continuation. Security review found residual root execution through load/test helpers and fingerprint.py importing /tmp/xdp-build/collect.py. SEC-FIX-02 promoted runtime-guard.py, fingerprint.py and collect.py to /usr/local/lib/opla, added fail-closed helper checks, switched load/test to trusted paths, and changed fingerprint imports to a validated root-owned collector. Documentation was synchronized. Targeted tests passed 19/19. Full tests/check.py passed 1043 tests with 14 skips, YAML/syntax/packet checks PASS. Documentation checker reports 0 errors. Final independent security follow-up remains pending. Live operations remain prohibited and untested.

2026-12-07 continuation. Entry-point audit found mutable XDP collector/fingerprint calls in five bin scripts. SEC-FIX-03 routed them to /usr/local/lib/opla and removed the traffic-scenario staging copy. Independent security re-review PASS. Targeted security/bundle tests passed 7 tests. Full tests/check.py passed 1045 tests with 14 skips. No privileged, live, network or external operation was run. Separate non-XDP /tmp helper trust boundaries remain deferred.

2026-12-07 continuation. Non-XDP audit found privileged /tmp helpers for scan policy, source-map, scan detector, Suricata manager and evidence export. SEC-FIX-04 added root-owned deployment handoff under /usr/local/lib/opla, changed all five entry points to trusted paths with fail-closed file checks, removed redundant export staging, and updated the Suricata launcher regression. Full tests/check.py passed 1046 tests with 14 skips. Documentation and diff checks pass. Independent review PASS. Live execution remains untested and prohibited.

2026-12-07 continuation. A residual monitoring bridge call still invoked /tmp/xdp-build/collect.py under sudo. SEC-FIX-05 switched it to /usr/local/lib/opla/collect.py with existence and symlink checks and added a regression assertion. Targeted monitoring/security tests passed 35 tests. Full tests/check.py passed 1047 tests with 14 skips. Independent review PASS. No live operation was executed.

Follow-up hardening. The monitoring bridge collector command now additionally requires exact root ownership, one hardlink, and mode 0755 before privileged execution. Targeted monitoring tests remain PASS.

Final offline gate rerun after monitoring hardening completed with exit 0. Shell/Python/YAML checks, unit tests and packet harness passed. Kernel verifier, KVM, live XDP, live services and external integrations remain explicitly NOT RUN.

Follow-up audit found root installs from mutable configuration staging in security-http and Suricata logrotate paths. SEC-FIX-06 added regular-file, non-symlink, single-link and non-writable checks before installation, with static regressions. Targeted tests passed 3/3 and shell syntax passed. Live execution remains untested.

The Suricata remote staging guard was then made shell-portable by replacing process substitution and numeric-octal parsing with POSIX assignments and mode-pattern checks. Targeted staging tests remain 3/3 PASS.

2026-12-08 continuation. Read-only architecture, security, QA and compliance wave
completed. Security identified a privileged XDP deployment staging gap: `xdp/deploy.sh`
installed helpers from `/tmp/xdp-build` without static symlink, hardlink and
group/world-write rejection. SEC-FIX-07 added fail-closed staging checks and
regression assertions; targeted XDP staging tests passed 7/7 and `bash -n` passed.
Architecture review found ADR/C4 wording that blurred implemented offline service
runtime and target boundaries. ARCH-SYNC-02 updated ADR and deployment documentation
to name actual runtime classes and host-side monitoring/localhost bindings.
Architecture tests and documentation checker passed. `make ci-offline` from this
session completed exit 0 with 1049 tests, 14 skips; no live action was performed.
Original TЗ/passport, dedicated-host admission, kernel verifier, QEMU/KVM, live XDP,
network, Suricata runtime and Zabbix runtime remain BLOCKED or NOT TESTED.

Independent REVIEW-08 passed the changed scope: 16 targeted tests, documentation
checker, structural check and prior `make ci-offline` evidence were accepted. The
follow-up security review classifies SEC-FIX-07 as PARTIAL rather than complete
hardening: shared predictable `/tmp/xdp-build` leaves a TOCTOU window, promotion is
non-atomic, and the BPF object staging path is not covered by the same ownership
checks. These residual risks are recorded in BLOCKERS.md; no live claim is made.

Aggregated make ci-offline completed with exit 0. Platform contract ran 31 tests, lifecycle acceptance ran 118 tests, and the full check/documentation/packet gates passed. Live kernel verifier, KVM, network, external services and host admission remained explicitly untested.

Added deployment-handoff regression coverage for every privileged helper source and target path. Targeted security/staging tests passed 10/10. make ci-offline was rerun after this test-only change and completed exit 0.

Added `docs/report-offline-verification-2026-12-08.md`, a factual academic-source
report based on current offline command output. It records PASS/BLOCKED/NOT TESTED
statuses and does not invent the absent assignment, passport, live evidence or
experimental measurements. Separate final DOCX/PDF practical reports remain
pending those primary inputs; local `reportlab` is unavailable.

The editable report was exported successfully with exit 0 to
`release-artifacts/offline/OPLA_Offline_Verification_2026-12-08.docx`.
The initial export was subsequently rebuilt after the final gate; current hashes
are recorded below.
LibreOffice 26.8.3.1 is installed, but two isolated headless PDF conversion
attempts exited 1 without producing a PDF; the dconf warning was the only output.
The preferred LibreOffice/ReportLab path remains unavailable in this sandbox.

A deterministic matplotlib fallback was then used successfully. It generated a
3-page A4 black-and-white PDF at
`release-artifacts/offline/OPLA_Offline_Verification_2026-12-08.pdf` with exit 0.
The report was rebuilt after the final 1051-test gate. Current hashes are:
Markdown `3ab58667ea5943def2b0de8e46cce5b8d47c181be86c9e6a7554d24c0de95213`,
DOCX `67615e745326207db3746801674df3f6bd83acb03b91a03c416ab0e64502feed`,
PDF `e419876748ba5b82e4093c5092c823a3d457f1f26fc83d38f8a058ab723eeed1`.

Final offline regression rerun after report exporters completed with exit 0:
`make ci-offline` ran 1051 tests with 14 skips; packet, syntax and documentation
gates passed. Output explicitly reported kernel verifier, KVM, live Zabbix API and
dashboard as NOT RUN.

Added machine-readable evidence manifest
`docs/evidence/offline-session-2026-12-08.json` with revision, UTC timestamp,
commands, exit codes, artifact hashes and explicit OFFLINE/LIVE limitations.

Added `docs/practical-work-registry.md`, a five-item registry derived only from
the local FOS/methodology. It explicitly separates offline contracts from missing
live experiments and does not claim equivalence to the absent original TЗ.

Added `docs/live-acceptance-handoff-2026-12-08.md` as a non-authorizing handoff
checklist. It records required host admission, scope, stop/rollback and evidence
inputs; LIVE_SCOPE remains approved=false and was not modified.

On resumed-goal audit, independent security review reconfirmed the high residual
TOCTOU risk in shared `/tmp/xdp-build`. SEC-FIX-08 was registered as a coordinated
multi-file offline task; no unsafe partial workaround was applied. A compliance
review agent produced no result before shutdown, so it is not treated as evidence.

`make engineering-check` completed with exit 0: 26 tests passed. Its captured
policy scenarios returned the expected blocked return code 7 and final evaluation
status PASS without policy modification.

Added report-exporter regression coverage. `tests.test_report_exporters` passed
2/2 with isolated matplotlib cache; architecture/XDP targeted tests passed 16/16
and documentation checker remained at 0 errors.

SEC-FIX-08 partial implementation synchronized XDP staging path propagation,
restricted `XDP_BUILD_DIR` quoting, added per-lab mode-700 directory checks and
non-root single-link object checks. Targeted XDP security/fingerprint/policy/guard
tests passed 64/64; `python3 tests/check.py` passed 1051 tests with 14 skips.
Atomic promotion and check-to-install TOCTOU remain unresolved; no live race or
remote execution was performed.

Follow-up hardened the promotion installer with root-owned destination-directory
checks, complete write loops, file fsync and parent-directory fsync. Staging and
privileged-contract tests passed 8/8; full offline tests remained 1051/1051 with
14 skips. Independent review still marks pathname-based load/deploy TOCTOU and
transaction-level group atomicity PARTIAL.

2026-12-10 ADMISSION-FIX-01: fixed Host Admission Docker parsing so JSON `null`
IPAM for Docker `host`/`none` is valid and canonical rootful-socket inspection is
marked complete only after successful bounded inspection. Matching namespaces
with PID 1 no longer prove host visibility; validation requires explicit
`HOST_ATTESTED` scope and reports ordinary PID-1 equality as host `NOT TESTED`.
`python3 -m unittest tests.test_opla_host_admission -q` returned 0 (87 tests),
`python3 .agent-kit/v2/check.py --repo .` returned 0 with LIVE declaration
BLOCKED, and `git diff --check` returned 0. No live operation was executed.
The subsequent full `make ci-offline` rerun returned exit 0 with 1055 tests and
14 skips; documentation checker reported 63 Markdown files, 188 local links,
29 CLI examples and 0 errors. Kernel verifier, KVM, live XDP, live Suricata,
Zabbix and network isolation remain NOT TESTED.

Follow-up XDP handoff hardening moved `xdp_ddos_protect.o`, its source and
`build-manifest.json` into the root-owned trusted destination. `load.sh` now
validates and loads the trusted object while retaining the per-lab staging path
only for `load-receipt.json`; fingerprint tests cover the split build/receipt
directories. Targeted staging/security tests passed after the change. Deploy
now builds a complete replacement tree and uses fail-closed Linux
`renameat2(RENAME_EXCHANGE)` for one publication point. Kernel crash recovery
and live race-freedom remain NOT TESTED.

The requested `zlab context` command was attempted on 2026-12-10 but could not
initialize its state database because the sandbox exposes
`/home/k3rnel_co0n/.local/state` as read-only. No project files were changed by
that command.

Independent documentation/evidence follow-up audit initially found one stale
SHA-256 entry in the current manifest and active TASKS entries describing work
already completed. The manifest hash was corrected, historical 2026-12-08
evidence was explicitly labeled immutable history, and TASKS Active now reports
no unblocked offline implementation task. Recheck passed: all 9 current
manifest source hashes match, documentation checker remains 0 errors, and no
live operation was performed.

2026-12-10 LIVE-PREFLIGHT-01: user authorized a separate OPLA VM workflow using
the existing isolated `audit-lab`, without touching `csu-pilot`, `csu-test`,
source images, host networking or external systems. Added the read-only host
preflight `ci/live/host-preflight-opla.sh`; it has not been run from this
sandbox because libvirt/KVM host access is unavailable. Existing image inventory
was read-only: `debian_slave.qcow2` is standalone but guest OS inspection via
`virt-cat` failed in the sandbox due to libguestfs/supermin; other candidates
are Ubuntu/Kubernetes images or backing-chain derivatives and are not verified
OPLA role images. No VM was launched and no overlay was created.

2026-12-10 SCENARIO-FIX-01 / SEC-FIX-09: fixed the offline scenario runner to
honor `OPLA_SCENARIO_REPORT_DIR`; isolated simulation returned exit 0 and wrote
one JSON report. Added bounded XDP load cleanup for the post-attach receipt
failure path. Targeted tests passed 13/13; structural and documentation checks
passed; final `make ci-offline` returned exit 0 with 1057 tests and 14 skips.
The gate explicitly reports clang BPF compilation, kernel verifier, KVM, live
Zabbix/dashboard and network checks as NOT RUN/NOT TESTED. No VM, host network,
BPF attach or live traffic was executed by this sandbox.

2026-12-11 CANDIDATE-INSPECT-01: owner-host evidence became available at
`/mnt/data/opla-vm/evidence/opla-candidate-inspection-2026-12-10.txt`.
Read-only inspection establishes Debian GNU/Linux 13.5, x86_64, ext4 root,
8-GiB qcow2 with no backing chain, and the recorded SHA-256. `audit-lab` is
active and `csu-pilot`/`csu-test` are shut off. Candidate is accepted for a
separate overlay, but guest tools/runtime and the new `opla-lab`/`opla-runtime`
remain untested and uncreated; current sandbox still cannot access qemu:///system.

2026-12-10 CANDIDATE-INSPECT-01: added and syntax-checked the read-only
`ci/live/inspect-opla-candidate.sh`. Sandbox execution confirmed qcow2 metadata
and checksum access, but `virt-filesystems`/`virt-inspector` fail because
supermin cannot start, and qemu:///system fails with libvirt socket
`Operation not permitted`. No overlay, network, domain registration or source
image write was performed.

2026-12-11 OPLA-RUNTIME-PREP-01: added `ci/live/prepare-opla-runtime.sh`.
It requires the verified candidate SHA-256, refuses existing `opla-lab` or
`opla-runtime`, creates a separate 192.168.78.0/24 network with no forwarding,
creates only a 24-GiB qcow2 overlay, and defines a 2-vCPU/4-GiB single-NIC
domain. Preparation was not executed from this sandbox because the libvirt
socket is inaccessible; no host mutation was performed by Codex.

2026-12-11 SEC-FIX-10: hardened `bin/security-http.sh` against staging
check-to-install TOCTOU. The root-side Python handoff opens `/tmp/opla-l7.conf`
with `O_NOFOLLOW`, validates the held inode, copies from the descriptor and
atomically replaces the nginx target with fsync. Targeted staging tests passed
3/3; final `make ci-offline` passed 1057 tests with 14 skips and documentation
checks 0 errors. Remote guest execution remains NOT TESTED.

2026-12-11 OPLA-RUNTIME-PREP-01: owner host preparation succeeded: a 24-GiB
qcow2 overlay was created, `opla-lab` and `opla-runtime` were defined, and XML
evidence was recorded. Initial start failed because qemu uid 64055 could not
traverse/read the dedicated overlay path. The launcher now repairs permissions
only for `/mnt/data/opla-vm`, its `images` directory and the named overlay
before retry. No audit-lab, csu-* or source-image mutation was reported.

2026-12-11 OPLA-RUNTIME-START-02: owner host started `opla-runtime`
successfully. `domiflist` showed exactly one `vnet0` interface on `opla-lab`
with MAC `52:54:00:78:00:10`. A repeated start exposed an idempotency defect:
libvirt had changed overlay ownership, so operator `chmod` failed. Launcher now
does not rewrite an already readable overlay and treats repeated start safely.
Guest IP/SSH/readiness evidence is still pending.
- 2026-12-13 OPLA-RUNTIME-DEBUG-01: an owner-host attempt to restart reported
  `BLOCKED: dedicated overlay is missing or symlinked`; the subsequent
  `virbr78` TCP capture recorded 0 packets because no current VM was running.
  A stale/previous SSH close is not guest readiness evidence. `make ci-offline`
  was rerun on this checkout: 1057 tests passed, 14 skipped, documentation
  checks reported 0 errors. Overlay/domain inventory and current SSH evidence
  remain required.
2026-12-13 SEC-FIX-11: independent security review residual for
`xdp/deploy.sh` was fixed. The privileged handoff now validates and holds the
staging directory FD, then uses FD-relative `openat` semantics for every
payload; this removes the confirmed parent-path replacement window. Targeted
staging tests passed 8/8; full `make ci-offline` passed 1057 tests with 14
skips and documentation checks reported 0 errors. Kernel/live race behavior
remains NOT TESTED.
2026-12-13 OPLA-RUNTIME-FIX-02: host trace identified a first-run bug in
`prepare-opla-runtime.sh`: `df` was queried on the not-yet-created
`/mnt/data/opla-vm`, leaving the free-space value empty. The check now measures
the existing parent mount. Syntax, structural and diff checks pass; full
`make ci-offline` passed 1057 tests with 14 skips and documentation checks
reported 0 errors. Host-side `prepare` must be rerun to validate the fix.

2026-12-13 OPLA-RUNTIME-FIX-03: owner-host capture showed ARP requests arriving
on the dedicated tap without a guest response. The extracted candidate journal
records `e1000` renamed to `ens3`, while the generated domain had used `virtio`.
The domain template now requests `e1000` so it matches the observed candidate
driver and the provisioned `ens3` configuration. Repository syntax/diff checks
pass; the dedicated guest must be recreated or its XML updated and retested.
No LIVE readiness is claimed.

2026-12-13 OPLA-RUNTIME-READINESS-01: owner-host LIVE evidence now confirms
the dedicated guest is reachable on the isolated network. After the `ens1`
provisioning fix, ping to `192.168.78.10` succeeded with 0% loss; SSH key login
as `shalashovzk` succeeded; the guest reported `ens1 UP 192.168.78.10/24`, and
`networking` plus `ssh` were both `active`. This does not establish component,
isolation, recovery, or full TЗ acceptance.

2026-12-13 LIVE-DEMO-HANDOFF: added the module acceptance matrix, demonstration
runbook, demonstration readiness report and live acceptance report. They map
modules to offline/live/synthetic/manual evidence and specify the missing owner
permissions, stop/rollback rules and evidence requirements. LIVE_SCOPE remains
approved=false and was not modified; no VM, host, network, SSH or attack traffic
operation was performed. `zlab context` was attempted but could not open its
session database in the sandbox.

2026-12-13 CURRENT-STATE-RECONCILIATION: operator-provided `opla-runtime`,
`virbr78`, `192.168.78.1/24`, guest `192.168.78.10/24` and `ens1` were compared
with the retained `virbr177`/`virbr77`, `ens3` and ARP-failure records. The old
network/interface/ARP records are historical; later owner evidence resolves
guest reachability only. Current XML, forwarding, protected-domain state,
component services, backup and evidence manifest still require revalidation.
Original PDF, passport, practical work 11 and canonical work 3 remain absent.
No live command, VM mutation or scope change was performed.

2026-12-13 OPERATIONAL-DEMO-HANDOFF: executed safe local checks without
repeating the offline gate. `system resources` PASS exit 0 (read-only shared
monitoring inventory); `system services` PASS exit 0 but all services
NOT_STARTED; `system audit` static inventory PASS with overall NOT TESTED;
scenario validate/plan PASS for `syn-scan-baseline` with execution disabled.
`system versions` was BLOCKED by sandbox netlink denial. The existing
`tools/record-service-demo.py` was attempted and blocked when its unprivileged
AF_UNIX worker bind returned `Operation not permitted`; no artifact was
fabricated. No VM, SSH, network, BPF or attack operation occurred.

2026-12-14 SSH-VERIFIED-PROVISIONING-AUDIT: operator additionally confirmed
ED25519 host-key verification through the trusted console and successful
interactive SSH login to `opla-runtime`. ICMP remains unavailable but is not a
blocker while administrative SSH works. SSH/guest access is RESOLVED_BY_OPERATOR;
VM lifecycle, bridge/isolation and component evidence still require a current
manifest. The P0 blocker remains guest provisioning: required OPLA commands and
units are absent, nginx/Suricata/Zabbix inactive, and Apache2 owns TCP/80. No
VM, service, package or network change was made.

2026-12-14 DEPLOYMENT-CONSISTENCY-AUDIT: read-only review established
`ansible/site.yml` with explicit `opla_interface=ens1` as the Debian 13
dedicated-node path; Debian 12 image preparation and host lifecycle playbooks
remain separate. Authoritative dedicated-node telemetry is `local-bridge.py`
and secrets are `/opt/opla/monitoring/.env`. Only runtime ownership,
provenance and provisioning authorization remain operator decisions.

2026-12-14 FINAL-ENGINEERING-GATE: latest journal records targeted scenario
tests 12/12 and an intermediate `make ci-offline` 1064 tests with 14 skips;
the later fixture/umask gate was 1067/15 and is superseded by the operator gate
at 1068/0. Documentation checker
passed 74 Markdown/294 local links/29 CLI examples/0 errors. The earlier
9/9, 1061/14 and 1064/14 runs are intermediate historical results. Output explicitly
reported clang BPF, kernel verifier,
KVM, live Zabbix API/dashboard as NOT RUN/NOT TESTED. `git diff --check` remains
required after final documentation updates; LIVE_SCOPE remains unchanged.
2026-12-13 LIVE-EVIDENCE-INGEST: operator bundle
`operator-supplied/live-evidence/20261213T134136Z` was accessible and all
15 SHA-256 entries passed. It proves LIVE OBSERVED infrastructure inventory:
running `opla-runtime`, `virbr78`, guest `ens1`, SSH/Apache2/PostgreSQL. It does
not prove XDP, Suricata, nginx, Zabbix, telemetry, correlation or backup
functionality; integrated manifest remains BLOCKED.

2026-12-13 COLD-BACKUP: operator receipt confirms graceful shutdown, standalone
QCOW2 backup, qemu-img check/compare, read-only Debian/PostgreSQL/Apache/home
inspection and 11/11 SHA256 verification. Full disk backup, image integrity,
content equivalence, read-only inspection and original-VM post-restart health
are PASS; the recheck receipt hash is recorded in the cold-backup receipt.
Initial SSH failure remains historical; the subsequent strict-host-key recheck
is PASS.
Restored boot and database restore are not tested. QCOW2/XML/dump remain
outside the repository.

2026-12-13 INDEPENDENT-RESTORE: final operator evidence verifies restore boot,
working-image check/compare, isolated networking, database restore, row-count
comparison, loopback HTTP recovery and controlled shutdown. Restore SHA256 is
6/6, console logs 2/2 and final evidence 4/4. Original VM remains running;
restore VM is shut off with no interfaces. Full row-content equality and
ACL/ownership restoration remain NOT TESTED. Earlier cluster/socket and HTTP
failures are historical and preserved; networking.service failure is explained
by intentional absence of ens1.

2026-12-14 DEFENSIVE-READINESS: backup/restore acceptance is closed PASS, while
XDP, Suricata, nginx, Zabbix and telemetry remain LIVE NOT TESTED/BLOCKED. The
guest is Debian 13.5 with required executables absent. Deployment handoff is
documented in the existing matrix and runbook; no VM or service mutation was
performed.

2026-12-14 PACKAGE-READINESS: operator reports published branch
`development/autonomous-offline`, HEAD `a8dac168dc218bd12fd035a7153bb2e2baba48e2`,
and commits `d24468c`/`a8dac16` published. APT simulation is PASS (133 new,
0 upgraded, 0 removed; iproute2/nftables already installed). Docker Compose was
outside the simulation. Host root/VM storage availability is 34/32 GiB; guest
root has 5.3 GiB free and 3.5 GiB RAM available. Delivery is NOT TESTED,
installation NOT STARTED, and FULL LIVE remains BLOCKED.

2026-12-14 RELEASE_ACCEPTANCE_MODE: FEATURE FREEZE active. Current HEAD is
`e6866b0e64ac60183c95dafd9db826af230f51f0`; published commits are `d24468c`,
`a8dac16`, `e6866b0`. Compose-inclusive package estimate is 134 packages,
239.12 MiB download, 1266.36 MiB installed and 1505.48 MiB combined. Estimated
guest remaining space is 3.83 GiB including archives or 4.06 GiB excluding
archives; retain 2 GiB operational reserve subject to owner confirmation.
`PACKAGE_SIZE_ESTIMATION=PASS`. Container image footprint remains outside the estimate. No installation or
infrastructure mutation performed.

2026-12-14 ACCEPTANCE-EXECUTION: safe local checks only. `monitoring/compose.yaml`
parsed PASS (exit 0); Docker Compose unavailable (exit 1). No package manifest
with provenance/SHA/SBOM was found. `live-acceptance-output/manifest.json` remains
BLOCKED with 0 artifacts. Synthetic monitoring and Suricata contract tests:
32 run, 2 environment skips, exit 0. No live service or infrastructure changed.

2026-12-14 FINAL-RELEASE-ORCHESTRATION: published/current HEAD is
`7a8baa7e59764a90ddddc1da923a954d37b14061`; branch and origin reference agree.
External demo bundle contains REC-01 terminal log and MKV, SHA-256 verified
locally; raw media is not copied to Git. REC-02…REC-06, package provenance and
defensive component receipts remain unavailable.

2026-12-14 WAVE-1: four configured read-only agents completed bounded reviews.
DevOps: verified package manifest cannot be claimed; delivery/install blocked.
Security: package source is unpinned HTTP in the Debian 12 image path; network
isolation and Apache/nginx ownership remain live-unverified. Architect: Compose
keeps PostgreSQL internal and telemetry contexts are distinct. QA: safe scenario
and fixture checks are available; no live actions. Current HEAD is
`a636624ac009a549f9b4a24638e16ee607a5fe42`; no infrastructure was changed.

2026-12-14 HOST-ZABBIX-OBSERVATION: operator supplied host results show Docker,
containerd, Apache2 and PostgreSQL active; 33 GiB host storage available;
Zabbix 7.0.22 service/API/local HTTP health PASS. Containers are Greenbone, not
OPLA Compose. Host 10051 listens on all addresses; guest Zabbix, dashboard,
synthetic metric and image provenance remain NOT TESTED. No host state changed.

2026-12-14 WAVE-2: current checkout HEAD is `a636624ac009a549f9b4a24638e16ee607a5fe42`,
branch/origin agree, and existing staged state was preserved. Docker CLI is
present but Compose runtime/version check exits 1; Greenbone containers are
observed and not treated as OPLA. Host Zabbix HTTP/API evidence remains
operator-verified only; target Compose, image provenance, storage volumes,
isolation and guest component receipts remain blocked.

2026-12-14 WAVE-3: four real agents completed read-only offline provisioning
review. Compose syntax is PASS but runtime is BLOCKED (exit 1); mutable image
tags lack digests, package metadata is not delivery verification, and image/
volume/log overhead is unknown. Host/guest preservation and rollback decisions
are documented; no installation, pull, restart or live test occurred.

2026-12-14 WAVE-3.2: dedicated monitoring host provisionally selected. ADR-001
records proposed 4 vCPU/8 GiB/80 GiB capacity, persistent storage, provenance,
ownership, isolation, telemetry, backup and rollback gates. Implementation and
installation remain unauthorized. Local checkpoint drift: HEAD `ee62524`,
origin `a636624`, staging empty; no reset or forced reconciliation performed.
