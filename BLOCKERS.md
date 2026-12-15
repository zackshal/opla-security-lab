# OPLA blockers

OPLA-SEM-CI. GitLab main e4f2f7d, pipeline 3012859225 failed (portable).
Доступ к trace требует авторизации. Для полной приёмки отсутствуют реальный
многомашинный прогон и исходная квитанция событий 34/35 по прежнему пути.
Оригинальные задания и подтверждение сдачи преподавателем не предоставлены.

Текущий цикл разработки завершён со статусами:
`OFFLINE_ACCEPTANCE=PASS`, `COMPONENT_FUNCTIONAL_ACCEPTANCE=PASS` в пределах
выполненных проверок, `FULL_LIVE_ACCEPTANCE=BLOCKED`. Оставшийся blocker
относится только к отдельной полной многомашинной эксплуатационной приёмке;
verifier не ослаблялся, отсутствующие evidence не подменялись.

## FINAL_LIVE_ACCEPTANCE — 2026-12-13

- Correlation and incident registration are PASS SYNTHETIC only: 29 correlator
  tests and 28 service-process acceptance tests passed; live retained-log
  correlation is NOT TESTED.
- `ci/live/verify-evidence.py --check live-acceptance-output` remains BLOCKED:
  mandatory preflight, lifecycle, XDP/IDS before-after evidence and client
  continuity artifacts are missing. FULL_LIVE_ACCEPTANCE=PASS is not justified.

## Current reconciliation — 2026-12-13

### ACTIVE

- Acceptance execution found no dependency-complete Debian package manifest with
  versions, provenance, SBOM and SHA-256. Docker CLI is present but
  `docker compose version` exits 1 because the Compose plugin is unavailable.
  `monitoring/compose.yaml` parses successfully, but image pulls/storage/API
  health are NOT TESTED. The live manifest remains BLOCKED with zero artifacts.

- Host APT metadata exposes candidate versions and repository-index SHA values,
  but no downloaded `.deb` files, dependency-complete closure or SBOM. These
  SHA values are not delivery verification. `docker-compose-plugin` has no
  candidate; Compose/Zabbix image provenance and storage remain BLOCKED.
- Security review found the Debian 12 image path writes an unpinned HTTP
  backports source; this is a reproducibility/provenance risk for image
  preparation. It is not changed during feature freeze and remains outside the
  current Debian 13 guest acceptance.

- Host Zabbix observation is not OPLA guest acceptance: the running containers
  are Greenbone, while host Zabbix 7.0.22 exposes TCP/10051 on `0.0.0.0` and
  `::`. Preserve the existing host services, but require owner/network review
  before using this host monitoring endpoint for OPLA evidence.

- Wave 2 reconciliation confirms no Compose runtime/version/provenance receipt:
  Docker CLI exists, but `docker compose version` exits 1. Existing Greenbone
  containers must not be repurposed. OPLA image/volume requirements and
  non-disruptive monitoring placement remain unresolved.

- Wave 3 confirms OPLA Compose uses mutable tags (`postgres:16.10-alpine`,
  Zabbix `alpine-7.0.19`) without digests. Image layers, volumes, database,
  logs and temporary overhead are not measured; `CONTAINER_STORAGE_READINESS`
  remains BLOCKED despite 5.3 GiB guest free space and the proposed 2 GiB reserve.
- ADR-001 architecture is approved, but the operator selected the existing
  verified `opla-runtime` VM instead of a separate monitoring VM for this
  release. Target identity/inventory are operator-verified; package/OCI
  provenance, container storage, service ownership, authentication, network
  and rollback remain unmeasured or unresolved. See
  `docs/adr-monitoring-host.md`.
- The package source risk remains unresolved: Debian 12 image preparation writes
  an unpinned HTTP backports source. No change is made during feature freeze.

- External demo directory contains only REC-01 infrastructure terminal log/MKV;
  REC-02…REC-06 have no verified recording artifacts. The available recording
  is retained outside Git and does not prove component functionality.

- Package delivery remains NOT TESTED and installation NOT STARTED. APT
  dependency resolution is PASS for 133 new/0 upgraded/0 removed packages;
  `iproute2` and `nftables` are already present. Docker Compose was not part of
  that simulation, and Zabbix image sizes/provenance require a separate
  manifest. Guest has about 3.3 GiB usable deployment envelope if 2 GiB free
  must be retained; this is not installation authorization.

- Defensive LIVE acceptance remains blocked: the runtime lacks clang, bpftool,
  nginx, Suricata, Docker and Zabbix. XDP verifier/counter, Suricata EVE, nginx
  health, Zabbix metric and telemetry delivery receipts are absent. Provisioning
  requires approved package delivery, explicit data-interface ownership, a
  port-80 decision and bounded rollback.

- 2026-12-13 operator evidence bundle `operator-supplied/live-evidence/20261213T134136Z`
  was ingested; all 16 listed
  SHA-256 checks passed. It is LIVE OBSERVED inventory, not functional
  acceptance: nginx, Suricata, Zabbix, Docker, clang and bpftool are absent,
  and XDP/IDS/HTTP/monitoring functional evidence is still missing.

- Deployment capacity is bounded: guest has 24 GiB virtual disk, 7.5 GiB root,
  5.3 GiB free, 480 MiB swap, 2 vCPU/4 GiB RAM; host/VM storage is 92%/97%
  used. APT candidates exist but no packages or archive cache are present and
  the guest has no default route. Require a hashed dependency-complete `.deb`
  bundle over verified management SSH or separately approved apt proxy.
- PostgreSQL logical backup is operator-verified: `pg_dump -Fc db_customers`,
  `pg_restore --list` and SHA256SUMS 2/2 PASS for the 32 KiB directory; recovery
  state was unchanged. Host transfer via verified SSH/SCP, host DB integrity 2/2,
  libvirt domain/network/storage metadata and metadata integrity 3/3 are PASS.
  Cold-backup evidence confirms full disk backup, image integrity, content
  equivalence and read-only inspection PASS; SHA256SUMS are 12/12 PASS.
  Original VM post-restart health, strict SSH host-key verification and zero
  failed systemd units are now PASS. Restore boot, database restore and rollback
  evidence are also PASS; full row-content and ACL/ownership comparison remain
  NOT TESTED.
- Независимое восстановление cold image: boot, image check/compare и network
  isolation PASS; restore evidence 6/6 и исходный cold backup 12/12 PASS.
  `DATABASE_RESTORE=PASS`, row-count comparison PASS, loopback HTTP recovery
  PASS (200, 10703 bytes), cluster stop and graceful shutdown PASS. The final
  evidence bundle is 4/4 and console logs are 2/2. Full row-content and
  ACL/ownership comparison remain NOT TESTED. networking.service failure is
  expected because ens1 is intentionally absent in the isolated restore VM.
- Operator dependency simulation resolves 133 new packages with 0 upgrades and
  0 removals, but no package transfer or installation receipt is attached.
  QCOW2 uses `debian_slave.qcow2`; the 24 GiB MBR/DOS layout has a 7.53 GiB
  root, 480 MiB swap and approximately 16 GiB unallocated with an extended
  partition. Root expansion/repartitioning remains BLOCKED; a separate
  `/var/lib/opla`/monitoring filesystem or approved secondary disk requires a
  verified backup and explicit approval.

- 2026-12-14 operator inventory shows the guest is not an operational OPLA
  runtime: `bpftool`, `clang`, Suricata, nginx and Zabbix are absent; nginx,
  Suricata, Zabbix and OPLA/XDP/BPF units are inactive/absent. Apache2 already
  listens on TCP/80, creating a direct conflict with the repository's nginx
  deployment. PostgreSQL listens on TCP/5432; the repository monitoring compose
  file keeps PostgreSQL internal but still requires Docker Compose and Zabbix
  localhost ports.
- Canonical deployment is documented as `ansible/site.yml` on the dedicated
  Debian 13 guest with explicit `opla_interface=ens1`; Debian 12 image prep and
  host lifecycle playbooks remain separate. Runtime-only decisions remain:
  Apache2/nginx TCP/80 ownership, PostgreSQL/backup ownership, BPF digest and
  authorization to provision.

- `LIVE_SCOPE.json` remains `approved: false` with no host, resources,
  operations, limits or rollback. No live operation is authorized here.
- Current component acceptance remains incomplete: XDP verifier/attach,
  Suricata, nginx/HTTP, monitoring, live correlation, backup/restore and the
  complete evidence manifest require fresh host evidence.
- The original technical-assignment PDF, project passport, practical work №11
  and confirmed canonical variant №3 are absent.
- `zlab context` is unavailable because its state directory is outside this
  sandbox's writable boundary.
- The existing local service demonstration is blocked in this sandbox because
  AF_UNIX socket bind returns `Operation not permitted`; the demo tool's worker
  never reached `LISTENING`. This does not indicate a production service fault.

### RESOLVED_BY_OPERATOR (limited)

- SSH administrative access is resolved for the reported run: the operator
  verified the ED25519 host key through a trusted console and completed an
  interactive SSH login to `opla-runtime`. This does not prove component
  provisioning or full VM acceptance.
- Runtime reachability was resolved by the operator. `.agent-kit/STATE.md`
  records ping and SSH to `192.168.78.10`, guest `ens1 UP 192.168.78.10/24`,
  and active `networking`/`ssh`. This resolves the prior guest reachability
  blocker only; it is not full live acceptance.
- The later operator report identifies the active management bridge as
  `virbr78` and host address `192.168.78.1/24`; current isolation still needs
  one fresh host snapshot.
- SSH accessibility is now resolved by operator evidence: the ED25519 host key
  was verified through the trusted console and interactive SSH login succeeded.
  ICMP non-response is a separate network observation, not an SSH blocker.

- P0 provisioning blocker: the guest is a Debian 13 partial runtime, not an
  empty or disposable image. Existing Apache2, PostgreSQL 17 and `db_customers`
  data require preservation and ownership review before provisioning. OPLA
  dependencies and units are absent;
  nginx, Suricata and Zabbix are inactive. Apache2 owns TCP/80, creating a
  direct conflict with the repository nginx deployment. PostgreSQL on TCP/5432
  and the repository containerized PostgreSQL require explicit ownership review.
  Operator reports PostgreSQL cluster `online,recovery`, 156 MiB data directory
  and 20 KiB `/var/www`; no recovery-state change is authorized.
- Historical deployment alternatives are superseded by the canonical path
  above; only the runtime ownership, provenance and authorization decisions
  remain active.

### HISTORICAL

- `virbr177`/`192.168.77.0/24` in `docs/live-scope-audit-lab.json` is an old
  declarative plan, not authorization.
- `audit-lab`/`virbr77` in the 2026-12-10 passport is historical stand evidence.
- `e1000 -> ens3`, ARP failure and the zero-packet capture belong to the earlier
  runtime-debug phase before the later `ens1` provisioning fix.
- Statements that no suitable VM existed or that the guest was unreachable are
  retained historical inventory/debug statements.

### REQUIRES_REVALIDATION

- ICMP is UNKNOWN/CONTRADICTORY: an earlier record reported 0% loss, while the
  latest operator evidence reports no ICMP response. Preserve both records; do
  not infer network failure or success without a current bounded capture.
- Current `virbr78` XML, forwarding, routes, leases, domain XML, overlay hash,
  protected `csu-*` state and exact current VM state require one read-only
  host-preflight manifest.
- Current SSH success and service state must be captured in that same run before
  being used as LIVE acceptance evidence.

### SQLite diagnosis

Database: `/home/k3rnel_co0n/.local/state/zachary-codex/queue.sqlite`.
It exists, is owned by `k3rnel_co0n:k3rnel_co0n`, has mode `0644`, and its
parent is owned by the same user with mode `0775`. The sandbox permits reading
but denies writes outside the project workspace. `zlab` fails at
`PRAGMA journal_mode=WAL` with SQLite `OperationalError: unable to open database
file`; no active database lock was found. Minimal separate fix: grant write
access to this exact state directory or set `XDG_STATE_HOME` to an approved
writable directory. No database or security policy was changed.

- Final acceptance on 2026-12-14 remains PARTIAL: operator final offline gate passed
  (1068 tests, 0 skips) and service runtime passed 28/28, but LIVE_SCOPE is
  `approved: false`; repository LIVE acceptance remains blocked.
  host/libvirt/guest diagnostics. Full live release verdict is therefore blocked.
- `zlab context` could not initialize because the session state database was not
  openable from the sandbox; no fabricated note or state was written.
- Demonstration handoff is prepared, but operator approval is still missing:
  approve one named owner host, exact OPLA resource/bridge/CIDR/guest identity,
  read-only probes, named runtime lifecycle actions, safe synthetic-fixture
  injection, evidence output/retention, timeout/stop criteria, rollback owner,
  and backup-restore destination. See `docs/LIVE_ACCEPTANCE_REPORT.md`.

- Downloaded VM inventory is complete for the current folder: Kali 2026.2 VDI is
  a valid tested 7z archive but has VirtualBox NAT configuration; `Lab_VMs.rar`
  lists a Windows DC01/Win7/Win10 lab but 7-Zip cannot integrity-test its RAR5
  method (`Unsupported Method`). No Debian 12/13 OPLA guest image is present.
- The discovered practice materials are not OPLA. OPLA VM selection is therefore
  pending a separately provided Debian 12/13 x86_64 project stand and verified
  immutable backing chain; Kali/BWA/Windows images are not candidates for XDP
  acceptance.

- Host inventory is now partially resolved from user-provided direct Debian-host
  output: `/dev/kvm` exists with user ACL, libvirt is active, `audit-lab` is active,
  and `csu-pilot`/`csu-test` are persistent but shut off. Codex itself remains
  restricted: its sandbox lacks `/dev/kvm`, netlink and writable libvirt lock state.
- `csu-pilot` and `csu-test` purpose is not yet established. Their domain XML and
  seed ISO contents were not readable from Codex; only dominfo/domblklist/domiflist
  are available. Do not start or register another VM until guest OS/role and
  snapshots are identified on the host.

- Original-TЗ verification remains `UNCONFIRMED`: the newly inspected audit-stand
  directory and 15 lab assignments contain educational materials, not the OPLA
  technical assignment or passport. The exact missing inputs are the source PDF and
  project passport; the 15 assignments must not be substituted for them.
- Runtime execution remains blocked for this session because Codex cannot access the
  host libvirt socket. A host-side read-only inventory of XML, seed metadata, disk
  format/backing chains and snapshots is still required before selecting a VM.
- Assignment inventory is incomplete: file №11 is absent; №3 has three variants.
  Original №11 and canonical №3 must be supplied/selected before claiming a complete
  15-work package.

- Offline evidence synchronization: the 2026-12-08 historical report records 1051
  tests, while the current 2026-12-10 offline gate records 1055 tests and 14 skips.
  The historical artifact remains immutable; a new session manifest/report entry is
  needed before treating current evidence as the report baseline.
- Security review residual HIGH (offline fix applied 2026-12-13): `xdp/deploy.sh`
  now holds the validated staging directory FD and reads every payload relative
  to that FD. Targeted regression 8/8 and full offline gate 1057/14 pass.
  Kernel/filesystem race behavior remains NOT TESTED.
- Evidence provenance residual MEDIUM: fingerprint verification checks consistency of
  archived JSON, but does not independently authenticate the archive or source of the
  reported identity fields. This is not a live acceptance claim.

- The project passport was not located in the working tree or local Git refs during the 2026-12-07 inventory. Verification against its original requires a source copy.

- The pre-existing untracked `OPLA_Codex_Starter.zip` was present at session start but is no longer available in the workspace; no copy was found under `/tmp` or the project tree. Its text was read before it disappeared, and no replacement archive was fabricated. User decision is needed if the original artifact must be restored from an external copy.
- The original project technical-assignment PDF is not present in the checkout. The requirements matrix cites a PDF digest, but the file/digest pair could not be independently checked during this audit.
- The preferred ReportLab/LibreOffice PDF toolchain is unavailable or fails in
  this sandbox, but a verified black-and-white matplotlib PDF fallback is now
  generated from the same factual Markdown source. It is not a substitute for
  formatting review against the original educational requirements.
- Live acceptance remains incomplete: the operator reports `opla-runtime` running
  on `qemu:///system` with `virbr78`, `192.168.78.1/24`, guest
  `192.168.78.10/24`, `ens1`, and prior SSH-key success. These are current
  operator statements, not a current evidence manifest available to this
  checkout; classify them as REQUIRES_REVALIDATION. No kernel verifier, XDP
  attach, service, isolation, backup/restore or full acceptance result is claimed.
- CI reproducibility remains PARTIAL because workflow images and APT package versions are floating. Registry/APT access is unavailable in offline mode, so digest pinning was not changed in this session.
- Live authorization remains BLOCKED: `.agent-kit/LIVE_SCOPE.json` is unchanged
  with `approved:false`, no executable resource/operation allowlist, limits or
  rollback record. The previously received bounded-workflow authorization is not
  a substitute for the repository scope contract.
- The earlier `virbr177` declaration, `audit-lab`/`virbr77` inventory, `ens3`
  candidate mapping and ARP failure are HISTORICAL records. They remain
  preserved, but must not drive recreation or modification of the running
  `opla-runtime`. Existing `csu-pilot`, `csu-test`, `audit-lab`, source images,
  Tailscale, host routes and home network remain out of scope.
- XDP deployment handoff is statically hardened: the BPF object, source and build
  manifest are promoted to root-owned `/usr/local/lib/opla` and load uses that
  trusted object pathname; per-lab staging retains only the receipt. Publication
  uses a complete replacement tree and fail-closed `renameat2(RENAME_EXCHANGE)`;
  live crash-recovery and race-freedom remain NOT TESTED.
- SEC-FIX-08 offline refactor is complete across the XDP build/load, policy and
  fingerprint paths. Path propagation, quoting restriction, per-lab mode-700
  directory and object checks, destination ownership, durable writes and
  transaction-level publication are covered by offline tests and review.
  Kernel/filesystem crash-recovery and live race-freedom are not claimed.
- Host Admission collector defect is fixed: Docker `host`/`none` `null` IPAM is
  valid and bounded canonical-socket inventory is represented accurately. LIVE
  remains blocked because supplied host evidence contains Tailscale address
  `100.109.115.108` inside OPLA's `100.64.0.0/10` pool and namespace visibility
  is not independently host-attested. No interface was disabled or changed.
- Historical dedicated-runtime blocker: ARP reached the OPLA tap without a guest
  response; the candidate journal showed `e1000 -> ens3` while an earlier XML
  used `virtio`. Later operator notes report `ens1` and successful SSH, so the
  old blocker is not a request to recreate or update the VM. Current interface,
  domain XML, state and SSH identity still REQUIRE REVALIDATION from the owner
  host.

## Reconciled blocker classification — 2026-12-13

### Runtime reconciliation — 2026-12-13

Operator receipts now verify the guest Docker/Compose stack, localhost HTTP/API,
Zabbix host provisioning (49 items) and `monitoring/local-bridge.py --once`
delivery. These are not blockers. XDP remains blocked because the live snapshot
reports `loaded=0`, `mode=off`; Suricata remains blocked because its service and
control-event receipt are absent; nginx remains not tested and must use a port
other than Apache2 TCP/80. FULL LIVE remains blocked.

### ACTIVE

- `LIVE_SCOPE.json` remains unapproved and lacks a bounded executable scope,
  limits and rollback record.
- Current live evidence for the reported running `opla-runtime` is absent;
  component, isolation, backup and recovery acceptance remain unverified.
- Original technical-assignment PDF and project passport are absent.
- Practical work №11 is absent; work №3 has multiple variants without a
  canonical selection.

### RESOLVED_BY_OPERATOR (recorded evidence)

- `.agent-kit/STATE.md` records on 2026-12-13: ping succeeded, SSH key login
  succeeded, guest reported `ens1` with `192.168.78.10/24`, and `networking`/
  `ssh` were active. This resolves the earlier guest-unreachable observation for
  that recorded run only, not full acceptance.

### HISTORICAL

- `virbr177` declarative audit scope and `audit-lab`/`virbr77` inventory.
- Earlier `virtio`/`ens3` mismatch and ARP-no-reply observation.
- Earlier absence of a suitable OPLA VM and initial overlay/start failures.

### REQUIRES_REVALIDATION

- Current domain state `running`, exact XML, bridge membership, guest IP/interface
  and SSH identity.
- XDP, Suricata, nginx, monitoring, isolation, backup/restore and rollback.
- Exact relationship between current `virbr78`/`opla-lab` and historical
  `audit-lab`/`virbr77`; no automatic migration or recreation is authorized.
