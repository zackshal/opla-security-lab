#!/usr/bin/env python3
"""Manage persistent, user-owned Debian KVM guests for the OPLA lab."""
from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import shutil
import shlex
import socket
import stat
import subprocess
import time
import tomllib
from pathlib import Path

MARKER = "opla-persistent-vms-v1"
RUNTIME_MARKER = "opla-persistent-vms-runtime-v1"
PROFILE_MARKER = "opla-persistent-vms-profile-v1"
DEFAULT_CONFIG = Path.home() / ".config/opla-security-lab/vms.toml"
QEMU = "qemu-system-x86_64"
OVMF_CODE = "/usr/share/OVMF/OVMF_CODE_4M.fd"
OVMF_VARS = "/usr/share/OVMF/OVMF_VARS_4M.fd"


def fail(message: str) -> None:
    raise SystemExit(f"OPLA VM: {message}")


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=True, text=True, **kwargs)


def ensure_ssh_agent(private_key: Path) -> None:
    """Start a user agent when needed and load the configured key once."""
    probe = subprocess.run(["ssh-add", "-l"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
    listed = probe.returncode == 0
    if not listed:
        if probe.returncode not in (1,):
            result = run(["ssh-agent", "-s"], capture_output=True)
            for name in ("SSH_AUTH_SOCK", "SSH_AGENT_PID"):
                match = re.search(rf"{name}=([^;]+);", result.stdout)
                if match:
                    os.environ[name] = match.group(1)
        run(["ssh-add", str(private_key)])


def toml_scalar(value) -> str:
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=True)
    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is int:
        return str(value)
    if isinstance(value, list) and all(isinstance(item, (str, int, bool)) for item in value):
        return "[" + ", ".join(toml_scalar(item) for item in value) + "]"
    fail("configuration contains an unsupported TOML value")


def save_config(cfg: dict, path: Path) -> None:
    lines = []
    for key, value in cfg.items():
        if key == "vm" or key.startswith("_"):
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
            fail(f"unsupported configuration key: {key}")
        lines.append(f"{key} = {toml_scalar(value)}")
    for vm in cfg["vm"]:
        lines.extend(("", "[[vm]]"))
        for key, value in vm.items():
            if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
                fail(f"unsupported VM configuration key: {key}")
            lines.append(f"{key} = {toml_scalar(value)}")
    path.write_text("\n".join(lines) + "\n")
    path.chmod(0o600)


def load_config(path: Path) -> tuple[dict, str]:
    try:
        raw = path.read_bytes()
        cfg = tomllib.loads(raw.decode())
    except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
        fail(f"cannot read config {path}: {exc}")
    required = ("lab_name", "base_image", "base_image_sha256", "ssh_user",
                "ssh_public_key", "ssh_private_key", "data_multicast", "vm")
    if any(key not in cfg for key in required):
        fail("config is missing a required field; start from deploy/vms.example.toml")
    unknown = set(cfg) - {*required, "state_dir", "internet_access"}
    if unknown:
        fail(f"unsupported configuration fields: {', '.join(sorted(unknown))}")
    name = cfg["lab_name"]
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,23}", name):
        fail("lab_name must start with a letter and contain only lowercase letters, digits, or hyphens (max 24)")
    if not isinstance(cfg["base_image_sha256"], str) or not re.fullmatch(r"[a-fA-F0-9]{64}", cfg["base_image_sha256"]):
        fail("base_image_sha256 must contain the verified 64-character SHA-256")
    if not isinstance(cfg["ssh_user"], str) or not re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", cfg["ssh_user"]):
        fail("ssh_user is not a valid Linux account name")
    for key in ("base_image", "ssh_public_key", "ssh_private_key"):
        if not isinstance(cfg[key], str) or not cfg[key]:
            fail(f"{key} must be a non-empty path")
        value = Path(os.path.expandvars(os.path.expanduser(cfg[key])))
        if not value.is_absolute():
            value = path.parent / value
        cfg[key] = os.path.abspath(value)
    if not isinstance(cfg["vm"], list) or not cfg["vm"]:
        fail("configure at least one [[vm]] entry")
    if len(cfg["vm"]) > 16:
        fail("at most 16 VMs are supported by this configuration")

    addresses, networks, names, ports, macs = set(), set(), set(), set(), set()
    for vm in cfg["vm"]:
        if not isinstance(vm, dict):
            fail("each [[vm]] entry must be a table")
        unknown = set(vm) - {"name", "hostname", "role", "address", "ssh_port", "vcpus",
                             "memory_mib", "disk_gib", "management_mac", "data_mac"}
        if unknown:
            fail(f"unsupported settings for {vm.get('name', 'unnamed VM')}: {', '.join(sorted(unknown))}")
        for key in ("name", "hostname", "role", "address", "ssh_port", "vcpus",
                    "memory_mib", "disk_gib", "management_mac", "data_mac"):
            if key not in vm:
                fail(f"VM entry is missing {key}")
        if not isinstance(vm["name"], str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,23}", vm["name"]):
            fail(f"invalid VM name: {vm['name']!r}")
        if vm["name"] in names:
            fail(f"duplicate VM name: {vm['name']}")
        names.add(vm["name"])
        if not isinstance(vm["hostname"], str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,62}", vm["hostname"]):
            fail(f"invalid hostname for {vm['name']}")
        if not isinstance(vm["role"], str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", vm["role"]):
            fail(f"invalid role for {vm['name']}")
        try:
            address = ipaddress.ip_interface(vm["address"])
        except (ValueError, TypeError):
            fail(f"invalid data address for {vm['name']}")
        if address.version != 4 or address.ip in (address.network.network_address, address.network.broadcast_address):
            fail(f"{vm['name']} needs a usable IPv4 data address")
        if not address.ip.is_private or address.ip.is_loopback or address.ip.is_link_local or address.ip.is_multicast:
            fail(f"{vm['name']} data address must be private IPv4")
        if addresses and address.network not in networks:
            fail("all VM data addresses must use the same subnet")
        networks.add(address.network)
        if str(address.ip) in addresses:
            fail(f"duplicate data address: {address.ip}")
        addresses.add(str(address.ip))
        for key, low, high in (("ssh_port", 1024, 65535), ("vcpus", 1, 32),
                                ("memory_mib", 512, 131072), ("disk_gib", 8, 1024)):
            if type(vm[key]) is not int or not low <= vm[key] <= high:
                fail(f"{vm['name']}.{key} must be an integer from {low} to {high}")
        if vm["ssh_port"] in ports:
            fail(f"duplicate SSH port: {vm['ssh_port']}")
        ports.add(vm["ssh_port"])
        for key in ("management_mac", "data_mac"):
            if not isinstance(vm[key], str):
                fail(f"invalid {key} for {vm['name']}")
            mac = vm[key].lower()
            first_octet = int(mac[:2], 16) if re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", mac) else 0
            if not re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", mac) or first_octet & 3 != 2 or mac in macs:
                fail(f"invalid or duplicate {key} for {vm['name']}")
            vm[key] = mac
            macs.add(mac)

    try:
        value = cfg["data_multicast"]
        if value == "auto":
            seed = f"{os.getuid()}:{cfg.get('state_dir', '')}:{cfg['lab_name']}".encode()
            token = hashlib.sha256(seed).digest()
            group_ip = ipaddress.ip_address(bytes((239, 255, token[0], token[1])))
            port = 30000 + int.from_bytes(token[2:4], "big") % 30000
        else:
            if not isinstance(value, str):
                raise ValueError
            group, port_text = value.rsplit(":", 1)
            group_ip = ipaddress.ip_address(group)
            port = int(port_text)
    except (ValueError, AttributeError):
        fail("data_multicast must be 'auto' or an IPv4 multicast address and UDP port")
    if not group_ip.is_multicast or not group_ip in ipaddress.ip_network("239.255.0.0/16") or not 1024 <= port <= 65535:
        fail("data_multicast must use 239.255.0.0/16 and a port from 1024 to 65535")
    cfg["_multicast"] = f"{group_ip}:{port}"
    if not isinstance(cfg.get("internet_access", False), bool):
        fail("internet_access must be true or false")
    canonical = json.dumps(cfg, sort_keys=True, separators=(",", ":")).encode()
    return cfg, hashlib.sha256(canonical).hexdigest()


def remove_profile(path: Path, answer: str) -> None:
    marker = path.with_name(path.name + ".opla-owned")
    for candidate in (path, marker):
        try:
            info = candidate.lstat()
        except OSError as exc:
            fail(f"profile ownership file is missing or unreadable: {candidate}: {exc}")
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
            fail(f"refusing unsafe profile ownership file: {candidate}")
    if marker.read_text().strip() != PROFILE_MARKER:
        fail(f"profile is not marked as project-owned: {path}")
    cfg, _ = load_config(path)
    state_root, lab_dir, runtime_root = paths(cfg)
    if state_root.exists():
        if state_root.is_symlink() or not state_root.is_dir() or state_root.stat().st_uid != os.getuid():
            fail(f"VM state root is unsafe: {state_root}")
        if any(state_root.iterdir()):
            fail(f"VM state remains; destroy all project VM labs first: {state_root}")
    expected = f"DELETE OPLA PROFILE {cfg['lab_name']}"
    if answer != expected:
        fail("cancelled; VM profile retained")
    runtime_lab = runtime_path(lab_dir, runtime_root)
    if runtime_lab.exists():
        runtime_marker = runtime_lab / ".opla-owned"
        if (runtime_lab.is_symlink() or not runtime_lab.is_dir() or
                runtime_lab.stat().st_uid != os.getuid() or runtime_marker.is_symlink() or
                not runtime_marker.is_file() or runtime_marker.stat().st_uid != os.getuid() or
                runtime_marker.stat().st_nlink != 1 or runtime_marker.read_text().strip() != RUNTIME_MARKER):
            fail(f"QEMU runtime state is unsafe: {runtime_lab}")
        if any(entry.name != ".opla-owned" for entry in runtime_lab.iterdir()):
            fail(f"QEMU runtime state remains; stop and destroy its VM lab first: {runtime_lab}")
        runtime_marker.unlink()
        runtime_lab.rmdir()
    path.unlink()
    marker.unlink()
    print(f"Owned VM profile removed; parent directory retained: {path.parent}")


def paths(cfg: dict) -> tuple[Path, Path, Path]:
    configured_root = cfg.get("state_dir", "~/.local/share/opla-security-lab/vms")
    if not isinstance(configured_root, str) or not configured_root:
        fail("state_dir must be a non-empty path")
    home = Path.home().resolve()
    state_root = Path(os.path.expandvars(os.path.expanduser(configured_root)))
    if not state_root.is_absolute():
        state_root = home / state_root
    state_root = Path(os.path.abspath(state_root))
    if not state_root.is_relative_to(home):
        fail("state_dir must be inside the current user's home directory")
    repository = Path(__file__).resolve().parents[1]
    if state_root.is_relative_to(repository):
        fail("state_dir must be outside the repository checkout")
    cursor = state_root
    while cursor != home:
        if cursor.is_symlink():
            fail(f"refusing symlinked state path component: {cursor}")
        cursor = cursor.parent
    lab_dir = state_root / cfg["lab_name"]
    runtime_root = Path(f"/tmp/opla-{os.getuid()}")
    runtime_lab = runtime_path(lab_dir, runtime_root)
    for path in (state_root, lab_dir, runtime_root, runtime_lab):
        if path.is_symlink():
            fail(f"refusing symlinked state path: {path}")
    return state_root, lab_dir, runtime_root


def runtime_path(lab_dir: Path, runtime_root: Path) -> Path:
    suffix = hashlib.sha256(str(lab_dir).encode()).hexdigest()[:10]
    return runtime_root / f"{lab_dir.name}-{suffix}"


def state(cfg: dict, config_hash: str, create: bool = False) -> tuple[Path, Path, Path]:
    state_root, lab_dir, runtime_root = paths(cfg)
    if not create:
        for directory in (state_root, lab_dir):
            if not directory.is_dir() or directory.is_symlink() or directory.stat().st_uid != os.getuid():
                fail(f"VM state directory is missing or not owned by this user: {directory}")
            if directory.stat().st_mode & 0o077:
                fail(f"VM state directory permissions must be private (0700): {directory}")
    if create:
        state_root.mkdir(parents=True, exist_ok=True, mode=0o700)
        if state_root.stat().st_uid != os.getuid() or not state_root.is_dir():
            fail(f"VM state root is not a directory owned by this user: {state_root}")
        if state_root.stat().st_mode & 0o077:
            fail(f"VM state root permissions must be private (0700): {state_root}")
        lab_dir.mkdir(mode=0o700, exist_ok=True)
        if lab_dir.stat().st_uid != os.getuid():
            fail(f"VM state is not owned by this user: {lab_dir}")
        marker = lab_dir / ".opla-owned"
        if marker.is_symlink():
            fail(f"refusing symlinked ownership marker: {marker}")
        if not marker.exists():
            if any(lab_dir.iterdir()):
                fail(f"state directory is not empty and has no ownership marker: {lab_dir}")
            marker.write_text(MARKER + "\n")
            (lab_dir / "config.sha256").write_text(config_hash + "\n")
            save_config(cfg, lab_dir / "config.toml")
            marker.chmod(0o600)
            (lab_dir / "config.sha256").chmod(0o600)
        if not marker.is_file() or marker.stat().st_uid != os.getuid() or marker.read_text().strip() != MARKER:
            fail(f"unknown ownership marker: {marker}")
        saved = lab_dir / "config.sha256"
        if not saved.is_file() or saved.is_symlink() or saved.stat().st_uid != os.getuid() or saved.read_text().strip() != config_hash:
            fail("configuration differs from this VM lab; use the original config or destroy and recreate the lab")
        saved_config = lab_dir / "config.toml"
        if not saved_config.is_file() or saved_config.is_symlink() or saved_config.stat().st_uid != os.getuid():
            fail("saved VM configuration is missing or unsafe")
        lab_dir.chmod(0o700)
        runtime_root.mkdir(parents=True, exist_ok=True, mode=0o700)
        if runtime_root.stat().st_uid != os.getuid():
            fail(f"runtime directory is not owned by this user: {runtime_root}")
        runtime_root.chmod(0o700)
        runtime_lab = runtime_path(lab_dir, runtime_root)
        if runtime_lab.is_symlink():
            fail(f"refusing symlinked runtime state: {runtime_lab}")
        runtime_lab.mkdir(mode=0o700, exist_ok=True)
        if not runtime_lab.is_dir() or runtime_lab.stat().st_uid != os.getuid():
            fail(f"runtime state is not owned by this user: {runtime_lab}")
        runtime_marker = runtime_lab / ".opla-owned"
        if runtime_marker.is_symlink():
            fail(f"refusing symlinked runtime marker: {runtime_marker}")
        if not runtime_marker.exists():
            if any(runtime_lab.iterdir()):
                fail(f"runtime state is not empty and has no ownership marker: {runtime_lab}")
            runtime_marker.write_text(RUNTIME_MARKER + "\n")
            runtime_marker.chmod(0o600)
        if not runtime_marker.is_file() or runtime_marker.stat().st_uid != os.getuid() or runtime_marker.read_text().strip() != RUNTIME_MARKER:
            fail(f"unknown runtime ownership marker: {runtime_marker}")
        runtime_expected = {".opla-owned"}
        runtime_expected.update(f"{vm['name']}.{suffix}" for vm in cfg["vm"] for suffix in ("pid", "sock"))
        for entry in runtime_lab.iterdir():
            expected_type = stat.S_ISSOCK(entry.lstat().st_mode) if entry.suffix == ".sock" else stat.S_ISREG(entry.lstat().st_mode)
            if entry.name not in runtime_expected or entry.is_symlink() or not expected_type or entry.stat().st_uid != os.getuid():
                fail(f"unrecognized QEMU runtime state: {entry}")
        runtime_lab.chmod(0o700)
    else:
        marker = lab_dir / ".opla-owned"
        saved = lab_dir / "config.sha256"
        if not marker.is_file() or marker.is_symlink() or marker.stat().st_uid != os.getuid() or marker.read_text().strip() != MARKER:
            fail(f"VM lab is not marked as project-owned: {lab_dir}")
        if not saved.is_file() or saved.is_symlink() or saved.stat().st_uid != os.getuid() or saved.read_text().strip() != config_hash:
            fail("configuration differs from the configuration used to create this VM lab")
        saved_config = lab_dir / "config.toml"
        if not saved_config.is_file() or saved_config.is_symlink() or saved_config.stat().st_uid != os.getuid():
            fail("saved VM configuration is missing or unsafe")
        if lab_dir.stat().st_uid != os.getuid():
            fail(f"VM state is not owned by this user: {lab_dir}")
    return state_root, lab_dir, runtime_root


def vm_paths(lab_dir: Path, runtime_root: Path, vm: dict) -> dict[str, Path]:
    stem = vm["name"]
    runtime_lab = runtime_path(lab_dir, runtime_root)
    return {"disk": lab_dir / f"{stem}.qcow2", "seed": lab_dir / f"{stem}.seed.iso",
            "user": lab_dir / f"{stem}.user-data", "network": lab_dir / f"{stem}.network-config",
            "meta": lab_dir / f"{stem}.meta-data", "uefi": lab_dir / f"{stem}.uefi-vars.fd",
            "serial": lab_dir / f"{stem}.serial.log",
            "pid": runtime_lab / f"{stem}.pid", "qmp": runtime_lab / f"{stem}.sock"}


def qmp(path: Path, command: str) -> dict:
    if path.is_symlink() or not path.is_socket() or path.stat().st_uid != os.getuid():
        fail(f"refusing unsafe QEMU monitor socket: {path}")
    try:
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(3)
            sock.connect(str(path))
            stream = sock.makefile("rwb", buffering=0)
            json.loads(stream.readline())
            stream.write(b'{"execute":"qmp_capabilities"}\r\n')
            json.loads(stream.readline())
            stream.write(json.dumps({"execute": command}).encode() + b"\r\n")
            return json.loads(stream.readline())
    except (OSError, ValueError, TypeError) as exc:
        fail(f"QEMU monitor command failed for {path}: {exc}")


def running(files: dict[str, Path], vm: dict) -> bool:
    if files["pid"].is_symlink() or files["qmp"].is_symlink():
        fail(f"refusing symlinked QEMU process state for {vm['name']}")
    markers = (f"opla-{vm['name']}", str(files["disk"]), str(files["qmp"]), str(files["pid"]))
    pids = []
    for cmd in Path("/proc").glob("[0-9]*/cmdline"):
        try:
            argv = cmd.read_bytes().decode(errors="replace").split("\0")
        except OSError:
            continue
        if all(any(marker in arg for arg in argv) for marker in markers):
            pids.append(int(cmd.parent.name))
    if not pids:
        return False
    if not files["qmp"].is_socket() or files["qmp"].stat().st_uid != os.getuid():
        return True
    try:
        return qmp(files["qmp"], "query-status").get("return", {}).get("status") != "shutdown"
    except (OSError, json.JSONDecodeError, ConnectionError, TimeoutError):
        return True


def check_ssh_ports(cfg: dict, lab_dir: Path, runtime_root: Path) -> None:
    for vm in cfg["vm"]:
        files = vm_paths(lab_dir, runtime_root, vm)
        if running(files, vm):
            continue
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", vm["ssh_port"]))
            except OSError:
                fail(f"SSH forwarding port {vm['ssh_port']} is already in use")


def cloud_files(cfg: dict, vm: dict, files: dict[str, Path]) -> None:
    key_path = Path(os.path.expanduser(cfg["ssh_public_key"]))
    try:
        key = key_path.read_text().strip()
    except OSError as exc:
        fail(f"cannot read SSH public key {key_path}: {exc}")
    if not re.fullmatch(r"(?:ssh-ed25519|ssh-rsa|ecdsa-sha2-nistp\d+) [A-Za-z0-9+/=]+(?: .*)?", key):
        fail(f"unsupported or malformed SSH public key: {key_path}")
    quote = json.dumps
    user_data = ("#cloud-config\n" f"hostname: {vm['hostname']}\nmanage_etc_hosts: true\n"
                 "ssh_pwauth: false\ndisable_root: true\nusers: [default]\n"
                 f"ssh_authorized_keys:\n  - {quote(key)}\n"
                 "write_files:\n"
                 f"  - path: /tmp/opla-authorized-key\n    permissions: '0600'\n    content: {quote(key)}\n"
                 "runcmd:\n"
                 f"  - [sh, -c, \"id -u {cfg['ssh_user']} >/dev/null 2>&1 || useradd --create-home --user-group --shell /bin/bash {cfg['ssh_user']}; "
                 f"install -d -m 700 -o {cfg['ssh_user']} -g {cfg['ssh_user']} /home/{cfg['ssh_user']}/.ssh; "
                 f"install -m 600 -o {cfg['ssh_user']} -g {cfg['ssh_user']} /tmp/opla-authorized-key /home/{cfg['ssh_user']}/.ssh/authorized_keys\"]\n")
    network_data = ("version: 2\nethernets:\n  management:\n"
                    f"    match:\n      macaddress: \"{vm['management_mac']}\"\n    set-name: mgmt0\n"
                    "    dhcp4: true\n    dhcp6: false\n    optional: true\n  laboratory:\n"
                    f"    match:\n      macaddress: \"{vm['data_mac']}\"\n    set-name: lab0\n"
                    f"    addresses: [{vm['address']}]\n    dhcp4: false\n    dhcp6: false\n    optional: true\n")
    files["user"].write_text(user_data)
    files["network"].write_text(network_data)
    files["meta"].write_text(json.dumps({"instance-id": f"opla-{cfg['lab_name']}-{vm['name']}", "local-hostname": vm["hostname"]}) + "\n")
    for name in ("user", "network", "meta"):
        files[name].chmod(0o600)


def create_disk(vm: dict, files: dict[str, Path], image: Path) -> None:
    if files["disk"].exists():
        info = files["disk"].lstat()
        if not stat.S_ISREG(info.st_mode) or files["disk"].is_symlink() or info.st_uid != os.getuid() or info.st_nlink != 1:
            fail(f"unsafe VM disk path: {files['disk']}")
        return
    info = json.loads(run(["qemu-img", "info", "--output=json", str(image)], capture_output=True).stdout)
    if info.get("format") != "qcow2":
        fail("base_image must be a qcow2 cloud image")
    run(["qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", str(image),
         str(files["disk"]), f"{vm['disk_gib']}G"])


def launch(cfg: dict, vm: dict, files: dict[str, Path], image: Path) -> None:
    for key, path in files.items():
        if path.is_symlink():
            fail(f"refusing symlinked VM file: {path}")
        if path.exists():
            info = path.lstat()
            valid_type = stat.S_ISSOCK(info.st_mode) if key == "qmp" else stat.S_ISREG(info.st_mode)
            if not valid_type or info.st_uid != os.getuid() or (key != "qmp" and info.st_nlink != 1):
                fail(f"refusing unsafe VM file: {path}")
    if len(str(files["qmp"])) > 100:
        fail("runtime path is too long for a QEMU Unix socket")
    if running(files, vm):
        print(f"{vm['name']}: already running")
        return
    if files["qmp"].exists():
        files["qmp"].unlink()
    if files["pid"].exists():
        files["pid"].unlink()
    if not files["seed"].exists():
        cloud_files(cfg, vm, files)
        run(["cloud-localds", f"--network-config={files['network']}", str(files["seed"]),
             str(files["user"]), str(files["meta"])])
        files["seed"].chmod(0o600)
    if not files["uefi"].exists():
        if not Path(OVMF_CODE).is_file() or not Path(OVMF_VARS).is_file():
            fail(f"UEFI firmware is required: install {OVMF_CODE} and {OVMF_VARS}")
        shutil.copyfile(OVMF_VARS, files["uefi"])
        files["uefi"].chmod(0o600)
    create_disk(vm, files, image)
    net = ["-netdev", f"user,id=mgmt,restrict={'off' if cfg.get('internet_access', False) else 'on'},hostfwd=tcp:127.0.0.1:{vm['ssh_port']}-:22",
           "-device", f"virtio-net-pci,netdev=mgmt,mac={vm['management_mac']}",
           "-netdev", f"socket,id=lab,mcast={cfg['_multicast'].split(':')[0]}:{cfg['_multicast'].split(':')[1]},localaddr=127.0.0.1",
           "-device", f"virtio-net-pci,netdev=lab,mac={vm['data_mac']}"]
    command = [QEMU, "-name", f"opla-{vm['name']}", "-machine", "q35,accel=kvm", "-cpu", "host",
               "-smp", str(vm["vcpus"]), "-m", str(vm["memory_mib"]), "-nodefaults", "-display", "none",
               "-monitor", "none", "-serial", f"file:{files['serial']}", "-no-reboot", "-daemonize",
               "-pidfile", str(files["pid"]), "-qmp", f"unix:{files['qmp']},server=on,wait=off",
               "-drive", f"if=pflash,format=raw,readonly=on,file={OVMF_CODE}",
               "-drive", f"if=pflash,format=raw,file={files['uefi']}",
               "-device", "virtio-scsi-pci,id=scsi0",
               "-drive", f"file={files['disk']},if=none,id=disk,format=qcow2",
               "-device", "scsi-hd,drive=disk",
               "-drive", f"file={files['seed']},if=none,id=seed,format=raw,readonly=on",
               "-device", "scsi-cd,drive=seed", *net]
    try:
        run(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "").strip()
        fail(f"QEMU failed for {vm['name']}: {detail or exc}")
    for _ in range(50):
        if running(files, vm):
            print(f"{vm['name']}: SSH operator command: ssh -i {cfg['ssh_private_key']} -p {vm['ssh_port']} {cfg['ssh_user']}@127.0.0.1")
            return
        time.sleep(0.1)
    fail(f"QEMU did not become ready for {vm['name']}; inspect {files['serial']}")


def inventory(cfg: dict, lab_dir: Path) -> Path:
    path = lab_dir / "inventory.ini"
    if path.is_symlink():
        fail(f"refusing symlinked Ansible inventory: {path}")
    if path.exists():
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1:
            fail(f"refusing unsafe Ansible inventory: {path}")
    lines = ["[all_opla_vms]"]
    hosts = {}
    for vm in cfg["vm"]:
        key = str(Path(cfg["ssh_private_key"]).expanduser())
        if any(c.isspace() for c in key) or "'" in key:
            fail("SSH key path must not contain whitespace or single quotes for Ansible inventory")
        known_hosts = str(lab_dir / "known_hosts")
        if any(c.isspace() for c in known_hosts) or "'" in known_hosts:
            fail("VM state path must not contain whitespace or single quotes for Ansible inventory")
        hosts[vm["name"]] = (f"{vm['name']} opla_lab_name={cfg['lab_name']} "
                     f"opla_vm_name={vm['name']} opla_role={vm['role']} "
                     f"opla_hostname={vm['hostname']} opla_data_address={vm['address']} "
                     f"ansible_host=127.0.0.1 ansible_port={vm['ssh_port']} "
                     f"ansible_user={cfg['ssh_user']} ansible_ssh_private_key_file={shlex.quote(key)} "
                     f"ansible_ssh_common_args={shlex.quote('-o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=' + known_hosts)} "
                     "ansible_python_interpreter=/usr/bin/python3")
    lines.extend(hosts.values())
    lines.extend(("", "[opla_hosts]", *hosts.keys(), "", "[opla]"))
    lines.extend(vm["name"] for vm in cfg["vm"] if vm["role"] == "sensor")
    for role in sorted({vm["role"] for vm in cfg["vm"]}):
        lines.extend(("", f"[opla_{role}]"))
        lines.extend(vm["name"] for vm in cfg["vm"] if vm["role"] == role)
    path.write_text("\n".join(lines) + "\n")
    path.chmod(0o600)
    return path


def stop(cfg: dict, lab_dir: Path, runtime_root: Path) -> None:
    for vm in cfg["vm"]:
        files = vm_paths(lab_dir, runtime_root, vm)
        if not running(files, vm):
            print(f"{vm['name']}: stopped")
            continue
        qmp(files["qmp"], "system_powerdown")
        for _ in range(120):
            if not running(files, vm):
                break
            time.sleep(1)
        else:
            fail(f"{vm['name']} did not shut down cleanly; VM data retained")
        for key in ("pid", "qmp"):
            files[key].unlink(missing_ok=True)
        print(f"{vm['name']}: stopped")


def prepare(cfg: dict, lab_dir: Path) -> Path:
    source = Path(os.path.expanduser(cfg["base_image"]))
    if source.is_symlink() or not source.is_file():
        fail("base_image must be a regular, non-symlink file")
    image = source.resolve(strict=True)
    digest = hashlib.sha256()
    with image.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual.lower() != cfg["base_image_sha256"].lower():
        fail("base image SHA-256 does not match the configured digest")
    if os.geteuid() == 0:
        fail("run as an unprivileged user with access to /dev/kvm")
    if not os.access("/dev/kvm", os.R_OK | os.W_OK):
        fail("/dev/kvm is not accessible; enable KVM and add this user to the kvm group")
    for tool in (QEMU, "qemu-img", "cloud-localds", "ssh"):
        if not shutil.which(tool):
            fail(f"required command is missing: {tool}")
    public_key = Path(cfg["ssh_public_key"]).expanduser()
    private_key = Path(cfg["ssh_private_key"]).expanduser()
    if not public_key.is_file() or not private_key.is_file():
        fail("SSH public/private key files are missing")
    ensure_ssh_agent(private_key)
    private_key_text = str(private_key)
    if any(c.isspace() for c in private_key_text) or "'" in private_key_text:
        fail("SSH key paths must not contain whitespace or single quotes")
    key_digest = hashlib.sha256(public_key.read_bytes()).hexdigest()
    key_receipt = lab_dir / "ssh-key.sha256"
    if key_receipt.is_symlink():
        fail("refusing symlinked SSH key receipt")
    if key_receipt.exists() and not key_receipt.is_file():
        fail("SSH key receipt is not a regular file")
    if key_receipt.exists() and key_receipt.read_text().strip() != key_digest:
        fail("SSH public key changed since VM creation; destroy and recreate the lab to apply it")
    if not key_receipt.exists():
        key_receipt.write_text(key_digest + "\n")
        key_receipt.chmod(0o600)
    return image


def wait_for_ssh(cfg: dict, vm: dict, lab_dir: Path) -> None:
    key = str(Path(cfg["ssh_private_key"]).expanduser())
    command = ["ssh", "-i", key, "-o", "BatchMode=yes",
               "-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={lab_dir / 'known_hosts'}",
               "-o", "ConnectTimeout=3",
               "-p", str(vm["ssh_port"]), f"{cfg['ssh_user']}@127.0.0.1", "true"]
    for attempt in range(180):
        result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode == 0:
            print(f"{vm['name']}: SSH ready on 127.0.0.1:{vm['ssh_port']}")
            return
        if attempt and attempt % 15 == 0:
            print(f"{vm['name']}: waiting for cloud-init and SSH ({attempt * 2}s)", flush=True)
        time.sleep(2)
    fail(f"SSH did not become ready for {vm['name']}; VM is still running; inspect its serial log")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("init", "profile-remove", "up", "status", "inventory", "ssh", "stop", "destroy"))
    parser.add_argument("name", nargs="?", help="VM name required for ssh")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()
    args.config = args.config.expanduser()
    if args.config.is_symlink():
        fail(f"refusing symlinked config path: {args.config}")
    args.config = args.config.parent.resolve() / args.config.name
    if args.action == "init":
        args.config.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        marker = args.config.with_name(args.config.name + ".opla-owned")
        if args.config.exists() or args.config.is_symlink() or marker.exists() or marker.is_symlink():
            fail(f"refusing to overwrite existing config: {args.config}")
        config_created = marker_created = False
        try:
            with args.config.open("xb") as output:
                config_created = True
                output.write(Path(__file__).with_name("vms.example.toml").read_bytes())
            args.config.chmod(0o600)
            with marker.open("x", encoding="utf-8") as output:
                marker_created = True
                output.write(PROFILE_MARKER + "\n")
            marker.chmod(0o600)
        except OSError as exc:
            if marker_created:
                marker.unlink(missing_ok=True)
            if config_created:
                args.config.unlink(missing_ok=True)
            fail(f"could not create owned VM profile: {exc}")
        print(f"Edit {args.config}, then run: make vm-up VM_CONFIG={args.config}")
        return
    if args.action == "profile-remove":
        cfg, _ = load_config(args.config)
        answer = input(f"Type DELETE OPLA PROFILE {cfg['lab_name']} after removing its VM disks: ")
        remove_profile(args.config, answer)
        return
    if args.action == "up":
        if os.geteuid() == 0:
            fail("run as an unprivileged user with access to /dev/kvm")
        cfg, config_hash = load_config(args.config)
        _, lab_dir, runtime_root = state(cfg, config_hash, create=True)
        image = prepare(cfg, lab_dir)
        check_ssh_ports(cfg, lab_dir, runtime_root)
        inventory_path = inventory(cfg, lab_dir)
        for vm in cfg["vm"]:
            launch(cfg, vm, vm_paths(lab_dir, runtime_root, vm), image)
        for vm in cfg["vm"]:
            wait_for_ssh(cfg, vm, lab_dir)
        print(f"Ansible inventory: {inventory_path}")
    else:
        supplied, _ = load_config(args.config)
        _, initial_dir, _ = paths(supplied)
        saved = initial_dir / "config.toml"
        if not saved.is_file() or saved.is_symlink():
            fail("saved VM configuration is missing or unsafe")
        cfg, config_hash = load_config(saved)
        _, lab_dir, runtime_root = state(cfg, config_hash)
        if args.action == "status":
            for vm in cfg["vm"]:
                print(f"{vm['name']}: {'running' if running(vm_paths(lab_dir, runtime_root, vm), vm) else 'stopped'}")
        elif args.action == "inventory":
            print(inventory(cfg, lab_dir))
        elif args.action == "ssh":
            vm = next((item for item in cfg["vm"] if item["name"] == args.name), None)
            if vm is None:
                fail("choose a VM name from the config")
            files = vm_paths(lab_dir, runtime_root, vm)
            if not running(files, vm):
                fail(f"{vm['name']} is not running; run make vm-up first")
            os.execvp("ssh", ["ssh", "-i", str(Path(cfg["ssh_private_key"]).expanduser()),
                               "-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={lab_dir / 'known_hosts'}",
                               "-p", str(vm["ssh_port"]),
                               f"{cfg['ssh_user']}@127.0.0.1"])
        elif args.action == "stop":
            stop(cfg, lab_dir, runtime_root)
        elif args.action == "destroy":
            answer = input(f"Type DELETE OPLA LAB {cfg['lab_name']} to delete all VM disks: ")
            if answer != f"DELETE OPLA LAB {cfg['lab_name']}":
                fail("cancelled; VM disks retained")
            marker = lab_dir / ".opla-owned"
            if marker.is_symlink() or not marker.is_file() or marker.stat().st_uid != os.getuid() or marker.read_text().strip() != MARKER or lab_dir.is_symlink() or lab_dir.stat().st_uid != os.getuid():
                fail("ownership marker changed; VM disks retained")
            expected = {".opla-owned", "config.sha256", "config.toml", "inventory.ini", "ssh-key.sha256", "known_hosts"}
            expected.update(path.name for vm in cfg["vm"] for key, path in vm_paths(lab_dir, runtime_root, vm).items()
                            if key in ("disk", "seed", "user", "network", "meta", "uefi", "serial"))
            for entry in lab_dir.iterdir():
                if entry.name not in expected or entry.is_symlink() or not entry.is_file() or entry.stat().st_uid != os.getuid():
                    fail(f"unrecognized VM state entry; nothing removed: {entry}")
            runtime_lab = runtime_path(lab_dir, runtime_root)
            if runtime_lab.exists():
                runtime_marker = runtime_lab / ".opla-owned"
                if runtime_lab.is_symlink() or not runtime_lab.is_dir() or runtime_marker.is_symlink() or not runtime_marker.is_file() or runtime_marker.stat().st_uid != os.getuid() or runtime_marker.read_text().strip() != RUNTIME_MARKER:
                    fail("QEMU runtime ownership could not be verified; VM disks retained")
                runtime_expected = {".opla-owned"}
                runtime_expected.update(path.name for vm in cfg["vm"] for key, path in vm_paths(lab_dir, runtime_root, vm).items()
                                        if key in ("pid", "qmp"))
                for entry in runtime_lab.iterdir():
                    valid_type = stat.S_ISSOCK(entry.lstat().st_mode) if entry.suffix == ".sock" else stat.S_ISREG(entry.lstat().st_mode)
                    if entry.name not in runtime_expected or entry.is_symlink() or not valid_type or entry.stat().st_uid != os.getuid():
                        fail(f"unrecognized QEMU process-state entry; nothing removed: {entry}")
            stop(cfg, lab_dir, runtime_root)
            for vm in cfg["vm"]:
                if running(vm_paths(lab_dir, runtime_root, vm), vm):
                    fail(f"{vm['name']} is still active; VM disks retained")
            if runtime_lab.exists():
                for vm in cfg["vm"]:
                    files = vm_paths(lab_dir, runtime_root, vm)
                    files["pid"].unlink(missing_ok=True)
                    files["qmp"].unlink(missing_ok=True)
                (runtime_lab / ".opla-owned").unlink()
                runtime_lab.rmdir()
            for entry in lab_dir.iterdir():
                if entry.name != ".opla-owned":
                    entry.unlink()
            (lab_dir / ".opla-owned").unlink()
            lab_dir.rmdir()
            print("VM lab and its disks removed")


if __name__ == "__main__":
    main()
