---
name: pixel-felica-convert
description: Automatically converts a Global Google Pixel (Pixel 6 through 10) to a Japanese FeliCa-enabled SKU using host-side kptools patching and temporary fastboot boot, then restores stock state and relocks the bootloader.
---

# Pixel FeliCa Conversion Skill (Headless `kptools` Workflow)

Follow these phases sequentially. Persist state to `./workspace/state.json` after every step.

## SKU Lookup Table
| Device | Codename | Japanese SKU |
| :--- | :--- | :--- |
| Pixel 6 | `oriole` | `GR1YH` |
| Pixel 6 Pro | `raven` | `GF5KQ` |
| Pixel 6a | `bluejay` | `GB17L` |
| Pixel 7 | `panther` | `GO3Z5` |
| Pixel 7 Pro | `cheetah` | `GFE4J` |
| Pixel 7a | `lynx` | `G82U8` |
| Pixel Fold | `felix` | `GOB96` |
| Pixel 8 | `shiba` | `GZPFO` |
| Pixel 8 Pro | `husky` | `GE9DP` |
| Pixel 8a | `akita` | `G576D` |
| Pixel 9 | `tokay` | `G1B60` |
| Pixel 9 Pro | `caiman` | `GWVK6` |
| Pixel 9 Pro XL | `komodo` | `GQ57S` |
| Pixel 9 Pro Fold | `comet` | `GC15S` |
| Pixel 9a | `tegu` | `G3Y12` |
| Pixel 10 | `frankel` | `GL066` |
| Pixel 10 Pro | `blazer` | `GN4F5` |
| Pixel 10 Pro XL | `mustang` | `GYPW4` |
| Pixel 10 Pro Fold | `rango` | `GM66V` |
| Pixel 10a | `stallion` | `GV0BP` |

## Phase 1: Reconnaissance & Confirmation 1
1. Verify host tools: `adb`, `fastboot`, `python3`, `curl`, `unzip`.
2. Check `adb devices`. If unauthorized or disconnected, ask the user to connect the Pixel and accept USB Debugging.
3. Read device properties:
   - `codename`: `adb shell getprop ro.product.device`
   - `build_id`: `adb shell getprop ro.build.id`
   - `old_sku`: `adb shell getprop ro.boot.hardware.sku`
4. Match `codename` to `jp_sku` from the table above.
5. **User Confirmation 1:** Ask the user to confirm:
   - All personal data is backed up (unlocking wipes the device).
   - **OEM Unlocking** is enabled in `Settings > System > Developer options`.

## Phase 2: Host-Side Firmware & `kptools` Kernel Patching
1. Create `./workspace/backups` and `./workspace/tools`.
2. Fetch the matching Google Factory Image zip for `codename` + `build_id` from `https://developers.google.com/android/images` (or Google's OTA/factory CDN) into `./workspace/factory.zip`.
3. Extract the inner `image-*.zip` and extract `boot.img` into `./workspace/boot.img`.
4. Query the GitHub API (`https://api.github.com/repos/bmax121/KernelPatch/releases/latest`) to download the host OS binary (`kptools-linux`, `kptools-macos`, or `kptools-win.exe`) and `kpimg-android` into `./workspace/tools/`. Make `kptools` executable (`chmod +x`).
5. Generate a random 16-character alphanumeric `SUPERKEY` and save it to `./workspace/state.json`.
6. Patch `boot.img` completely on the host:
   ```bash
   cd ./workspace
   ./tools/kptools unpack boot.img
   mv kernel kernel-b
   ./tools/kptools -p --image kernel-b --skey "<SUPERKEY>" --kpimg ./tools/kpimg-android --out kernel
   ./tools/kptools repack boot.img
   ```
   Verify `./workspace/new-boot.img` exists and is non-empty.

## Phase 3: Bootloader Unlock & RAM-Only Root Boot (Confirmation 2)
1. Run `adb reboot bootloader` and poll `fastboot devices` until detected.
2. Run `fastboot flashing unlock`.
3. **User Confirmation 2:** Instruct the user:
   > *"Press **Volume Down** on your Pixel to select 'Unlock the bootloader', then press **Power** to confirm. Immediately hold **Volume Down** as the screen goes black to stay in Fastboot mode (if it boots into Android setup, power off and hold Volume Down + Power)."*
4. Poll `fastboot getvar unlocked` until `unlocked: yes`.
5. Boot the patched kernel into RAM without flashing disk partitions:
   ```bash
   fastboot boot ./workspace/new-boot.img
   ```
6. **User Confirmation 3 (Part A):** Instruct the user:
   > *"Skip through the minimal Android setup wizard, enable Developer Options (tap Build Number 7 times), turn on **USB Debugging**, and tap **Allow** on the prompt."*
7. Poll `adb devices` until status is `device`.

## Phase 4: `devinfo` Dump, Binary Patch & Write
1. Dump `devinfo` using temporary `su` over ADB:
   ```bash
   adb shell "su -c 'dd if=/dev/block/by-name/devinfo of=/sdcard/devinfo_stock.img'"
   adb pull /sdcard/devinfo_stock.img ./workspace/backups/devinfo_stock.img
   chmod 444 ./workspace/backups/devinfo_stock.img
   ```
   *(Fallback: If `su` requires SuperKey auth, push `kp` / `apd` to `/data/local/tmp/` and invoke via `<SUPERKEY>`).*
2. Run the verified Python binary patcher:
   ```bash
   python3 .agents/skills/pixel-felica-convert/scripts/patch_devinfo.py \
     --input ./workspace/backups/devinfo_stock.img \
     --output ./workspace/devinfo_jp.img \
     --old-sku <OLD_SKU> \
     --new-sku <JP_SKU>
   ```
3. Push and write the patched partition:
   ```bash
   adb push ./workspace/devinfo_jp.img /sdcard/devinfo_jp.img
   adb shell "su -c 'dd if=/sdcard/devinfo_jp.img of=/dev/block/by-name/devinfo && sync'"
   adb shell "rm -f /sdcard/devinfo_stock.img /sdcard/devinfo_jp.img"
   ```

## Phase 5: Stock Verification & Bootloader Relock (Confirmation 3)
1. Reboot back to bootloader: `adb reboot bootloader`.
2. Because `fastboot boot` only ran `new-boot.img` in RAM, the disk `boot` partition is already stock. (Optionally run `fastboot flash boot ./workspace/boot.img` to be 100% certain).
3. Run `fastboot flashing lock`.
4. **User Confirmation 3 (Part B):** Instruct the user:
   > *"Press **Volume Down** on your Pixel to select 'Lock the bootloader', then press **Power** to confirm."*
5. Wait for reboot and report completion (noting that FeliCa/Suica/Pasmo is now active and camera shutter sound is enforced by the Japanese SKU).
6. **Post-Conversion FeliCa Companion Apps Verification:**
   Once Android finishes initial setup and Play Store sync, the following 4 packages should install/update automatically on the Japanese SKU:
   - **Osaifu-Keitai** (`com.felicanetworks.mfm.main`)
   - **Mobile FeliCa Client** (`com.felicanetworks.mfc`)
   - **Osaifu-Keitai Setting Application** (`com.felicanetworks.mfs`)
   - **Google Play services for payments** (`com.google.android.gms.pay.sidecar`)

   If ADB is available, verify installed packages:
   ```bash
   adb shell pm list packages | grep -E "felicanetworks|pay\.sidecar"
   ```
   If any of these 4 apps are **not** automatically installed/added, inform the user and **suggest getting them from APKMirror** (`https://www.apkmirror.com/`) by package ID (`com.felicanetworks.mfm.main`, `com.felicanetworks.mfc`, `com.felicanetworks.mfs`, `com.google.android.gms.pay.sidecar`)—or install the user-supplied APKs via `adb install` if requested.
