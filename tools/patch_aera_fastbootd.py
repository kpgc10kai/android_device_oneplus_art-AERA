#!/usr/bin/env python3
"""Add diagnostics and a cold-fastbootd fallback to AERA live fastbootd.

The AERA UI normally switches from recovery to userspace fastbootd in place.
If that transition cannot release Super, the current implementation silently
returns to recovery. This patch logs every early failure and falls back to the
existing cold-fastbootd reboot path instead of pretending the switch worked.

Run from the device tree:

    python3 tools/patch_aera_fastbootd.py <AERA source root>

The script is idempotent.
"""

from pathlib import Path
import sys


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        if new in text:
            return text
        raise SystemExit(f"patch anchor missing: {label}")
    if text.count(old) != 1:
        raise SystemExit(f"patch anchor is not unique: {label}")
    return text.replace(old, new, 1)


def patch_backend(root: Path) -> bool:
    path = root / "bootable/recovery/aeraui/platform/aera_backend.cpp"
    text = path.read_text(encoding="utf-8")
    old = """  aera::mobile::StorageLease mobile_lease;
  if (!mobile_lease) return false;
"""
    new = """  aera::mobile::StorageLease mobile_lease;
  if (!mobile_lease) {
    LOGERR("AERA live fastbootd: mobile storage lease unavailable.\\n");
    return false;
  }
"""
    updated = replace_once(text, old, new, "StorageLease failure log")
    if updated != text:
        path.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def patch_runner(root: Path) -> bool:
    path = root / "bootable/recovery/aeraui/core/runner.cpp"
    text = path.read_text(encoding="utf-8")
    old = """                } else {
                    engine.SetFastbootMode(false);
                }
                gModeTransitionBusy.store(false, std::memory_order_release);
                continue;
"""
    new = """                } else {
                    // Live fastbootd could not release Super. Do not silently
                    // return to recovery: request the existing cold path,
                    // which lets TWRP set up fastbootd through a normal reboot.
                    __android_log_print(
                        ANDROID_LOG_ERROR, kLogTag,
                        "live fastbootd transition failed; requesting cold fastbootd");
                    engine.SetFastbootMode(false);
                    engine.AbandonForTerminalAction();
                    gModeTransitionBusy.store(false, std::memory_order_release);
                    return ToRunResult(Action::kRebootFastbootd);
                }
                gModeTransitionBusy.store(false, std::memory_order_release);
                continue;
"""
    updated = replace_once(text, old, new, "live fastbootd fallback")
    if updated != text:
        path.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} <AERA source root>")
    root = Path(sys.argv[1])
    backend_changed = patch_backend(root)
    runner_changed = patch_runner(root)
    print(
        "AERA fastbootd patch: "
        f"backend={'changed' if backend_changed else 'already applied'}, "
        f"runner={'changed' if runner_changed else 'already applied'}"
    )


if __name__ == "__main__":
    main()
