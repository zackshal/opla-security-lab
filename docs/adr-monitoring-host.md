# ADR-001 — OPLA monitoring placement

- **Статус:** approved placement; implementation and installation not approved.
- **Approval:** `ADR_001_APPROVAL=OPERATOR_APPROVED`. The operator selected the
  existing verified `opla-runtime` VM; the earlier separate-monitoring-host
  direction is superseded for this release.
- **Дата решения:** 2026-12-14.
- **Контекст:** existing host already owns PostgreSQL/Zabbix/Exim4/Greenbone
  state. The selected target is the stateful `opla-runtime` guest: Debian 13.5
  amd64, kernel 6.12.90+deb13.1-amd64, 2 vCPU, 4 GiB RAM, 24 GiB virtual
  disk, 7.5 GiB root and 5.3 GiB free. Apache2 owns TCP/80 and PostgreSQL 17
  contains `db_customers`.
- **Решение:** размещать OPLA monitoring on the existing `opla-runtime` VM,
  preserving host services, guest Apache2, PostgreSQL, Exim4, Greenbone and
  host Zabbix unchanged. No second VM is required.
- **Capacity:** retain a mandatory 2 GiB free-space reserve. The theoretical
  deployment envelope is 3.3 GiB before image layers, volumes, logs and
  temporary overhead; actual container readiness is not verified.
- **Monitoring contexts:** choose exactly one OPLA telemetry mode per lab:
  host-side `monitoring/bridge.py` or guest-local `monitoring/local-bridge.py`.
- **Storage:** dedicated monitoring filesystem/volume; separate database, logs,
  retention and backup accounting. Acceptance requires measured image/volume/
  database/log/temporary overhead and independent restore evidence.
- **Network and ownership:** preserve management/data separation; TCP/10051,
  Apache2 TCP/80, nginx local port, authentication and endpoint ownership need
  explicit approval.
- **Provenance:** packages require exact versions, dependency closure, SBOM,
  source provenance and SHA-256 of delivered `.deb`; OCI images require
  immutable digests, platform/layer sizes, SBOM, provenance and SHA-256.
- **Rollback:** stop only newly introduced monitoring components, retain logs and
  outbox, restore staged package/config state, and re-check SSH, Apache2,
  PostgreSQL and Exim4. Do not repurpose Greenbone storage.

## Alternatives and approval gates

| Alternative | Decision | Rationale |
|---|---|---|
| Existing `opla-runtime` guest | Selected | Avoids creating another VM; requires measured storage and bounded rollback. |
| Separate monitoring host and volume | Superseded for this release | Retain as future alternative only. |
| Reuse Greenbone/Zabbix host containers | Rejected | Ownership and provenance are not OPLA-controlled. |
| Replace Apache2/PostgreSQL/Exim4 | Rejected | Disruptive and unauthorized. |

Approval gates after this architectural decision still require host
identity/owner/network, measured capacity and retention,
package/OCI evidence, service ownership, authentication, telemetry context,
backup destination, rollback owner, stop condition and evidence retention.

`MONITORING_TARGET=opla-runtime`; `MONITORING_HOST_IDENTITY=OPERATOR_VERIFIED`;
`MONITORING_HOST_INVENTORY=OPERATOR_VERIFIED`;
`MONITORING_HOST_READINESS=NOT_TESTED`. This ADR does not authorize deployment.
