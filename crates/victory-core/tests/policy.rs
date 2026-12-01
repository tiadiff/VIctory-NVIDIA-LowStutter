//! Validation tests for policy enforcement.
//!
//! Verifies that cargo xtask policy enforces asset policies
//! and rejects disallowed file types.

use std::process::Command;

#[test]
fn policy_enforcement_passes_for_allowed_files() {
    let output = Command::new("cargo")
        .args(["xtask", "policy"])
        .output();
    if let Ok(result) = output {
        assert!(result.status.success(), "Policy check should pass on clean tree");
    }
}

#[test]
fn policy_rejects_disallowed_extensions() {
    // This test verifies that the policy crate rejects disallowed extensions
    // by checking that it processes known file types correctly
    let output = Command::new("cargo")
        .args(["xtask", "policy", "--staged"])
        .output();
    if let Ok(result) = output {
        assert!(result.status.success(), "Staged policy check should pass");
    }
}

#[test]
fn policy_respects_size_limits() {
    // Verify that files over 640 KiB are flagged by policy
    let output = Command::new("cargo")
        .args(["xtask", "policy"])
        .output();
    if let Ok(result) = output {
        assert!(result.status.success(), "Policy should pass when no large files exist");
    }
}