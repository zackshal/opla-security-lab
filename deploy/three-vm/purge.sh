#!/bin/bash
set -euo pipefail

root=$(cd "$(dirname "$0")/../.." && pwd -P)
out="$root/release-artifacts"
[[ ! -L $out ]] || { echo "Refusing symlinked output directory: $out" >&2; exit 2; }
[[ -d $out ]] || { echo 'No project output directory.'; exit 0; }

mapfile -d '' runs < <(find "$out" -mindepth 1 -maxdepth 1 -type d -name 'three-*' -print0)
objects=()
object="$out/xdp_ddos_protect.o"
object_mark="$object.opla-owned"
if [[ -e $object || -e $object_mark ]]; then
  [[ -f $object && ! -L $object && -f $object_mark && ! -L $object_mark ]] || {
    echo 'Refusing unmarked or unsafe BPF output.' >&2; exit 2;
  }
  [[ $(cat "$object_mark") == opla-bpf-object-v1 &&
     $(stat -c %u "$object") == $(id -u) && $(stat -c %h "$object") == 1 &&
     $(stat -c %u "$object_mark") == $(id -u) && $(stat -c %h "$object_mark") == 1 ]] || {
    echo 'Refusing BPF output with an unexpected marker or owner.' >&2; exit 2;
  }
  objects+=("$object" "$object_mark")
fi

for run in "${runs[@]}"; do
  [[ ! -L $run && -f $run/.opla-owned && ! -L $run/.opla-owned ]] || {
    echo "Refusing unmarked or unsafe run directory: $run" >&2; exit 2;
  }
  [[ $(stat -c %u "$run") == $(id -u) ]] || {
    echo "Refusing output not owned by the current user: $run" >&2; exit 2;
  }
  [[ $(cat "$run/.opla-owned") == opla-three-vm-v1 ]] || {
    echo "Refusing unknown ownership marker: $run" >&2; exit 2;
  }
  mapfile -d '' entries < <(find "$run" -mindepth 1 -maxdepth 1 -print0)
  for entry in "${entries[@]}"; do
    name=${entry##*/}
    case $name in .opla-owned|manifest.json|1.log|2.log|3.log) ;; *)
      echo "Refusing unexpected file in run directory: $entry" >&2; exit 2 ;;
    esac
    [[ -f $entry && ! -L $entry && $(stat -c %u "$entry") == "$(id -u)" &&
       $(stat -c %h "$entry") == 1 ]] || {
      echo "Refusing unsafe run file: $entry" >&2; exit 2;
    }
  done
  for proc in /proc/[0-9]*/cmdline; do
    [[ -r $proc ]] || continue
    cmdline=$(tr '\0' ' ' < "$proc" 2>/dev/null || true)
    if [[ $cmdline == *"$run"* ]]; then
      echo "Refusing active run directory used by process ${proc#/proc/}: $run" >&2
      exit 2
    fi
  done
done

if ((${#runs[@]} == 0 && ${#objects[@]} == 0)); then
  echo 'No marked project outputs found.'
  exit 0
fi
echo 'Project-owned outputs to delete'
for item in "${runs[@]}" "${objects[@]}"; do echo "  $item"; done
read -r -p 'Type DELETE OPLA OUTPUTS to continue: ' answer
[[ $answer == 'DELETE OPLA OUTPUTS' ]] || { echo 'Cancelled.'; exit 1; }

for run in "${runs[@]}"; do
  for name in .opla-owned manifest.json 1.log 2.log 3.log; do
    [[ ! -e $run/$name ]] || rm -- "$run/$name"
  done
  rmdir -- "$run"
done
for object in "${objects[@]}"; do rm -- "$object"; done
rmdir "$out" 2>/dev/null || true
echo 'Project output cleanup complete.'
