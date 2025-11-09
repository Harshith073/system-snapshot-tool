#!/bin/bash
# Example usage script for System Snapshot Tool

echo "=========================================="
echo "System Snapshot Tool - Example Usage"
echo "=========================================="
echo ""

# Create a baseline snapshot
echo "1. Creating baseline snapshot..."
python snapshot_tool.py create -o baseline_snapshot.json
echo ""

# Wait a moment
sleep 2

# Create a second snapshot
echo "2. Creating current snapshot..."
python snapshot_tool.py create -o current_snapshot.json
echo ""

# List all snapshots
echo "3. Listing all snapshots..."
python snapshot_tool.py list
echo ""

# View baseline snapshot
echo "4. Viewing baseline snapshot details..."
python snapshot_tool.py view baseline_snapshot.json
echo ""

# Compare snapshots
echo "5. Comparing snapshots..."
python snapshot_tool.py compare baseline_snapshot.json current_snapshot.json -o comparison_report.txt
echo ""

echo "=========================================="
echo "Example complete!"
echo "Files created:"
echo "  - baseline_snapshot.json"
echo "  - current_snapshot.json"
echo "  - comparison_report.txt"
echo "=========================================="
