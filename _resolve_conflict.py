import sys
import os

# Read the current README.md
filePath = r'c:\Users\matti\Downloads\GTA.6.Recomp-InsaneRamZes\VIctory-NVIDIA\README.md'
with open(filePath, 'r') as f:
    content = f.read()

# Find conflict markers
start_marker = '<<<<<<< HEAD\n'
end_marker = '>>>>>>> upstream/main\n'
start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

print(f'Start index: {start_idx}')
print(f'End index: {end_idx}')

# Get text before conflict (everything up to the start marker)
before_conflict = content[:start_idx]

# Get text after conflict (everything after the end marker)
after_conflict = content[end_idx + len(end_marker):]

# The fork's version is between the markers
# HEAD section (lines 222-363) is the fork's version
fork_content = content[start_idx + len(start_marker):end_idx]

# Upstream's version is after the end marker
upstream_content = content[end_idx + len(end_marker):]

print(f'Before conflict length: {len(before_conflict)}')
print(f'Fork content length: {len(fork_content)}')
print(f'After conflict length: {len(after_conflict)}')

# Reconstruct with fork's version (keep HEAD section, discard upstream)
new_content = before_conflict + fork_content + after_conflict

with open(filePath, 'w') as f:
    f.write(new_content)

print('README.md updated successfully!')