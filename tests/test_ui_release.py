"""Source releases have a positive file boundary and never require a game dump."""

import hashlib
import json
import zipfile
from pathlib import Path

import pytest
from test_app import synthetic_spec

from clawshot.app import carryover
from clawshot.pack import ROOT
from clawshot.ui.release import EXTRA, build


def synthetic_source(root):
    names = (
        "pyproject.toml",
        "uv.lock",
        ".python-version",
        "README.md",
        "LICENSE",
        "NOTICE",
        "docs/seed-pack.md",
        "src/clawshot/pack/_nup/LICENSE.txt",
        "src/clawshot/pack/_nx/LICENSE.txt",
        "src/clawshot/patch/_goggles/LICENSE.txt",
        "src/clawshot/patch/_goggles/THIRD_PARTY.md",
        "src/clawshot/__init__.py",
        "src/clawshot/data/world.toml",
        *EXTRA,
    )
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('[project]\nversion="2.4.6"\n' if name == "pyproject.toml" else "synthetic source\n")
    for name in (
        "romfs/secret.zs",
        "keys.txt",
        "output/seed/romfs/secret.zs",
        ".tools/uv.exe",
        "src/clawshot/ui/static/private.bin",
        "plans/private.md",
    ):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"invented forbidden payload")


def test_release_lists_only_source_and_local_assets_with_no_game_and_does_not_overwrite(tmp_path, monkeypatch):
    root = tmp_path / "source"
    synthetic_source(root)
    monkeypatch.delenv("OOT_ROMFS", raising=False)
    first = build(tmp_path / "one", root=root)
    second = build(tmp_path / "two", root=root)
    assert first.name == "Clawshot-2.4.6.zip" and first.read_bytes() == second.read_bytes()
    with zipfile.ZipFile(first) as archive:
        names = {Path(name).relative_to("Clawshot-2.4.6").as_posix() for name in archive.namelist()}
        assert set(EXTRA) <= names
        assert {"LICENSE", "NOTICE", "uv.lock", "src/clawshot/data/world.toml", "READ ME FIRST.txt"} <= names
        assert {"src/clawshot/pack/_nup/LICENSE.txt", "src/clawshot/pack/_nx/LICENSE.txt"} <= names
        assert "src/clawshot/patch/_goggles/LICENSE.txt" in names
        assert "src/clawshot/patch/_goggles/THIRD_PARTY.md" in names
        assert all(b"invented forbidden payload" not in archive.read(name) for name in archive.namelist())
        for launcher in ("clawshot.sh", "Clawshot.command"):
            assert archive.getinfo(f"Clawshot-2.4.6/{launcher}").external_attr >> 16 & 0o111
    before = first.read_bytes(), first.stat().st_mtime_ns
    with pytest.raises(FileExistsError):
        build(first.parent, root=root)
    assert before == (first.read_bytes(), first.stat().st_mtime_ns)


def test_release_ships_the_complete_apache_license_with_the_adaptation(tmp_path):
    release = build(tmp_path)
    with zipfile.ZipFile(release) as archive:
        folder = release.stem
        licence = archive.read(f"{folder}/src/clawshot/patch/_goggles/LICENSE.txt")
        assert hashlib.sha256(licence).hexdigest() == "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
        assert archive.read(f"{folder}/NOTICE") == (ROOT / "NOTICE").read_bytes()
        assert f"{folder}/src/clawshot/patch/_goggles/longshot_vines.py" in archive.namelist()
        attribution = "src/clawshot/patch/_goggles/THIRD_PARTY.md"
        assert archive.read(f"{folder}/{attribution}") == (ROOT / attribution).read_bytes()


def test_released_app_can_carry_settings_using_its_shipped_release_defaults(tmp_path, monkeypatch):
    fixture = json.loads(Path(__file__).with_name("settings_carry_release.json").read_text(encoding="utf-8"))
    release = build(tmp_path / "release")
    with zipfile.ZipFile(release) as archive:
        data = archive.read(f"{release.stem}/src/clawshot/app/settings_releases.json")
    bundled = json.loads(data)
    provenance = bundled["versions"]["0.3.3"]
    assert (provenance["tag"], provenance["commit"]) == (fixture["tag"], fixture["commit"])
    shipped = tmp_path / "shipped-settings.json"
    shipped.write_bytes(data)
    with monkeypatch.context() as patch:
        patch.setattr(carryover, "RELEASES_PATH", shipped)
        carryover.release_snapshots.cache_clear()
        try:
            loaded = carryover.carry_string(fixture["share_string"], spec=synthetic_spec())
        finally:
            carryover.release_snapshots.cache_clear()
    assert loaded["valid"], loaded
    assert loaded["values"]["shop_slots"] == 3
    assert loaded["values"]["cheap_deku_shield"] is False
    assert not loaded["values"]["fast_start"]
