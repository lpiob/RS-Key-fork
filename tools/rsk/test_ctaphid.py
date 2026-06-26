# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 RS-Key contributors

"""Unit tests for rsk.ctaphid device discovery fallback logic (no hardware)."""

from rsk import ctaphid


def test_enumerate_fido_prefers_usage_page_and_skips_probe(monkeypatch):
    strict = {"path": b"fido0", "usage_page": ctaphid.FIDO_USAGE_PAGE}
    other = {"path": b"other0", "usage_page": 0}
    monkeypatch.setattr(ctaphid.hid, "enumerate", lambda: [strict, other])
    probes = []

    def _probe(info, timeout_ms=ctaphid.PROBE_TIMEOUT_MS):
        probes.append((info, timeout_ms))
        return True

    monkeypatch.setattr(ctaphid, "_probe_ctaphid_info", _probe)
    assert ctaphid.enumerate_fido() == [strict]
    assert probes == []


def test_enumerate_fido_falls_back_to_probe_and_deduplicates_paths(monkeypatch):
    infos = [
        {"path": b"if0", "usage_page": 0},
        {"path": b"if0", "usage_page": 0},  # duplicate hidapi entry
        {"path": b"if2", "usage_page": 0},
        {"usage_page": 0},
    ]
    monkeypatch.setattr(ctaphid.hid, "enumerate", lambda: infos)
    probed = []

    def _probe(info, timeout_ms=ctaphid.PROBE_TIMEOUT_MS):
        probed.append(info.get("path"))
        return info.get("path") == b"if2"

    monkeypatch.setattr(ctaphid, "_probe_ctaphid_info", _probe)
    assert ctaphid.enumerate_fido() == [infos[2]]
    assert probed == [b"if0", b"if2"]


def test_find_returns_first_discovered_entry(monkeypatch):
    first, second = {"path": b"fidoA"}, {"path": b"fidoB"}
    monkeypatch.setattr(ctaphid, "enumerate_fido", lambda: [first, second])
    assert ctaphid.find() == first


def test_find_returns_none_when_no_candidates(monkeypatch):
    monkeypatch.setattr(ctaphid, "enumerate_fido", lambda: [])
    assert ctaphid.find() is None
