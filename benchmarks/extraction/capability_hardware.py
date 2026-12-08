"""Dependency-free Linux inventory: copy this file to the worker/host and use python3.

Read-only collection; no serial numbers, MAC addresses, endpoints or model calls.
Save output privately because hostname and operating-system details are included.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess


def read(path):
    try: return Path(path).read_text().strip()
    except OSError: return None


def collect(kind):
    """Record stable identity separately from an instantaneous memory/swap snapshot."""
    if kind not in ('physical', 'vm'):
        raise ValueError('operator must declare physical or vm')
    cpu = read('/proc/cpuinfo') or ''
    model = next((line.split(':', 1)[1].strip() for line in cpu.splitlines() if line.startswith('model name')), platform.processor())
    memory = {}
    for line in (read('/proc/meminfo') or '').splitlines():
        key, value = line.split(':', 1)
        memory[key] = int(value.split()[0]) * 1024
    try:
        detected = subprocess.run(['systemd-detect-virt'], capture_output=True, text=True, timeout=5).stdout.strip() or 'unknown'
    except (OSError, subprocess.TimeoutExpired): detected = 'unknown'
    identity = dict(hostname=platform.node(), kind=kind, virtualization=detected, architecture=platform.machine(),
        cpu_model=model, cpu_flags=sorted(next((line.split(':', 1)[1].split() for line in cpu.splitlines() if line.startswith('flags')), [])), logical_cpus=os.cpu_count(), affinity=sorted(os.sched_getaffinity(0)),
        total_ram_bytes=memory.get('MemTotal'), kernel=platform.release(), os_release=read('/etc/os-release'),
        governors=sorted({v for p in Path('/sys/devices/system/cpu').glob('cpu[0-9]*/cpufreq/scaling_governor') if (v := read(p))}))
    return dict(protocol='capability-hardware-v1', collected_at=datetime.now(timezone.utc).isoformat(), identity=identity,
        snapshot={key: memory.get(key) for key in ('MemAvailable', 'SwapTotal', 'SwapFree')})


def fingerprint(worker, host=None, vm_configuration=None):
    """Identify a reviewed model worker independently of dynamic timestamps/free-memory values."""
    for record in [r for r in (worker, host) if r is not None]:
        i = record.get('identity', {})
        if (record.get('protocol') != 'capability-hardware-v1' or i.get('kind') not in ('vm', 'physical')
                or not i.get('cpu_model') or not i.get('hostname') or not i.get('kernel')
                or type(i.get('logical_cpus')) is not int or i['logical_cpus'] < 1
                or type(i.get('total_ram_bytes')) is not int or i['total_ram_bytes'] <= 0
                or not isinstance(i.get('affinity'), list) or not i['affinity']
                or any(type(v) is not int or v < 0 for v in i['affinity'])
                or len(set(i['affinity'])) != len(i['affinity'])):
            raise ValueError('incomplete hardware inventory')
        if i['kind']=='physical' and i.get('virtualization','unknown') not in ('none','unknown'):
            raise ValueError('declared physical machine conflicts with detected virtualization')
    if worker['identity']['kind'] == 'vm' and (host is None or host['identity']['kind'] != 'physical'):
        raise ValueError('VM comparisons need the physical host inventory too')
    if worker['identity']['kind'] == 'vm':
        vm = vm_configuration or {}
        if (type(vm.get('memory_bytes')) is not int or vm['memory_bytes'] < worker['identity']['total_ram_bytes']
                or vm.get('minimum_memory_bytes') != vm['memory_bytes']
                or vm.get('vcpus') != worker['identity']['logical_cpus'] or not vm.get('cpu_type')):
            raise ValueError('record fixed VM memory, vCPU count and CPU type from hypervisor configuration')
    identities = dict(worker=worker['identity'], host=None if host is None else host['identity'], vm_configuration=vm_configuration)
    return hashlib.sha256(json.dumps(identities, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def main(argv=None):
    """Write only to an explicit fresh destination; default output is JSON on stdout."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind', required=True, choices=['physical', 'vm'])
    p.add_argument('--output', type=Path)
    args = p.parse_args(argv)
    result = collect(args.kind)
    body = json.dumps(result, indent=2) + '\n'
    if args.output:
        with args.output.open('x') as stream: stream.write(body)
    else: print(body, end='')


if __name__ == '__main__': main()
