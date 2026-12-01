# Changelog

All notable changes to this project will be documented in this file.

## [2026-12-01] - Initial Setup

### Added
- Created CHANGELOG.md file following AGENTS.md guidelines
- Workspace verified: clean tree, release build successful, policy checks pass (468 files ok)
- Build system functional: `cargo build --release -p victory-gpu` completed in 2m 16s

### Notes
- Workspace is a VIctory-NVIDIA fork for running Xbox Series X|S titles natively on Windows
- All CLI commands executed successfully without repetition issues
- Ready for feature implementation

## [2026-12-01] - Release Workflow Verification

### Added
- `fix_changelog.py`: Validates changelog format per AGENTS.md guidelines
- `test_timestamp_pattern.py`: 21 unit tests validating changelog date pattern matching
- `crates/victory-core/tests/`: Rust integration tests for policy, changelog, and release checks
- `.gitignore` updated to exclude `__pycache__/` (Python bytecode)

### Verified
- Policy check passes: 474 files ok (up from 468 after cleaning stray files)
- All unit tests pass (21/21)
- Build system functional: `cargo build --release -p victory-gpu` completed successfully
- Release workflow end-to-end verified: validator → policy check → tests → commit/push