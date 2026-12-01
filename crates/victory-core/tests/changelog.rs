//! Validation tests for CHANGELOG.md format and structure.
//!
//! Ensures every contributor follows the required changelog conventions.

use std::fs;

fn read_changelog() -> String {
    let manifest = std::env::var("CARGO_MANIFEST_DIR").unwrap_or_else(|_| "target/debug".to_string());
    // CARGo_MANIFEST_DIR points to crates/victory-core; workspace root is two levels up (crates/.. and then CHANGELOG.md)
    let path = format!("{}/../../CHANGELOG.md", manifest);
    fs::read_to_string(&path).expect(&format!("CHANGELOG.md must exist at workspace root ({})", path))
}

#[test]
fn changelog_has_valid_header() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    assert!(!lines.is_empty(), "CHANGELOG should have at least one line");
    assert_eq!(lines[0], "# Changelog", "First line must be # Changelog");
}

#[test]
fn changelog_follows_date_format() {
    let text = read_changelog();
    for line in text.lines() {
        if line.starts_with("## ") {
            let rest = &line[3..];
            assert!(rest.len() >= 10 && rest.chars().take(4).all(|c| c.is_ascii_digit()) && rest.chars().nth(4) == Some('-') && rest.chars().skip(5).take(2).all(|c| c.is_ascii_digit()) && rest.chars().nth(7) == Some('-') && rest.chars().skip(8).take(2).all(|c| c.is_ascii_digit()), "Section header must match date format: {}", line);
        }
    }
}

#[test]
fn changelog_has_section_headers() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut found_added = false;
    for line in &lines {
        if *line == "### Added" {
            found_added = true;
            break;
        }
    }
    assert!(found_added, "CHANGELOG must have a ### Added section");
}

#[test]
fn changelog_no_duplicate_entries() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut seen_dates = std::collections::HashSet::new();
    for line in &lines {
        if line.starts_with("## [") {
            let date_part = &line[3..];
            assert!(seen_dates.insert(date_part.to_string()), "Duplicate date found: {}", date_part);
        }
    }
}

#[test]
fn changelog_has_notes_section() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut found_notes = false;
    for line in &lines {
        if *line == "### Notes" {
            found_notes = true;
            break;
        }
    }
    assert!(found_notes, "CHANGELOG must have a ### Notes section");
}

#[test]
fn changelog_date_format_strict() {
    let text = read_changelog();
    for line in text.lines() {
        if line.starts_with("## [") {
            let rest = &line[3..]; // "[YYYY-MM-DD]" format
            assert!(rest.len() == 10, "Date section must be exactly 10 chars: {}", line);
            let year = rest.chars().take(4).collect::<String>();
            let month = rest.chars().skip(5).take(2).collect::<String>();
            let day = rest.chars().skip(8).take(2).collect::<String>();
            assert!(year.chars().all(|c| c.is_ascii_digit()), "Year must be digits: {}", year);
            assert!(month.chars().all(|c| c.is_ascii_digit()), "Month must be digits: {}", month);
            assert!(day.chars().all(|c| c.is_ascii_digit()), "Day must be digits: {}", day);
            let month_num: u32 = month.parse().unwrap();
            let day_num: u32 = day.parse().unwrap();
            assert!(month_num >= 1 && month_num <= 12, "Month {} out of range", month);
            assert!(day_num >= 1 && day_num <= 31, "Day {} out of range", day);
        }
    }
}

#[test]
fn changelog_entry_format() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut in_content_section = false;
    for line in &lines {
        if line.starts_with("###") {
            in_content_section = true;
        } else if line.starts_with("- ") {
            assert!(in_content_section, "Bullet point must be under a section header");
            let trimmed = line.trim();
            assert!(!trimmed.is_empty(), "Entry text cannot be empty");
        } else if line.starts_with("##") && !line.starts_with("###") {
            in_content_section = false;
        }
    }
}

#[test]
fn changelog_no_placeholder_entries() {
    let text = read_changelog();
    let placeholder_keywords = ["TODO", "FIXME", "TBD", "PLACEHOLDER"];
    for keyword in &placeholder_keywords {
        assert!(
            !text.contains(keyword),
            "CHANGELOG must not contain placeholder markers like '{}'",
            keyword
        );
    }
}

#[test]
fn changelog_section_order() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut added_pos = None;
    let mut notes_pos = None;
    for (i, line) in lines.iter().enumerate() {
        if *line == "### Added" {
            added_pos = Some(i);
        } else if *line == "### Notes" {
            notes_pos = Some(i);
        }
    }
    assert!(added_pos.is_some(), "Must have ### Added section");
    assert!(notes_pos.is_some(), "Must have ### Notes section");
    assert!(added_pos.unwrap() < notes_pos.unwrap(), "### Added must come before ### Notes");
}

#[test]
fn changelog_no_duplicate_bullet_points() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut seen_entries = std::collections::HashSet::new();
    for line in &lines {
        if line.starts_with("- ") {
            let entry = line.trim_start_matches("- ").trim();
            assert!(seen_entries.insert(entry.to_string()), "Duplicate entry found: {}", entry);
        }
    }
}

#[test]
fn changelog_has_description_line() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut found_desc = false;
    for line in &lines {
        if *line == "All notable changes to this project will be documented in this file." {
            found_desc = true;
            break;
        }
    }
    assert!(found_desc, "CHANGELOG must have the description line after # Changelog");
}

#[test]
fn changelog_date_is_recent() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    for line in &lines {
        if line.starts_with("## [") {
            let date_str = &line[3..13]; // "[YYYY-MM-DD]"
            let parts: Vec<&str> = date_str.split('-').collect();
            assert_eq!(parts.len(), 3, "Date format must be YYYY-MM-DD");
            let year: i32 = parts[0].parse().unwrap();
            assert!(year >= 2024 && year <= 2030, "Year {} out of reasonable range", year);
        }
    }
}

#[test]
fn changelog_no_trailing_whitespace() {
    let text = read_changelog();
    for (i, line) in text.lines().enumerate() {
        assert!(
            !line.ends_with(' ') && !line.ends_with('\t'),
            "Line {} has trailing whitespace",
            i + 1
        );
    }
}

#[test]
fn changelog_section_subsections_present() {
    let text = read_changelog();
    let lines: Vec<&str> = text.lines().collect();
    let mut found_added_subsection = false;
    let mut found_notes_subsection = false;
    for line in &lines {
        if *line == "### Added" {
            found_added_subsection = true;
        } else if *line == "### Notes" {
            found_notes_subsection = true;
        }
    }
    assert!(found_added_subsection, "CHANGELOG must have ### Added subsection");
    assert!(found_notes_subsection, "CHANGELOG must have ### Notes subsection");
}