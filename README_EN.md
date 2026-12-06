# OnePlus 16 AERA Recovery

[中文](README.md) | English

This is the standalone AERA device tree for the OnePlus 16. The goal is a
complete native AERA recovery. Skyward is used only as a reference for device
boot, touch, and Wi-Fi behavior.

| Item | Configuration |
|---|---|
| Branch | `aera-art-17.0` |
| Model | OnePlus 16 / PYB110 / OP64E1L1 |
| Platform | art / SM8975 |
| Kernel | Android 17 / 6.18 / 4 KiB pages |
| Display | 1272 × 2772 |
| GPU | Adreno 850 v2 |
| Recovery carrier | 96 MiB `vendor_boot`, header v4 recovery ramdisk |
| Touch | HBP kernel module and HBP5 HAL |
| Wi-Fi | Device `qca_cld3_fig_v2`, CNSS2 |
| Encryption | ext4 metadata, F2FS data, fscrypt v2, wrappedkey_v0 |

The build platform remains the upstream Android 16 branch. `17.0` is the
product name; the device itself runs Android 17. Runtime OEM services and
libraries come from this model and use a separate Android 17 linker and
library directory.

The feature scope includes the native UI, Simplified Chinese, file management,
encrypted-data access, partition backup and restore, ADB/MTP/sideload,
fastbootd, Wi-Fi, mobile data, audio, graphics, vibration, charging,
fingerprint unlock, root management, EFISP, and signed plugins. Source
adaptation, cloud builds, packaging checks, and device acceptance are recorded
separately for each feature. A successful compile is not a substitute for a
device result.

## Build and artifacts

Pushing this branch triggers the GitHub Actions workflow **Build AERA Recovery
art**. The workflow syncs the exact revisions of the AERA core and its
dependencies, builds AERA, produces the `vendor_boot` image and a signed
installer ZIP, and stores the digest and verification report. Verify the
Actions artifact before publishing a Release or an image update.

The runtime package uses a 64 MiB LZMA2 dictionary readable by the early
extractor. GPU libraries, root providers, and static resources are compressed
with the other runtime files. The official XZ 5.8.4 source and its digest are
pinned so that host-side encoder differences cannot change the space result.
`init`, ADB, shell, ueventd, static BusyBox, and their early dependencies remain
uncompressed; logs and Binder services started during init are available after
early-init extraction. If native compilation succeeds but final packaging
fails, the separate packaging flow can reuse the exact compiled artifacts,
verify that every file's content, permissions, owner, and timestamps are
unchanged, and sign the result again.

The main GitHub repository is `cvhhji/android_device_oneplus_art-AERA`; the
Gitee mirror is `zaomi/android_device_oneplus_art-AERA`. The stable and nightly
catalogs are `catalog.json` and `catalog-nightly.json` on the
`aera-recovery-assets` branch. The native updater downloads `recovery.cpio` and
`recovery.cpio.sig`; the Gitee chunks are reassembled after download, and the
GitHub Release provides the complete payload and a backup URL. Downloads keep
TLS, model matching, signature, and SHA-256 verification. The shared signing
plugin continues to use the existing infiniti plugin source.

The update catalog prefers the separate GitHub `aera-recovery-assets` branch,
with the Gitee directory as a fallback. The GitHub channel uses the complete
CPIO and signature from a published Release, so it still works when the Gitee
upload is incomplete. When no accepted release exists, the catalog explicitly
keeps the device list empty. After a version passes acceptance and its assets
are published, use `tools/publish_update_catalog.py` to fast-forward the
catalog.

At cold boot, before security services start, recovery prepares a RAM snapshot
of the current-slot firmware and a read-only `persist` mount, then reads the
device's ATS2 and RTC-corrected time. ADB starts with recovery; after storage is
decrypted, MTP is enabled by default as the `18d1:4ee2` composite interface.
The user can disable it for the current session.

The art sources do not duplicate shared plugin download packages. Builds and
runtime fetch them from the signed plugin source.

The browser uses the KGSL GPU interface. After decryption it loads
`msm_kgsl.ko` from the current system and keeps the OEM node permissions. A
separate **Build art browser GPU runtime** workflow compiles the pinned Mesa
commit `406c855703729224ee9eb2cbe9334f687167f99d` in ARM64 Alpine and produces
only the KGSL Turnip driver, avoiding desktop window-system dependencies. The
Adreno 850 SFU repeat fix references
[Droid-Deck/Drivers #8](https://github.com/Droid-Deck/Drivers/pull/8) and
applies only to this chip ID. Device drivers ship with the image; the sandbox
verifies file ownership, permissions, length, and pinned SHA-256 before
mounting them read-only for the browser. Browser plugins continue to be
verified against their original signatures and complete payload digests;
plugin packages are not modified. The workflow also produces GPU
initialization, command-submission, and vector-compute diagnostics. Those
results and actual browser-page acceptance are recorded separately.

The default GMEM rendering on this chip distorts web geometry, so the driver
selects system-memory rendering. Off-device diagnostics use full-size indexed
texture rectangles, matrices, and pixel readback; graphics diagnostics and
actual browser pages are accepted separately.

Audio uses the current system's PAL, AGM, and dynamic playback plugins. The
device configuration declares the complete dependency set and preserves the
ODM's original route paths. The native snapshot program verifies each file, and
the media player has played three notification sounds on the device. The
separate packaging flow can optionally include this validated audio
configuration: it may only add the named plugin roots and three ODM route
bindings, records pre/post configuration digests plus the native build commit
and configuration commit, and leaves all other runtime files, permissions,
owners, and timestamps unchanged.

CPU policies `policy0`, `policy3`, and `policy6` use the device kernel's
`walt` governor by default, set during init. The separate packaging flow can
also add the same three defaults; its checks reject any additional frequency,
service, or boot-rule change.

The first flash can use the complete `vendor_boot.img`. Subsequent native
updates and the installer ZIP read the current boot slot's `vendor_boot`, back
it up, replace only the recovery fragment named `recovery` with type 2, then
repack and verify the written result. All other fragments, DTB, bootconfig,
ramdisk names, and board ID in the current image are preserved. The flow stops
if it cannot determine the slot, if the signature does not match, or if the
fragment exceeds the space budget. The original image backup is stored in
internal storage at `AERA/Backups/vendor_boot`.

## Upstream synchronization

Eight upstream device-tree commits from `351efa7` through `f7fca59` were
reviewed. Infiniti's separate recovery partition, 6.12 modules, SM8850
drivers, and model paths were adapted to art hardware. Runtime package
compression also covers the `vendor_boot` recovery fragment; root modules are
filtered for 6.18; the launcher selects UEFI partitions.

The hardware dependency manifest is `prebuilt/art-hardware.json`. OEM
binaries, firmware, and checksums are bound to the device model and are not a
generic package for other models.

---

This English translation mirrors `README.md`. If the two files diverge, the
Chinese source is authoritative.
