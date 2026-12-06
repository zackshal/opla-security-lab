"""Install and start a user-scoped GitLab Docker runner for OPLA."""
import argparse
import getpass
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib

VERSION = "19.6.2"
SHA = "2288d49607e3593ca2494c2e790d13d5bdfe52da9f7be2526269e801d5691e4c"
IMAGES = ["debian:13-slim", "debian:12-slim"]
HELPER = f"registry.gitlab.com/gitlab-org/gitlab-runner/gitlab-runner-helper:x86_64-v{VERSION}"
BASE = Path.home() / ".local/share/opla-gitlab-runner"
BIN = BASE / "gitlab-runner"
CONFIG = BASE / "config.toml"
UNIT = "opla-gitlab-runner.service"


def valid_binary(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == SHA


def install(source):
    if BIN.exists() and valid_binary(BIN):
        return
    with tempfile.TemporaryDirectory(dir=BASE) as folder:
        tmp = Path(folder) / "runner"
        if source:
            shutil.copyfile(source, tmp)
        else:
            url = f"https://gitlab-runner-downloads.s3.amazonaws.com/v{VERSION}/binaries/gitlab-runner-linux-amd64"
            subprocess.run(["curl", "-fsS", "--max-time", "180", "-o", tmp, url], check=True)
        if not valid_binary(tmp):
            raise SystemExit("Runner SHA-256 mismatch")
        tmp.chmod(0o700)
        tmp.replace(BIN)


def register():
    if not sys.stdin.isatty():
        raise SystemExit("Interactive terminal required for first registration")
    token = getpass.getpass("GitLab project runner authentication token (glrt-): ").strip()
    if not token.startswith("glrt-"):
        raise SystemExit("Expected a project runner authentication token")
    with tempfile.TemporaryDirectory(dir=BASE) as folder:
        tmp = Path(folder) / "config.toml"
        args = [BIN, "register", "--non-interactive", "--config", tmp,
                "--url", "https://gitlab.com/", "--executor", "docker",
                "--description", "opla-local-docker", "--docker-image", IMAGES[0],
                "--docker-disable-cache", "--docker-security-opt", "no-new-privileges",
                "--docker-memory", "3g", "--docker-cpus", "2",
                "--docker-allowed-services", "invalid.invalid/disabled:never",
                "--docker-pull-policy", "always"]
        for image in IMAGES:
            args.extend(["--docker-allowed-images", image])
        result = subprocess.run(args, env={"HOME":str(Path.home()), "PATH":os.environ["PATH"],
                                "CI_SERVER_TOKEN":token}, capture_output=True, timeout=60)
        if result.returncode:
            raise SystemExit("GitLab registration failed. Check project runner token and connectivity.")
        tmp.chmod(0o600)
        # Keep the system ID created during registration alongside the config.
        sid = tmp.parent / ".runner_system_id"
        if sid.exists():
            sid.replace(BASE / sid.name)
        tmp.replace(CONFIG)


def validate():
    if CONFIG.is_symlink() or CONFIG.stat().st_mode & 0o077:
        raise SystemExit("Unsafe runner config permissions")
    cfg = tomllib.loads(CONFIG.read_text())
    runner, = cfg["runners"]
    docker = runner["docker"]
    if (cfg.get("concurrent", 1) != 1 or runner["executor"] != "docker"
            or runner["url"].rstrip("/") != "https://gitlab.com"
            or docker.get("privileged") or docker.get("network_mode") not in (None, "", "opla-ci")
            or docker.get("devices") or set(docker.get("volumes", [])) - {"/cache"}
            or set(docker["allowed_images"]) != set(IMAGES)
            or "no-new-privileges" not in docker["security_opt"]):
        raise SystemExit("Unexpected runner configuration, refusing to start")


def connect_ci():
    label = subprocess.check_output(["docker", "network", "inspect", "opla-ci",
                                    "--format", '{{index .Labels "owner"}}'], text=True)
    if label.strip() != "opla-gitlab-runner":
        raise SystemExit("Unexpected opla-ci network owner")
    for domain, port in [("gitlab.com", 443), ("deb.debian.org", 80)]:
        if subprocess.run(["docker", "run", "--rm", "--network", "opla-ci",
                           "--security-opt=no-new-privileges", IMAGES[0],
                           "timeout", "8", "bash", "-c",
                           f"exec 3<>/dev/tcp/{domain}/{port}"]).returncode:
            raise SystemExit(f"opla-ci cannot reach {domain}:{port}, config unchanged")
    original = CONFIG.read_text()
    if tomllib.loads(original)["runners"][0]["docker"].get("network_mode") == "opla-ci":
        return
    header = "[runners.docker]"
    if original.count(header) != 1:
        raise SystemExit("Unexpected Docker configuration")
    updated = original.replace(header, header + '\n    network_mode = "opla-ci"')
    try:
        tomllib.loads(updated)
    except tomllib.TOMLDecodeError:
        raise SystemExit("Check existing network_mode, config unchanged") from None
    with tempfile.TemporaryDirectory(dir=BASE) as folder:
        target = Path(folder) / "config.toml"
        target.write_text(updated)
        target.chmod(0o600)
        target.replace(CONFIG)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--ci-network", action="store_true")
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    if os.getuid() == 0:
        raise SystemExit("Run as your regular user")
    os.umask(0o077)
    BASE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if BASE.is_symlink() or BASE.stat().st_mode & 0o077:
        raise SystemExit("Unsafe runner directory")
    install(args.binary)
    subprocess.run([BIN, "--version"], check=True)
    for image in [*IMAGES, HELPER]:
        if subprocess.run(["docker","image","inspect",image],stdout=subprocess.DEVNULL).returncode:
            subprocess.run(["docker","pull",image],check=True)
    if args.prepare:
        return
    if not CONFIG.exists():
        register()
    validate()
    if args.ci_network:
        connect_ci()
        validate()
    if subprocess.run(["systemctl","--user","is-active","--quiet",UNIT]).returncode:
        subprocess.run(["systemd-run","--user","--collect","--unit",UNIT,
                        "--property=Restart=on-failure","--property=RestartSec=10",
                        "--property=KillSignal=SIGQUIT","--property=UMask=0077",
                        "--working-directory",BASE,BIN,"run","--config",CONFIG],check=True)
    subprocess.run(["systemctl","--user","is-active",UNIT],check=True)


if __name__ == "__main__":
    main()
