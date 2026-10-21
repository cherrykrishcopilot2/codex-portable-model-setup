"""Portable Codex setup. Python 3.11+, standard library only. No inference calls."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import urllib.request
from decimal import Decimal, InvalidOperation

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "openrouter-free.config.toml"
STATE = ".portable-model-setup"


class SetupError(ValueError):
    """Safe diagnostic text that excludes user configuration values."""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    return tomllib.loads(data.decode("utf-8-sig"))


def safe_path(path):
    # Refuse links, junctions and other reparse points on every existing ancestor.
    for item in (path, *path.parents):
        if item.is_symlink() or (hasattr(item, "is_junction") and item.is_junction()):
            raise ValueError("Linked configuration paths are not supported")
        if os.name == "nt" and item.exists():
            if item.lstat().st_file_attributes & 0x400:
                raise ValueError("Reparse-point configuration paths are not supported")


def private(path, directory=False):
    if os.name == "nt":
        # Use a SID to avoid localized account names and shell interpolation.
        who = subprocess.run(["whoami", "/user", "/fo", "csv", "/nh"],
                             check=True, capture_output=True, text=True).stdout
        import csv
        sid = next(csv.reader([who.strip()]))[1]
        grant = "*" + sid + (":(OI)(CI)F" if directory else ":F")
        subprocess.run(["icacls", str(path), "/inheritance:r", "/grant:r", grant],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        path.chmod(0o700 if directory else 0o600)


def write_new(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    private(path)


def replace(path, data):
    fd, name = tempfile.mkstemp(prefix=".portable-", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        private(temp)
        os.replace(temp, path)
    finally:
        if temp.exists():
            temp.unlink()


@contextlib.contextmanager
def locked(home):
    safe_path(home)
    home.mkdir(parents=True, exist_ok=True)
    state = home / STATE
    safe_path(state)
    if not state.exists():
        state.mkdir(mode=0o700)
        private(state, True)
    lock = state / "operation.lock"
    # A crash leaves this lock in place. Inspect recovery files before manual removal.
    lock.mkdir()
    try:
        yield state
    finally:
        lock.rmdir()


def read_optional(path):
    safe_path(path)
    return path.read_bytes() if path.exists() else None


def prerequisites():
    executable = shutil.which("codex")
    if not executable:
        raise ValueError("Codex CLI is missing. Install it using the official instructions.")
    # Help/version do not authenticate or run an inference request.
    result = subprocess.run([executable, "--version"], capture_output=True, text=True, check=True)
    match = re.search(r"codex-cli (\d+)\.(\d+)\.(\d+)", result.stdout)
    if not match or tuple(map(int, match.groups())) < (0, 134, 0):
        raise ValueError("This setup requires Codex CLI 0.134.0 or later.")
    return result.stdout.strip()


def template():
    provider = (ROOT / "config/openrouter-provider.toml").read_bytes()
    profile = (ROOT / "config" / PROFILE).read_bytes()
    p = parse(provider)
    q = parse(profile)
    definition = p["model_providers"]["openrouter"]
    if definition["base_url"] != "https://openrouter.ai/api/v1" or definition["env_key"] != "OPENROUTER_API_KEY":
        raise ValueError("Unexpected provider endpoint or key variable")
    if q["model_provider"] != "openrouter" or not q["model"].endswith(":free"):
        raise ValueError("Only an exact free OpenRouter model is allowed")
    return provider, profile, p, q


def install(home):
    provider, profile, provider_data, _ = template()
    with locked(home) as state:
        manifest = state / "manifest.json"
        if manifest.exists():
            validate(home)
            print("PASSED: already installed; no files changed")
            return
        if any(state.iterdir()):
            # operation.lock is expected; other files may be interrupted transaction evidence.
            if set(p.name for p in state.iterdir()) != {"operation.lock"}:
                raise SetupError("Recovery evidence exists. Follow troubleshooting before installing again.")
        config_path = home / "config.toml"
        profile_path = home / PROFILE
        original = read_optional(config_path)
        original_profile = read_optional(profile_path)
        before = parse(original or b"")
        existing = before.get("model_providers", {}).get("openrouter")
        expected = provider_data["model_providers"]["openrouter"]
        if existing is not None and existing != expected:
            raise SetupError("Existing OpenRouter provider conflicts; no configuration changed")
        if original_profile is not None and original_profile != profile:
            raise SetupError("Existing free profile conflicts; no configuration changed")
        updated = original or b""
        if existing is None:
            updated += b"\n" + provider
        after = parse(updated)
        if existing is None:
            # Compare parsed values, including TOML dates, without reserializing them.
            expected_before = dict(before)
            expected_before["model_providers"] = dict(before.get("model_providers", {}), openrouter=expected)
            if after != expected_before:
                raise ValueError("Merge changed unrelated settings")
        record = {"version": 1, "config_existed": original is not None,
                  "profile_created": original_profile is None,
                  "config_before": digest(original or b""),
                  "config_after": digest(updated), "profile_after": digest(profile)}
        # Persist recovery inputs before editing the active files. Backups stay outside Git.
        write_new(state / "config.before", original or b"")
        write_new(state / "config.installed", updated)
        write_new(state / "profile.installed", profile)
        write_new(state / "pending.json", json.dumps(record).encode())
        if read_optional(config_path) != original or read_optional(profile_path) != original_profile:
            raise ValueError("Configuration changed concurrently; no active files changed")
        replace(config_path, updated)
        if original_profile is None:
            write_new(profile_path, profile)
        os.replace(state / "pending.json", manifest)
    validate(home)
    print("PASSED: installed. Normal launch: codex. Free profile: codex --profile openrouter-free")


def manifest_data(state):
    path = state / "manifest.json"
    if not path.exists():
        path = state / "pending.json"
    safe_path(path)
    record = json.loads(path.read_text())
    if record.get("version") != 1:
        raise ValueError("Unsupported installation manifest")
    return record


def validate(home):
    state = home / STATE
    safe_path(state)
    record = manifest_data(state)
    config = read_optional(home / "config.toml")
    profile = read_optional(home / PROFILE)
    if config is None or profile is None:
        raise ValueError("Installed configuration or profile is missing")
    parse(config)
    p = parse(profile)
    if digest(config) != record["config_after"] or digest(profile) != record["profile_after"]:
        raise SetupError("Installed files changed; refusing automatic overwrite or rollback")
    if p["model_provider"] != "openrouter" or not p["model"].endswith(":free"):
        raise ValueError("Unexpected profile selection")
    print("PASSED: TOML, provider/profile selection and installed file hashes")
    print("Key: " + ("available" if os.environ.get("OPENROUTER_API_KEY") else "missing; live inference BLOCKED"))


def rollback(home):
    with locked(home) as state:
        if (state / "rolled-back.json").exists():
            print("PASSED: already rolled back")
            return
        record = manifest_data(state)
        original = read_optional(state / "config.before")
        if original is None or digest(original) != record["config_before"]:
            raise SetupError("Backup verification failed")
        config = read_optional(home / "config.toml")
        profile = read_optional(home / PROFILE)
        # Accept partial installation states, but never erase later user edits.
        if config is not None and digest(config) not in {record["config_before"], record["config_after"]}:
            raise SetupError("User config changed; manual merge required")
        if config is None and record["config_existed"]:
            raise ValueError("Original config is now missing; manual recovery required")
        if profile is not None and digest(profile) != record["profile_after"]:
            raise SetupError("User profile changed; manual recovery required")
        if record["config_existed"]:
            replace(home / "config.toml", original)
        elif config is not None:
            (home / "config.toml").unlink()
        if record["profile_created"] and profile is not None:
            (home / PROFILE).unlink()
        source = state / "manifest.json"
        if not source.exists():
            source = state / "pending.json"
        os.replace(source, state / "rolled-back.json")
    print("PASSED: restored previous configuration; backups retained")


def metadata(model):
    if not model.endswith(":free"):
        raise ValueError("Paid or unpinned model rejected")
    request = urllib.request.Request("https://openrouter.ai/api/v1/models", headers={"User-Agent": "portable-codex-setup/1"})
    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.load(response)
    matches = [m for m in data["data"] if m["id"] == model]
    if len(matches) != 1:
        raise ValueError("Model unavailable; no substitute selected")
    item = matches[0]
    pricing = item.get("pricing", {})
    if not {"prompt", "completion"}.issubset(pricing):
        raise ValueError("Token pricing is missing")
    for value in pricing.values():
        try:
            if Decimal(str(value)) != 0:
                raise ValueError("Nonzero or dynamic price rejected")
        except InvalidOperation:
            raise ValueError("Unrecognized pricing") from None
    if "tools" not in item.get("supported_parameters", []):
        raise ValueError("Model does not advertise tool support")
    print(json.dumps({k: item.get(k) for k in ("id", "context_length", "pricing", "supported_parameters")}))
    print("PASSED: published pricing fields are zero; tool support advertised")
    print("NOT TESTED: Codex tool execution. Request charges absent from metadata remain UNKNOWN.")


class SafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name) / "codex"
        self.home.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_preservation_idempotency_rollback(self):
        original = b'# comment\r\nmodel = "keep"\r\n[features]\r\nexample = true\r\n'
        (self.home / "config.toml").write_bytes(original)
        (self.home / "other.config.toml").write_bytes(b'model = "other"\n')
        (self.home / "auth.json").write_bytes(b'non-secret-test-sentinel')
        install(self.home)
        first = (self.home / "config.toml").read_bytes()
        install(self.home)
        self.assertEqual(first, (self.home / "config.toml").read_bytes())
        self.assertTrue(first.startswith(original))
        rollback(self.home)
        rollback(self.home)
        self.assertEqual(original, (self.home / "config.toml").read_bytes())
        self.assertFalse((self.home / PROFILE).exists())
        self.assertTrue((self.home / "other.config.toml").exists())
        self.assertEqual(b'non-secret-test-sentinel', (self.home / "auth.json").read_bytes())

    def test_new_config(self):
        install(self.home)
        rollback(self.home)
        self.assertFalse((self.home / "config.toml").exists())

    def test_invalid_toml(self):
        original = b'[bad\n'
        (self.home / "config.toml").write_bytes(original)
        with self.assertRaises(tomllib.TOMLDecodeError):
            install(self.home)
        self.assertEqual(original, (self.home / "config.toml").read_bytes())

    def test_conflicts(self):
        original = b'[model_providers.openrouter]\nname = "other"\n'
        (self.home / "config.toml").write_bytes(original)
        with self.assertRaises(ValueError):
            install(self.home)
        self.assertEqual(original, (self.home / "config.toml").read_bytes())

    def test_later_edits(self):
        install(self.home)
        with (self.home / "config.toml").open("ab") as stream:
            stream.write(b'\n# later user edit\n')
        with self.assertRaises(ValueError):
            rollback(self.home)

    def test_profile_conflict(self):
        (self.home / PROFILE).write_bytes(b'model = "other"')
        with self.assertRaises(ValueError):
            install(self.home)
        self.assertFalse((self.home / "config.toml").exists())

    def test_preexisting_profile_preserved(self):
        (self.home / PROFILE).write_bytes(template()[1])
        install(self.home)
        rollback(self.home)
        self.assertTrue((self.home / PROFILE).exists())

    def test_backup_tampering(self):
        install(self.home)
        (self.home / STATE / "config.before").write_bytes(b"changed")
        current = (self.home / "config.toml").read_bytes()
        with self.assertRaises(ValueError):
            rollback(self.home)
        self.assertEqual(current, (self.home / "config.toml").read_bytes())

    def test_interrupted_install_recovery(self):
        install(self.home)
        state = self.home / STATE
        os.replace(state / "manifest.json", state / "pending.json")
        (self.home / PROFILE).unlink()
        rollback(self.home)
        self.assertFalse((self.home / "config.toml").exists())

    def test_toml_dates_and_other_provider(self):
        original = b'date = 2026-10-21\n[model_providers.other]\nname = "keep"\n'
        (self.home / "config.toml").write_bytes(original)
        install(self.home)
        rollback(self.home)
        self.assertEqual(original, (self.home / "config.toml").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "validate", "rollback", "metadata", "test"])
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))))
    parser.add_argument("--model", default="cohere/north-mini-code:free")
    args = parser.parse_args()
    if args.action == "test":
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SafetyTests)
        return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1
    if args.action == "metadata":
        metadata(args.model)
    else:
        home = args.codex_home.absolute()
        if args.action in {"install", "validate"}:
            print(prerequisites())
        {"install": install, "validate": validate, "rollback": rollback}[args.action](home)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SetupError as error:
        print("FAILED: " + str(error), file=sys.stderr)
        sys.exit(1)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as error:
        # Do not print raw configuration, HTTP bodies, environment values or credentials.
        print("FAILED: " + type(error).__name__ + "; check prerequisites, conflicts and recovery guidance.", file=sys.stderr)
        sys.exit(1)
