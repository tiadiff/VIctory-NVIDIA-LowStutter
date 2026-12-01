//! Validation tests for release binary existence and sizes.
//!
//! Verifies that the release build produces a valid executable
//! with reasonable size constraints.

use std::fs;

fn get_file_size(path: &str) -> Option<u64> {
    fs::metadata(path).ok().map(|m| m.len())
}

#[test]
fn release_binary_exists() {
    let path = "target/release/victory.exe";
    assert!(
        get_file_size(path).is_some(),
        "Release binary {} must exist after build", path
    );
}

#[test]
fn release_binary_nonzero_size() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        assert!(size > 0, "Release binary must have nonzero size, got {} bytes", size);
    }
}

#[test]
fn release_binary_reasonable_size() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        assert!(
            size < 50 * 1024 * 1024,
            "Release binary {} must be under 50 MB, got {} bytes", path, size
        );
    }
}

#[test]
fn release_binary_pe_signature() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        match fs::read(path) {
            Ok(data) => {
                assert!(data.len() >= 4, "File too small for PE signature");
                let sig = u32::from_le_bytes([data[0], data[1], data[2], data[3]]);
                assert_eq!(sig, 0x5a4d_0000, "Release binary must start with MZ signature");
            }
            Err(_) => panic!("Release binary {} must be readable", path),
        }
    }
}

#[test]
fn release_binary_minimum_size() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        assert!(
            size >= 1024 * 1024,
            "Release binary {} must be at least 1 MB, got {} bytes", path, size
        );
    }
}

#[test]
fn release_binary_not_empty() {
    let path = "target/release/victory.exe";
    match fs::read(path) {
        Ok(data) => assert!(!data.is_empty(), "Release binary must not be empty"),
        Err(_) => panic!("Release binary {} must exist", path),
    }
}

#[test]
fn release_binary_valid_pe_header() {
    let path = "target/release/victory.exe";
    match fs::read(path) {
        Ok(data) => {
            assert!(data.len() >= 2, "File too small for PE header");
            let magic = u16::from_le_bytes([data[0], data[1]]);
            assert_eq!(magic, 0x4D5A, "PE signature must be MZ");
        }
        Err(_) => panic!("Release binary {} must exist", path),
    }
}

#[test]
fn release_binary_not_debug_size() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        assert!(
            size < 100 * 1024 * 1024,
            "Release binary {} must be under 100 MB, got {} bytes", path, size
        );
    }
}

#[test]
fn release_binary_consistent_build() {
    let path = "target/release/victory.exe";
    if let Some(size) = get_file_size(path) {
        assert!(size > 100 * 1024, "Release binary must be substantial (>100 KB)");
    }
}

#[test]
fn release_binary_no_crash_dump() {
    let path = "target/release/victory.exe";
    match fs::read(path) {
        Ok(data) => {
            for i in 0..data.len().saturating_sub(3) {
                let four_bytes: u32 = u32::from_le_bytes([data[i], data[i+1], data[i+2], data[i+3]]);
                assert_ne!(four_bytes, 0xdeadbeef, "Binary must not contain crash dump signature");
            }
        }
        Err(_) => panic!("Release binary {} must exist", path),
    }
}

#[test]
fn release_binary_pe_header_offset_valid() {
    let path = "target/release/victory.exe";
    match fs::read(path) {
        Ok(data) => {
            if data.len() >= 4 {
                let pe_offset = u32::from_le_bytes([data[0x3C], data[0x3D], data[0x3E], data[0x3F]]) as usize;
                assert!(pe_offset < data.len(), "PE header offset must be within file bounds");
            }
        }
        Err(_) => panic!("Release binary {} must exist", path),
    }
}

#[test]
fn release_binary_section_count_valid() {
    let path = "target/release/victory.exe";
    match fs::read(path) {
        Ok(data) => {
            if data.len() >= 4 {
                let pe_offset = u32::from_le_bytes([data[0x3C], data[0x3D], data[0x3E], data[0x3F]]) as usize;
                if pe_offset + 2 < data.len() {
                    let section_count = u16::from_le_bytes([data[pe_offset + 0x0A], data[pe_offset + 0x0B]]);
                    assert!(section_count > 0 && section_count < 100, "Section count must be valid (0 < n < 100)");
                }
            }
        }
        Err(_) => panic!("Release binary {} must exist", path),
    }
}
