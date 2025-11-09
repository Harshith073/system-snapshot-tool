# System Snapshot Tool

A comprehensive Python-based utility that captures snapshots of system configurations, installed software, and running processes for comparison over time. This tool helps detect unauthorized changes, track system evolution, and maintain configuration consistency.

## Features

- **Comprehensive System Capture**
  - System information (OS, hostname, architecture, CPU details)
  - Running processes with detailed information
  - Installed packages (APT, RPM, and PIP packages)
  - Disk usage and partition information
  - Network connections
  - Logged-in users
  - Environment variables (with sensitive data redaction)

- **Intelligent Comparison**
  - Side-by-side snapshot comparison
  - Detect new, removed, and updated packages
  - Track process changes
  - Monitor disk usage changes
  - Identify new/closed network connections
  - Track user login/logout events

- **Detailed Reporting**
  - Human-readable text reports
  - JSON export for programmatic analysis
  - Configurable verbosity levels
  - Summary statistics

- **Security-Focused**
  - Automatic redaction of sensitive environment variables
  - Helps detect unauthorized changes
  - Audit trail for system modifications

## Requirements

- Python 3.6 or higher
- Linux-based operating system (tested on Ubuntu, Debian, RHEL, CentOS)
- Optional: elevated privileges for complete network connection information

## Installation

1. Clone the repository:
```bash
git clone https://github.com/your-repo/system-snapshot-tool.git
cd system-snapshot-tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Make the script executable (optional):
```bash
chmod +x snapshot_tool.py
```

## Usage

### Creating a Snapshot

Create a complete system snapshot:
```bash
python snapshot_tool.py create
```

Save to a specific file:
```bash
python snapshot_tool.py create -o baseline_snapshot.json
```

Create a quick snapshot without package information (faster):
```bash
python snapshot_tool.py create --no-packages
```

Skip network connection collection:
```bash
python snapshot_tool.py create --no-network
```

Include environment variables:
```bash
python snapshot_tool.py create --include-env
```

### Comparing Snapshots

Compare two snapshots and display the report:
```bash
python snapshot_tool.py compare snapshot1.json snapshot2.json
```

Save the comparison report to a file:
```bash
python snapshot_tool.py compare snapshot1.json snapshot2.json -o comparison_report.txt
```

Save detailed JSON comparison:
```bash
python snapshot_tool.py compare snapshot1.json snapshot2.json -j detailed_comparison.json
```

### Listing Snapshots

List all snapshot files in the current directory:
```bash
python snapshot_tool.py list
```

List snapshots in a specific directory:
```bash
python snapshot_tool.py list -d /path/to/snapshots
```

### Viewing Snapshot Details

View summary of a snapshot:
```bash
python snapshot_tool.py view snapshot.json
```

View detailed information:
```bash
python snapshot_tool.py view snapshot.json -v
```

## Use Cases

### 1. Security Auditing
Create baseline snapshots of production systems and regularly compare them to detect:
- Unauthorized software installations
- Suspicious new processes
- Unexpected configuration changes

```bash
# Create baseline
python snapshot_tool.py create -o baseline.json

# Later, create a new snapshot and compare
python snapshot_tool.py create -o current.json
python snapshot_tool.py compare baseline.json current.json -o audit_report.txt
```

### 2. Change Tracking
Monitor system changes before and after updates or maintenance:

```bash
# Before maintenance
python snapshot_tool.py create -o pre_maintenance.json

# After maintenance
python snapshot_tool.py create -o post_maintenance.json

# Review changes
python snapshot_tool.py compare pre_maintenance.json post_maintenance.json
```

### 3. Configuration Management
Track configuration drift across multiple systems:

```bash
# On each system
python snapshot_tool.py create -o system_$(hostname)_$(date +%Y%m%d).json

# Compare systems
python snapshot_tool.py compare system_server1_20250109.json system_server2_20250109.json
```

### 4. Troubleshooting
Capture system state when issues occur:

```bash
# When system is healthy
python snapshot_tool.py create -o healthy_state.json

# When problems occur
python snapshot_tool.py create -o problem_state.json

# Identify what changed
python snapshot_tool.py compare healthy_state.json problem_state.json
```

## Example Output

### Snapshot Creation
```
Capturing system snapshot...
Capturing network connections...
Capturing installed packages...
Snapshot capture complete!
Snapshot saved to: snapshot_20250109_143022.json

Snapshot Summary:
  Processes: 142
  Disk Partitions: 3
  APT Packages: 1523
  PIP Packages: 87
  Network Connections: 23
```

### Comparison Report
```
================================================================================
SYSTEM SNAPSHOT COMPARISON REPORT
================================================================================
Snapshot 1: 2025-01-09T14:30:22.123456
Snapshot 2: 2025-01-09T15:45:33.654321
================================================================================

PROCESS CHANGES:
--------------------------------------------------------------------------------
Total processes: 142 → 145

  New Processes (3):
    + nginx (PID: 12345, User: www-data)
    + redis-server (PID: 12346, User: redis)
    + python3 (PID: 12347, User: admin)

APT PACKAGE CHANGES:
--------------------------------------------------------------------------------
Total packages: 1523 → 1525

  New Packages (2):
    + nginx (1.18.0-6ubuntu14)
    + redis-server (6.0.16-1ubuntu1)

DISK USAGE CHANGES:
--------------------------------------------------------------------------------
  /dev/sda1 (/):
    Usage: 45.2% → 46.8% (+2.3 GB)
    Free space: 123.4 GB → 121.1 GB

================================================================================
END OF REPORT
================================================================================
```

## Advanced Features

### Running with Elevated Privileges

For complete network connection information, run with sudo:
```bash
sudo python snapshot_tool.py create
```

### Automated Monitoring

Create a cron job to take daily snapshots:
```bash
# Add to crontab (crontab -e)
0 2 * * * cd /path/to/system-snapshot-tool && python snapshot_tool.py create -o snapshots/daily_$(date +\%Y\%m\%d).json
```

### Integration with Scripts

Use the tool in your own Python scripts:
```python
from system_snapshot import SystemSnapshot, SnapshotComparator

# Create and save a snapshot
snapshot = SystemSnapshot()
snapshot.capture_full_snapshot()
snapshot.save_snapshot('my_snapshot.json')

# Compare snapshots
snap1 = SystemSnapshot.load_snapshot('snapshot1.json')
snap2 = SystemSnapshot.load_snapshot('snapshot2.json')
comparator = SnapshotComparator(snap1, snap2)
differences = comparator.compare_all()
report = comparator.generate_report('report.txt')
```

## What Gets Captured

### System Information
- Hostname, platform, OS version
- CPU information
- Boot time
- Python version

### Processes
- Process ID (PID)
- Process name
- Username
- Status
- Creation time
- Command line

### Packages
- **APT packages** (Debian/Ubuntu): name, version, architecture
- **RPM packages** (RHEL/CentOS/Fedora): name, version, architecture
- **PIP packages**: name, version

### Disk Usage
- Device name
- Mount point
- Filesystem type
- Total, used, and free space
- Usage percentage

### Network Connections
- File descriptor
- Protocol family and type
- Local and remote addresses
- Connection status
- Associated process ID

### Users
- Username
- Terminal
- Host
- Login time

### Environment Variables
- All environment variables
- Automatic redaction of sensitive values (PASSWORD, SECRET, TOKEN, KEY, CREDENTIAL)

## Security Considerations

1. **Sensitive Data**: Environment variables containing passwords, secrets, tokens, or keys are automatically redacted
2. **File Permissions**: Snapshots may contain sensitive system information - store them securely
3. **Network Data**: Network connection information requires elevated privileges on most systems
4. **Privacy**: User session information is captured - ensure compliance with your organization's policies

## Troubleshooting

### Permission Denied Errors
Some features require elevated privileges. Run with `sudo` for complete information.

### Package Detection Issues
The tool attempts to detect packages using multiple package managers. If your distribution uses a different package manager, some packages may not be detected.

### Large Snapshot Files
Snapshots with many packages or processes can be large. Use `--no-packages` to create smaller snapshots when package information isn't needed.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Target Audience

- **IT Administrators**: Track system configurations across multiple servers
- **Security Professionals**: Detect unauthorized changes and maintain audit trails
- **DevOps Engineers**: Monitor infrastructure changes and configuration drift
- **Advanced Users**: Maintain system consistency and troubleshoot issues

## Future Enhancements

- [ ] Support for Windows systems
- [ ] Support for macOS
- [ ] File integrity monitoring (hash tracking)
- [ ] Database storage for historical snapshots
- [ ] Web-based dashboard
- [ ] Alerting and notifications
- [ ] Docker container support
- [ ] Kubernetes cluster monitoring

## Author

System Snapshot Tool - A comprehensive system monitoring and comparison utility

## Acknowledgments

Built using:
- [psutil](https://github.com/giampaolo/psutil) - Cross-platform system and process utilities
- Python's standard `json` library for data serialization
