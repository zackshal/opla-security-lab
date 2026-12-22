"""Fresh isolated KVM guests. Run from repository root as unprivileged user."""
from pathlib import Path
import argparse
import hashlib,json,lzma,os,re,shutil,socket,subprocess as sp,tempfile,time,uuid

parser=argparse.ArgumentParser()
parser.add_argument("--suite",type=Path)
parser.add_argument("--http-limit",action="store_true")
parser.add_argument("--layer",choices=["ips","nginx"])
args=parser.parse_args()
limited=args.http_limit
layer=args.layer
if limited and layer: parser.error("choose one profile")
src=Path(__file__).resolve().parent
os.chdir(src.parents[1])
if os.geteuid()==0: raise SystemExit("Use an unprivileged account")
base=Path("release-artifacts").resolve()
base.mkdir(exist_ok=True)
if args.suite:
    suite=args.suite.resolve()
    if suite.parent!=base or not suite.name.startswith("full-"):
        parser.error("invalid suite directory")
    out=suite/(layer or ("limit" if limited else "http"))
    out.mkdir()
else:
    out=Path(tempfile.mkdtemp(prefix="three-",dir=base))
    (out/".opla-owned").write_text("opla-three-vm-v1\n")
print(out,flush=True)
tag=uuid.uuid4().hex
kernel=Path("/boot/vmlinuz-"+os.uname().release)
inc=Path("/usr/include") if Path("/usr/include/bpf").exists() else base/"includes"
def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def build(tmp):
    sp.check_call(["cc","-O2","-I"+str(inc),"deploy/measure/xdp-window.c","-l:libbpf.so.1","-o",tmp/"window"])
    sp.check_call(["clang",*(["-DTHRESHOLD=2","-DWINDOW_NS=3000000000ULL"] if limited else []),"-I"+str(inc),"-I/usr/include/x86_64-linux-gnu","-O2","-g","-target","bpf","-c","xdp/xdp_ddos_protect.c","-o",tmp/"target.o"])
    ko=lzma.decompress(Path(sp.check_output(["modinfo","-n","e1000"],text=True).strip()).read_bytes())
    for i in (1,2,3):
        root=tmp/str(i)
        for sub in "bin dev sys proc tmp run etc www var/log/suricata".split():
            (root/sub).mkdir(parents=True)
        def binary(p,name):
            shutil.copy(p,root/name)
            for lib in re.findall(r'(/[^ ]+) \(',sp.check_output(["ldd",p],text=True)):
                dest=root/lib.strip().lstrip("/")
                dest.parent.mkdir(exist_ok=True,parents=True)
                shutil.copy(lib,dest)
        binary("/usr/bin/busybox","bin/busybox")
        for key,val in {"role":str(i),"tag":tag,"etc/passwd":"root:x:0:0:root:/:/bin/sh\n","etc/group":"root:x:0:\n"}.items():
            (root/key).write_text(val)
        (root/"e1000.ko").write_bytes(ko)
        shutil.copy(src/"init",root)
        (root/"init").chmod(0o755)
        if layer:
            prefix="inline" if layer=="ips" else "nginx"
            if i!=1:
                shutil.copy(src/(prefix+"-client"),root/"client")
            else:
                shutil.copy(src/(prefix+"-service"),root/"extra")
        if limited: (root/"limited").touch()
        if i==1:
            (root/"usr/bin").mkdir(parents=True)
            (root/"etc/suricata").mkdir()
            for name in ("classification","reference"):
                shutil.copy("/etc/suricata/"+name+".config",root/"etc/suricata")
            (root/"etc/suricata/threshold.config").touch()
            for exe in ("ip","suricata"): binary("/usr/bin/"+exe,"usr/bin/"+exe)
            binary(tmp/"window","window")
            for p in (src/"service",src/"sensor.yaml",tmp/"target.o"): shutil.copy(p,root)
            if layer=="nginx":
                deb=base/"debs/nginx_1.26.3-3+deb13u12_amd64.deb"
                if digest(deb)!="d35f63f6c1ab7fc6a5f0cae08fa9b3af00820d46cfb6f1ca7cc6b6e8c2d85695":
                    raise ValueError("nginx package checksum")
                sp.check_call(["dpkg-deb","-x",deb,tmp/"deb"])
                binary(tmp/"deb/usr/sbin/nginx","usr/bin/nginx")
                shutil.copy(src/"nginx.conf",root)
                shutil.copy("security/nginx/opla-l7.conf",root)
                (root/"www"/tag).write_text("OPLA_OK\n")
            if layer=="ips":
                binary("/usr/sbin/nft","usr/bin/nft")
                shutil.copy("security/suricata/ips.rules",root)
                modules=[]
                for name in ("nfnetlink_queue","nft_queue"):
                    output=sp.check_output(["modprobe","--show-depends",name],text=True)
                    for line in output.splitlines():
                        if not line.startswith("insmod "): continue
                        module=Path(line.split()[1])
                        path="/"+module.stem
                        if path in modules or "crc32c-intel" in path: continue
                        (root/path[1:]).write_bytes(lzma.decompress(module.read_bytes()))
                        modules.append(path)
                (root/"modules").write_text("\n".join(modules)+"\n")
            rules=Path("security/suricata/opla.rules").read_text().splitlines()
            rule,=[s for s in rules if "sid:9001100;" in s and s.startswith("alert http ")]
            (root/"marker.rules").write_text(rule+"\n")
            for p in ("index.html","__opla_block_test__"): (root/"www"/p).write_text("OPLA_OK\n")
        with (tmp/f"{i}.gz").open("wb") as fd:
            sp.run(["bash","-eo","pipefail","-c","find . -print0 | cpio --null -o -H newc --quiet | gzip -1"],cwd=root,stdout=fd,check=True)
def launch(tmp):
    a,b=socket.socketpair()
    c,d=socket.socketpair()
    children=[]
    def boot(i,ports):
        args=["qemu-system-x86_64","-enable-kvm","-cpu","host","-m","1408" if i==1 else "320","-nodefaults","-display","none","-monitor","none","-serial","stdio","-no-reboot","-kernel",kernel,"-initrd",tmp/f"{i}.gz","-append","console=ttyS0 quiet panic=1"]
        for j,s in enumerate(ports):
            args+=["-netdev",f"socket,id=n{j},fd={s.fileno()}"]
            if i==1: args+=["-netdev",f"hubport,id=h{j},hubid=0,netdev=n{j}"]
        if i==1: args+=["-netdev","hubport,id=inside,hubid=0"]
        nic="inside" if i==1 else "n0"
        args+=["-device",f"e1000,netdev={nic},mac=52:54:00:6f:70:0{i}"]
        with (out/f"{i}.log").open("wb") as f:
            children.append(sp.Popen(args,stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,pass_fds=[s.fileno() for s in ports]))
        for s in ports:s.close()
    try:
        boot(1,[a,c])
        for _ in range(200):
            if (("READY-"+layer).encode() if layer else b'"phase":"before"') in (out/"1.log").read_bytes():break
            if children[0].poll()!=None: raise RuntimeError("Server exited")
            time.sleep(.1)
        else: raise TimeoutError("Server startup")
        boot(2,[b]);boot(3,[d])
        for p in children:
            if p.wait(timeout=65):raise RuntimeError("QEMU")
    finally:
        for p in children:
            if p.poll() is None:p.kill()
            p.wait()
        for s in (a,b,c,d):s.close()
with tempfile.TemporaryDirectory(dir=out) as name:
    tmp=Path(name)
    build(tmp)
    (out/"manifest.json").write_text(json.dumps(dict(tag=tag,layer=layer,http_limit=limited,kernel=digest(kernel),images=[digest(tmp/f"{i}.gz") for i in (1,2,3)],qemu=sp.check_output(["qemu-system-x86_64","--version"],text=True).splitlines()[0]),indent=2))
    launch(tmp)
receipt=sp.check_output(["python3",src/"verify.py",out])
if args.suite: (out/"verification.json").write_bytes(receipt)
print(receipt.decode(),end="")
