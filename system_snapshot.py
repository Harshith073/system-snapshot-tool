#!/usr/bin/env python3
"""
System Snapshot Tool - Core Module
Captures and compares system configurations, installed software, and processes.
"""

import os
import json
import platform
import subprocess
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
import psutil


class SystemSnapshot:
    """Class to capture and manage system snapshots."""

    def __init__(self):
        self.snapshot_data = {}
        self.timestamp = datetime.now().isoformat()

    def capture_system_info(self) -> Dict[str, Any]:
        """Capture basic system information."""
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time()).isoformat()
        except:
            boot_time = "Unknown"

        return {
            "hostname": platform.node(),
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "boot_time": boot_time,
            "cpu_count": psutil.cpu_count(),
            "cpu_count_logical": psutil.cpu_count(logical=True),
        }

    def capture_processes(self) -> List[Dict[str, Any]]:
        """Capture running processes."""
        processes = []

        for proc in psutil.process_iter(['pid', 'name', 'username', 'status', 'create_time', 'cmdline']):
            try:
                pinfo = proc.info
                processes.append({
                    "pid": pinfo['pid'],
                    "name": pinfo['name'],
                    "username": pinfo.get('username', 'Unknown'),
                    "status": pinfo.get('status', 'Unknown'),
                    "create_time": datetime.fromtimestamp(pinfo['create_time']).isoformat() if pinfo.get('create_time') else None,
                    "cmdline": ' '.join(pinfo.get('cmdline', [])) if pinfo.get('cmdline') else pinfo['name']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        return sorted(processes, key=lambda x: x['name'].lower())

    def capture_network_connections(self) -> List[Dict[str, Any]]:
        """Capture network connections."""
        connections = []

        try:
            for conn in psutil.net_connections(kind='inet'):
                try:
                    connections.append({
                        "fd": conn.fd,
                        "family": str(conn.family),
                        "type": str(conn.type),
                        "local_address": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                        "remote_address": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                        "status": conn.status,
                        "pid": conn.pid
                    })
                except:
                    continue
        except (psutil.AccessDenied, PermissionError):
            connections.append({"error": "Access denied - run with elevated privileges"})

        return connections

    def capture_installed_packages_apt(self) -> List[Dict[str, str]]:
        """Capture installed packages (Debian/Ubuntu)."""
        packages = []

        try:
            result = subprocess.run(
                ['dpkg', '-l'],
                capture_output=True,
                text=True,
                timeout=30
            )

            for line in result.stdout.split('\n'):
                if line.startswith('ii'):
                    parts = line.split()
                    if len(parts) >= 3:
                        packages.append({
                            "name": parts[1],
                            "version": parts[2],
                            "architecture": parts[3] if len(parts) > 3 else "Unknown"
                        })
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return sorted(packages, key=lambda x: x['name'])

    def capture_installed_packages_yum(self) -> List[Dict[str, str]]:
        """Capture installed packages (RHEL/CentOS/Fedora)."""
        packages = []

        try:
            result = subprocess.run(
                ['rpm', '-qa', '--queryformat', '%{NAME}|%{VERSION}|%{ARCH}\n'],
                capture_output=True,
                text=True,
                timeout=30
            )

            for line in result.stdout.strip().split('\n'):
                if '|' in line:
                    parts = line.split('|')
                    if len(parts) >= 2:
                        packages.append({
                            "name": parts[0],
                            "version": parts[1],
                            "architecture": parts[2] if len(parts) > 2 else "Unknown"
                        })
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return sorted(packages, key=lambda x: x['name'])

    def capture_installed_packages_pip(self) -> List[Dict[str, str]]:
        """Capture installed Python packages."""
        packages = []

        try:
            result = subprocess.run(
                ['pip', 'list', '--format=json'],
                capture_output=True,
                text=True,
                timeout=30
            )

            pip_packages = json.loads(result.stdout)
            for pkg in pip_packages:
                packages.append({
                    "name": pkg.get('name', 'Unknown'),
                    "version": pkg.get('version', 'Unknown')
                })
        except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
            pass

        return sorted(packages, key=lambda x: x['name'])

    def capture_disk_usage(self) -> List[Dict[str, Any]]:
        """Capture disk partition information and usage."""
        disk_info = []

        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                disk_info.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "total_gb": round(usage.total / (1024**3), 2),
                    "used_gb": round(usage.used / (1024**3), 2),
                    "free_gb": round(usage.free / (1024**3), 2),
                    "percent": usage.percent
                })
            except PermissionError:
                continue

        return disk_info

    def capture_environment_variables(self) -> Dict[str, str]:
        """Capture environment variables (excluding sensitive ones)."""
        sensitive_keys = ['PASSWORD', 'SECRET', 'TOKEN', 'KEY', 'CREDENTIAL']
        env_vars = {}

        for key, value in os.environ.items():
            # Skip sensitive variables
            if any(sensitive in key.upper() for sensitive in sensitive_keys):
                env_vars[key] = "***REDACTED***"
            else:
                env_vars[key] = value

        return dict(sorted(env_vars.items()))

    def capture_users(self) -> List[Dict[str, Any]]:
        """Capture logged-in users."""
        users = []

        for user in psutil.users():
            users.append({
                "name": user.name,
                "terminal": user.terminal,
                "host": user.host,
                "started": datetime.fromtimestamp(user.started).isoformat()
            })

        return users

    def capture_full_snapshot(self, include_packages: bool = True,
                             include_network: bool = True,
                             include_env: bool = False) -> Dict[str, Any]:
        """Capture a complete system snapshot."""
        print("Capturing system snapshot...")

        self.snapshot_data = {
            "timestamp": self.timestamp,
            "system_info": self.capture_system_info(),
            "processes": self.capture_processes(),
            "disk_usage": self.capture_disk_usage(),
            "users": self.capture_users(),
        }

        if include_network:
            print("Capturing network connections...")
            self.snapshot_data["network_connections"] = self.capture_network_connections()

        if include_packages:
            print("Capturing installed packages...")
            system = platform.system()

            if system == "Linux":
                # Try different package managers
                apt_packages = self.capture_installed_packages_apt()
                if apt_packages:
                    self.snapshot_data["packages_apt"] = apt_packages

                yum_packages = self.capture_installed_packages_yum()
                if yum_packages:
                    self.snapshot_data["packages_rpm"] = yum_packages

            # Always capture pip packages
            pip_packages = self.capture_installed_packages_pip()
            if pip_packages:
                self.snapshot_data["packages_pip"] = pip_packages

        if include_env:
            print("Capturing environment variables...")
            self.snapshot_data["environment_variables"] = self.capture_environment_variables()

        print("Snapshot capture complete!")
        return self.snapshot_data

    def save_snapshot(self, filepath: str):
        """Save snapshot to a JSON file."""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)

        with open(filepath, 'w') as f:
            json.dump(self.snapshot_data, f, indent=2)

        print(f"Snapshot saved to: {filepath}")

    @staticmethod
    def load_snapshot(filepath: str) -> Dict[str, Any]:
        """Load snapshot from a JSON file."""
        with open(filepath, 'r') as f:
            return json.load(f)


class SnapshotComparator:
    """Class to compare two system snapshots."""

    def __init__(self, snapshot1: Dict[str, Any], snapshot2: Dict[str, Any]):
        self.snapshot1 = snapshot1
        self.snapshot2 = snapshot2
        self.differences = {}

    def compare_processes(self) -> Dict[str, Any]:
        """Compare processes between snapshots."""
        procs1 = {p['name']: p for p in self.snapshot1.get('processes', [])}
        procs2 = {p['name']: p for p in self.snapshot2.get('processes', [])}

        # Find new, removed, and changed processes
        new_processes = [procs2[name] for name in set(procs2.keys()) - set(procs1.keys())]
        removed_processes = [procs1[name] for name in set(procs1.keys()) - set(procs2.keys())]

        # Count processes by name
        proc_count1 = {}
        proc_count2 = {}

        for p in self.snapshot1.get('processes', []):
            proc_count1[p['name']] = proc_count1.get(p['name'], 0) + 1

        for p in self.snapshot2.get('processes', []):
            proc_count2[p['name']] = proc_count2.get(p['name'], 0) + 1

        changed_counts = {}
        for name in set(proc_count1.keys()) & set(proc_count2.keys()):
            if proc_count1[name] != proc_count2[name]:
                changed_counts[name] = {
                    "before": proc_count1[name],
                    "after": proc_count2[name],
                    "change": proc_count2[name] - proc_count1[name]
                }

        return {
            "new_processes": sorted(new_processes, key=lambda x: x['name']),
            "removed_processes": sorted(removed_processes, key=lambda x: x['name']),
            "changed_process_counts": changed_counts,
            "total_before": len(self.snapshot1.get('processes', [])),
            "total_after": len(self.snapshot2.get('processes', [])),
        }

    def compare_packages(self, package_type: str) -> Dict[str, Any]:
        """Compare packages between snapshots."""
        pkgs1 = {p['name']: p for p in self.snapshot1.get(package_type, [])}
        pkgs2 = {p['name']: p for p in self.snapshot2.get(package_type, [])}

        new_packages = [pkgs2[name] for name in set(pkgs2.keys()) - set(pkgs1.keys())]
        removed_packages = [pkgs1[name] for name in set(pkgs1.keys()) - set(pkgs2.keys())]

        # Check for version changes
        updated_packages = []
        for name in set(pkgs1.keys()) & set(pkgs2.keys()):
            if pkgs1[name].get('version') != pkgs2[name].get('version'):
                updated_packages.append({
                    "name": name,
                    "old_version": pkgs1[name].get('version'),
                    "new_version": pkgs2[name].get('version')
                })

        return {
            "new_packages": sorted(new_packages, key=lambda x: x['name']),
            "removed_packages": sorted(removed_packages, key=lambda x: x['name']),
            "updated_packages": sorted(updated_packages, key=lambda x: x['name']),
            "total_before": len(pkgs1),
            "total_after": len(pkgs2),
        }

    def compare_disk_usage(self) -> Dict[str, Any]:
        """Compare disk usage between snapshots."""
        disks1 = {d['mountpoint']: d for d in self.snapshot1.get('disk_usage', [])}
        disks2 = {d['mountpoint']: d for d in self.snapshot2.get('disk_usage', [])}

        changes = []
        for mountpoint in set(disks1.keys()) & set(disks2.keys()):
            disk1 = disks1[mountpoint]
            disk2 = disks2[mountpoint]

            if disk1['percent'] != disk2['percent']:
                changes.append({
                    "mountpoint": mountpoint,
                    "device": disk2['device'],
                    "percent_before": disk1['percent'],
                    "percent_after": disk2['percent'],
                    "change_gb": round(disk2['used_gb'] - disk1['used_gb'], 2),
                    "free_gb_before": disk1['free_gb'],
                    "free_gb_after": disk2['free_gb']
                })

        return {
            "changed_partitions": changes
        }

    def compare_network_connections(self) -> Dict[str, Any]:
        """Compare network connections between snapshots."""
        conns1 = self.snapshot1.get('network_connections', [])
        conns2 = self.snapshot2.get('network_connections', [])

        # Create unique identifiers for connections
        def conn_id(conn):
            return (conn.get('local_address'), conn.get('remote_address'), conn.get('status'))

        conn_set1 = {conn_id(c) for c in conns1 if 'error' not in c}
        conn_set2 = {conn_id(c) for c in conns2 if 'error' not in c}

        return {
            "total_before": len(conns1),
            "total_after": len(conns2),
            "new_connections": len(conn_set2 - conn_set1),
            "closed_connections": len(conn_set1 - conn_set2)
        }

    def compare_users(self) -> Dict[str, Any]:
        """Compare logged-in users between snapshots."""
        users1 = {u['name']: u for u in self.snapshot1.get('users', [])}
        users2 = {u['name']: u for u in self.snapshot2.get('users', [])}

        new_users = [users2[name] for name in set(users2.keys()) - set(users1.keys())]
        logged_out_users = [users1[name] for name in set(users1.keys()) - set(users2.keys())]

        return {
            "new_logins": new_users,
            "logged_out": logged_out_users
        }

    def compare_all(self) -> Dict[str, Any]:
        """Perform a complete comparison of both snapshots."""
        self.differences = {
            "snapshot1_timestamp": self.snapshot1.get('timestamp'),
            "snapshot2_timestamp": self.snapshot2.get('timestamp'),
            "system_info_changed": self.snapshot1.get('system_info') != self.snapshot2.get('system_info'),
            "processes": self.compare_processes(),
            "disk_usage": self.compare_disk_usage(),
            "users": self.compare_users(),
        }

        # Compare packages if available
        for pkg_type in ['packages_apt', 'packages_rpm', 'packages_pip']:
            if pkg_type in self.snapshot1 or pkg_type in self.snapshot2:
                self.differences[pkg_type] = self.compare_packages(pkg_type)

        # Compare network connections if available
        if 'network_connections' in self.snapshot1 or 'network_connections' in self.snapshot2:
            self.differences['network_connections'] = self.compare_network_connections()

        return self.differences

    def generate_report(self, output_file: Optional[str] = None) -> str:
        """Generate a human-readable comparison report."""
        if not self.differences:
            self.compare_all()

        report_lines = []
        report_lines.append("=" * 80)
        report_lines.append("SYSTEM SNAPSHOT COMPARISON REPORT")
        report_lines.append("=" * 80)
        report_lines.append(f"Snapshot 1: {self.differences['snapshot1_timestamp']}")
        report_lines.append(f"Snapshot 2: {self.differences['snapshot2_timestamp']}")
        report_lines.append("=" * 80)
        report_lines.append("")

        # Process changes
        procs = self.differences.get('processes', {})
        report_lines.append("PROCESS CHANGES:")
        report_lines.append("-" * 80)
        report_lines.append(f"Total processes: {procs.get('total_before', 0)} → {procs.get('total_after', 0)}")

        if procs.get('new_processes'):
            report_lines.append(f"\n  New Processes ({len(procs['new_processes'])}):")
            for p in procs['new_processes'][:10]:  # Limit to 10
                report_lines.append(f"    + {p['name']} (PID: {p['pid']}, User: {p['username']})")
            if len(procs['new_processes']) > 10:
                report_lines.append(f"    ... and {len(procs['new_processes']) - 10} more")

        if procs.get('removed_processes'):
            report_lines.append(f"\n  Removed Processes ({len(procs['removed_processes'])}):")
            for p in procs['removed_processes'][:10]:
                report_lines.append(f"    - {p['name']} (PID: {p['pid']}, User: {p['username']})")
            if len(procs['removed_processes']) > 10:
                report_lines.append(f"    ... and {len(procs['removed_processes']) - 10} more")

        if procs.get('changed_process_counts'):
            report_lines.append(f"\n  Process Count Changes:")
            for name, counts in list(procs['changed_process_counts'].items())[:10]:
                report_lines.append(f"    ~ {name}: {counts['before']} → {counts['after']} ({counts['change']:+d})")

        report_lines.append("")

        # Package changes
        for pkg_type in ['packages_apt', 'packages_rpm', 'packages_pip']:
            if pkg_type in self.differences:
                pkgs = self.differences[pkg_type]
                pkg_name = pkg_type.replace('packages_', '').upper()

                report_lines.append(f"{pkg_name} PACKAGE CHANGES:")
                report_lines.append("-" * 80)
                report_lines.append(f"Total packages: {pkgs.get('total_before', 0)} → {pkgs.get('total_after', 0)}")

                if pkgs.get('new_packages'):
                    report_lines.append(f"\n  New Packages ({len(pkgs['new_packages'])}):")
                    for p in pkgs['new_packages'][:10]:
                        report_lines.append(f"    + {p['name']} ({p.get('version', 'N/A')})")
                    if len(pkgs['new_packages']) > 10:
                        report_lines.append(f"    ... and {len(pkgs['new_packages']) - 10} more")

                if pkgs.get('removed_packages'):
                    report_lines.append(f"\n  Removed Packages ({len(pkgs['removed_packages'])}):")
                    for p in pkgs['removed_packages'][:10]:
                        report_lines.append(f"    - {p['name']} ({p.get('version', 'N/A')})")
                    if len(pkgs['removed_packages']) > 10:
                        report_lines.append(f"    ... and {len(pkgs['removed_packages']) - 10} more")

                if pkgs.get('updated_packages'):
                    report_lines.append(f"\n  Updated Packages ({len(pkgs['updated_packages'])}):")
                    for p in pkgs['updated_packages'][:10]:
                        report_lines.append(f"    ~ {p['name']}: {p['old_version']} → {p['new_version']}")
                    if len(pkgs['updated_packages']) > 10:
                        report_lines.append(f"    ... and {len(pkgs['updated_packages']) - 10} more")

                report_lines.append("")

        # Disk usage changes
        disk = self.differences.get('disk_usage', {})
        if disk.get('changed_partitions'):
            report_lines.append("DISK USAGE CHANGES:")
            report_lines.append("-" * 80)
            for d in disk['changed_partitions']:
                report_lines.append(f"  {d['mountpoint']} ({d['device']}):")
                report_lines.append(f"    Usage: {d['percent_before']}% → {d['percent_after']}% ({d['change_gb']:+.2f} GB)")
                report_lines.append(f"    Free space: {d['free_gb_before']} GB → {d['free_gb_after']} GB")
            report_lines.append("")

        # Network connection changes
        if 'network_connections' in self.differences:
            net = self.differences['network_connections']
            report_lines.append("NETWORK CONNECTION CHANGES:")
            report_lines.append("-" * 80)
            report_lines.append(f"Total connections: {net.get('total_before', 0)} → {net.get('total_after', 0)}")
            report_lines.append(f"New connections: {net.get('new_connections', 0)}")
            report_lines.append(f"Closed connections: {net.get('closed_connections', 0)}")
            report_lines.append("")

        # User changes
        users = self.differences.get('users', {})
        if users.get('new_logins') or users.get('logged_out'):
            report_lines.append("USER SESSION CHANGES:")
            report_lines.append("-" * 80)

            if users.get('new_logins'):
                report_lines.append(f"  New Logins:")
                for u in users['new_logins']:
                    report_lines.append(f"    + {u['name']} on {u['terminal']} from {u['host']}")

            if users.get('logged_out'):
                report_lines.append(f"  Logged Out:")
                for u in users['logged_out']:
                    report_lines.append(f"    - {u['name']} on {u['terminal']} from {u['host']}")

            report_lines.append("")

        report_lines.append("=" * 80)
        report_lines.append("END OF REPORT")
        report_lines.append("=" * 80)

        report = '\n'.join(report_lines)

        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            print(f"Report saved to: {output_file}")

        return report
