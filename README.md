# Pixel FeliCa Conversion Agent

An autonomous **Google Antigravity** workspace and skill (`pixel-felica-convert`) that converts a Global Google Pixel (Pixel 6 through 10 series) to a Japanese SKU to permanently enable **FeliCa / Osaifu-Keitai** (Suica, PASMO, ICOCA), then returns the device to 100% stock firmware with a **relocked bootloader**.

> [!WARNING]
> **Hardware Risk Disclaimer:** Modifying low-level partitions (`devinfo`) and unlocking/relocking a bootloader wipes all user data and carries inherent risk if interrupted or misused. Always verify backups and follow the safety guardrails in [GEMINI.md](./GEMINI.md).

## Architecture

This project uses a **headless `kptools` + RAM-only `fastboot boot`** workflow:
- **Zero APKs / Zero on-device root UI** (no Magisk/APatch manager apps installed on the phone).
- **Host-side kernel patching** via [`bmax121/KernelPatch`](https://github.com/bmax121/KernelPatch) (`kptools` + `kpimg-android`).
- **RAM-only temporary boot** (`fastboot boot new-boot.img`), leaving the on-disk `boot` partition untouched stock so the bootloader can be safely relocked afterward.
- **Immutable backup & strict byte-parity patching** of `/dev/block/by-name/devinfo` via [patch_devinfo.py](./.agents/skills/pixel-felica-convert/scripts/patch_devinfo.py) with SHA-256 verification.

## Project Structure

```text
pixel-felica-convert/
├── GEMINI.md                                      # Always-on workspace rules & safety guardrails
├── LICENSE
├── README.md
├── .gitignore                                     # Keeps runtime artifacts, images & state.json out of git
├── .agents/
│   └── skills/
│       └── pixel-felica-convert/
│           ├── SKILL.md                           # Step-by-step agent execution skill & SKU table
│           └── scripts/
│               └── patch_devinfo.py               # Safe 5-byte SKU patcher with SHA-256 verification
└── workspace/                                     # Runtime directory (contents gitignored)
```

## Prerequisites

- **Host OS:** macOS, Linux, or Windows with:
  - `adb` & `fastboot` (Android Platform Tools)
  - `python3`
  - `curl`
  - `unzip`
- **Google Antigravity IDE** configured for hardware access:
  1. Open **Settings > Security & Settings > Terminal Sandbox** and allow **Host USB / Local Hardware Access**.
  2. Under **Permissions**, set execution to **Ask on Destructive / Bootloader Commands**.
- **Pixel Device:**
  - Full backup of personal data (bootloader unlock & relock each wipe user data).
  - **OEM Unlocking** and **USB Debugging** enabled in *Settings > System > Developer options*.
  - Data-capable **USB-C cable** connected directly to the host.

## Usage

1. Clone this repository and open the folder in **Google Antigravity**.
2. Confirm `pixel-felica-convert` appears under **Customizations > Skills** (Workspace Skills).
3. Connect your Pixel via USB-C and prompt the agent:
   ```text
   Run the pixel-felica-convert skill to convert my connected Pixel to a Japanese SKU.
   ```
4. The agent will handle firmware retrieval, `kptools` patching, `devinfo` backup/patching, and stock verification, pausing only for the physical hardware confirmations on the device.

## Notes

- **Permanent SKU change:** Writing the patched SKU to `/dev/block/by-name/devinfo` persists across reboots, factory resets, and official OTA updates.
- **Required FeliCa Companion Apps:** After setup and Play Store sync, these 4 packages should install automatically on a Japanese SKU. If any are missing (e.g., on non-JP Google accounts), get them from **APKMirror**:
  - **Osaifu-Keitai** (`com.felicanetworks.mfm.main`)
  - **Mobile FeliCa Client** (`com.felicanetworks.mfc`)
  - **Osaifu-Keitai Setting Application** (`com.felicanetworks.mfs`)
  - **Google Play services for payments** (`com.google.android.gms.pay.sidecar`)
- **Camera shutter sound:** Japanese Pixel SKUs enforce the camera shutter sound at the system level.
- **Verified on:** Pixel 9 Pro Fold (`comet`, Android 17 `CP4A.261105.040.A1`, `GGH2X` → `GC15S`, relocked to stock).
