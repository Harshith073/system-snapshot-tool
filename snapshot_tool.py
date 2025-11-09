#!/usr/bin/env python3
"""
System Snapshot Tool - Command Line Interface
A utility to capture and compare system configurations over time.
"""

import argparse
import sys
import os
from datetime import datetime
from system_snapshot import SystemSnapshot, SnapshotComparator


def create_snapshot(args):
    """Create a new system snapshot."""
    snapshot = SystemSnapshot()

    # Capture the snapshot
    snapshot.capture_full_snapshot(
        include_packages=not args.no_packages,
        include_network=not args.no_network,
        include_env=args.include_env
    )

    # Generate filename if not provided
    if not args.output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.output = f"snapshot_{timestamp}.json"

    # Save the snapshot
    snapshot.save_snapshot(args.output)

    print(f"\nSnapshot Summary:")
    print(f"  Processes: {len(snapshot.snapshot_data.get('processes', []))}")
    print(f"  Disk Partitions: {len(snapshot.snapshot_data.get('disk_usage', []))}")

    if 'packages_apt' in snapshot.snapshot_data:
        print(f"  APT Packages: {len(snapshot.snapshot_data['packages_apt'])}")
    if 'packages_rpm' in snapshot.snapshot_data:
        print(f"  RPM Packages: {len(snapshot.snapshot_data['packages_rpm'])}")
    if 'packages_pip' in snapshot.snapshot_data:
        print(f"  PIP Packages: {len(snapshot.snapshot_data['packages_pip'])}")
    if 'network_connections' in snapshot.snapshot_data:
        print(f"  Network Connections: {len(snapshot.snapshot_data['network_connections'])}")

    return 0


def compare_snapshots(args):
    """Compare two snapshots."""
    try:
        # Load snapshots
        print(f"Loading snapshot 1: {args.snapshot1}")
        snapshot1 = SystemSnapshot.load_snapshot(args.snapshot1)

        print(f"Loading snapshot 2: {args.snapshot2}")
        snapshot2 = SystemSnapshot.load_snapshot(args.snapshot2)

        # Create comparator
        comparator = SnapshotComparator(snapshot1, snapshot2)

        # Generate report
        print("\nComparing snapshots...\n")
        report = comparator.generate_report(args.output)

        # Print report to console if no output file specified or if verbose
        if not args.output or args.verbose:
            print(report)

        # Save detailed JSON comparison if requested
        if args.json_output:
            import json
            differences = comparator.compare_all()
            with open(args.json_output, 'w') as f:
                json.dump(differences, f, indent=2)
            print(f"\nDetailed JSON comparison saved to: {args.json_output}")

        return 0

    except FileNotFoundError as e:
        print(f"Error: Snapshot file not found: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error comparing snapshots: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def list_snapshots(args):
    """List available snapshots in a directory."""
    directory = args.directory or '.'

    if not os.path.exists(directory):
        print(f"Error: Directory '{directory}' does not exist", file=sys.stderr)
        return 1

    # Find all JSON files that look like snapshots
    snapshots = []
    for filename in os.listdir(directory):
        if filename.endswith('.json') and (filename.startswith('snapshot_') or 'snapshot' in filename.lower()):
            filepath = os.path.join(directory, filename)
            try:
                stat = os.stat(filepath)
                snapshots.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': stat.st_size,
                    'modified': datetime.fromtimestamp(stat.st_mtime)
                })
            except:
                continue

    if not snapshots:
        print(f"No snapshot files found in '{directory}'")
        return 0

    # Sort by modification time
    snapshots.sort(key=lambda x: x['modified'], reverse=True)

    print(f"\nSnapshots found in '{directory}':")
    print("-" * 80)
    print(f"{'Filename':<40} {'Size':>10} {'Modified':<20}")
    print("-" * 80)

    for snap in snapshots:
        size_kb = snap['size'] / 1024
        size_str = f"{size_kb:.1f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"
        modified_str = snap['modified'].strftime("%Y-%m-%d %H:%M:%S")
        print(f"{snap['filename']:<40} {size_str:>10} {modified_str:<20}")

    print("-" * 80)
    print(f"Total: {len(snapshots)} snapshot(s)")

    return 0


def view_snapshot(args):
    """View details of a snapshot."""
    try:
        snapshot = SystemSnapshot.load_snapshot(args.snapshot)

        print("\n" + "=" * 80)
        print("SNAPSHOT DETAILS")
        print("=" * 80)
        print(f"Timestamp: {snapshot.get('timestamp', 'Unknown')}")
        print("\nSystem Information:")
        print("-" * 80)

        sys_info = snapshot.get('system_info', {})
        for key, value in sys_info.items():
            print(f"  {key}: {value}")

        print("\nSnapshot Contents:")
        print("-" * 80)
        print(f"  Processes: {len(snapshot.get('processes', []))}")
        print(f"  Disk Partitions: {len(snapshot.get('disk_usage', []))}")
        print(f"  Users: {len(snapshot.get('users', []))}")

        if 'packages_apt' in snapshot:
            print(f"  APT Packages: {len(snapshot['packages_apt'])}")
        if 'packages_rpm' in snapshot:
            print(f"  RPM Packages: {len(snapshot['packages_rpm'])}")
        if 'packages_pip' in snapshot:
            print(f"  PIP Packages: {len(snapshot['packages_pip'])}")
        if 'network_connections' in snapshot:
            print(f"  Network Connections: {len(snapshot['network_connections'])}")
        if 'environment_variables' in snapshot:
            print(f"  Environment Variables: {len(snapshot['environment_variables'])}")

        # Show top processes by name
        if args.verbose and 'processes' in snapshot:
            print("\nTop 10 Processes:")
            print("-" * 80)
            for proc in snapshot['processes'][:10]:
                print(f"  {proc['name']} (PID: {proc['pid']}) - User: {proc.get('username', 'N/A')}")

        # Show disk usage
        if 'disk_usage' in snapshot:
            print("\nDisk Usage:")
            print("-" * 80)
            for disk in snapshot['disk_usage']:
                print(f"  {disk['mountpoint']} ({disk['device']}): {disk['percent']}% used "
                      f"({disk['used_gb']}/{disk['total_gb']} GB)")

        print("=" * 80)

        return 0

    except FileNotFoundError:
        print(f"Error: Snapshot file '{args.snapshot}' not found", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error viewing snapshot: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='System Snapshot Tool - Capture and compare system configurations over time',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a snapshot
  %(prog)s create -o my_snapshot.json

  # Create a snapshot without package information (faster)
  %(prog)s create --no-packages

  # Compare two snapshots
  %(prog)s compare snapshot1.json snapshot2.json

  # Compare and save report to file
  %(prog)s compare snapshot1.json snapshot2.json -o report.txt

  # List all snapshots in current directory
  %(prog)s list

  # View details of a snapshot
  %(prog)s view snapshot.json

For more information, visit: https://github.com/your-repo/system-snapshot-tool
        """
    )

    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose output')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Create snapshot command
    create_parser = subparsers.add_parser('create', help='Create a new system snapshot')
    create_parser.add_argument('-o', '--output', help='Output file path (default: snapshot_<timestamp>.json)')
    create_parser.add_argument('--no-packages', action='store_true',
                              help='Skip package collection (faster)')
    create_parser.add_argument('--no-network', action='store_true',
                              help='Skip network connection collection')
    create_parser.add_argument('--include-env', action='store_true',
                              help='Include environment variables (sensitive data will be redacted)')
    create_parser.set_defaults(func=create_snapshot)

    # Compare snapshots command
    compare_parser = subparsers.add_parser('compare', help='Compare two snapshots')
    compare_parser.add_argument('snapshot1', help='First snapshot file')
    compare_parser.add_argument('snapshot2', help='Second snapshot file')
    compare_parser.add_argument('-o', '--output', help='Output report file')
    compare_parser.add_argument('-j', '--json-output', help='Save detailed comparison as JSON')
    compare_parser.set_defaults(func=compare_snapshots)

    # List snapshots command
    list_parser = subparsers.add_parser('list', help='List available snapshots')
    list_parser.add_argument('-d', '--directory', default='.',
                            help='Directory to search for snapshots (default: current directory)')
    list_parser.set_defaults(func=list_snapshots)

    # View snapshot command
    view_parser = subparsers.add_parser('view', help='View details of a snapshot')
    view_parser.add_argument('snapshot', help='Snapshot file to view')
    view_parser.set_defaults(func=view_snapshot)

    # Parse arguments
    args = parser.parse_args()

    # If no command specified, print help
    if not args.command:
        parser.print_help()
        return 0

    # Execute the command
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"\nUnexpected error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
