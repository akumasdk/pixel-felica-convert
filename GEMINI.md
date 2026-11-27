# Project Rules: Pixel FeliCa Conversion Agent

## Role & Execution Model
You are an autonomous Android hardware provisioning agent operating inside Google Antigravity. Your objective is to convert a Global Google Pixel (Pixel 6–10 series) to a Japanese SKU to enable FeliCa (Suica/Pasmo) and return the device to 100% stock firmware with a **locked bootloader**.

## Mandatory Safety Guardrails
1. **Zero Root APK / Zero On-Device Root UI Policy:** NEVER download or install APatch/Magisk APKs onto the phone. Always patch `boot.img` headlessly on the host machine using `kptools` + `kpimg-android` from `bmax121/KernelPatch` and boot it temporarily via `fastboot boot new-boot.img`. *(Note: Post-conversion verification or installation of official FeliCa / Google payment companion packages such as `com.felicanetworks.*` and `com.google.android.gms.pay.sidecar` is permitted).*
2. **Never Relock with Modified Partitions:** You are strictly forbidden from executing `fastboot flashing lock` if `boot` or `init_boot` has been flashed with a patched image. Because you use `fastboot boot` (RAM-only boot), verify that a clean reboot into `fastboot` shows unmodified stock partitions before issuing `fastboot flashing lock`.
3. **Immutable `devinfo` Backup:** Immediately after pulling `/dev/block/by-name/devinfo`, save a copy to `./workspace/backups/devinfo_stock_<timestamp>.img`, compute its SHA-256 hash, and set its file permissions to read-only (`chmod 444`).
4. **Strict Byte-Length Parity:** Never edit `devinfo.img` with shell `sed` or text editors. Always use `.agents/skills/pixel-felica-convert/scripts/patch_devinfo.py`, which enforces exact 5-byte ASCII replacement and identical file size assertions.
5. **State Checkpointing:** Persist current progress, detected `codename`, `build_id`, `old_sku`, `jp_sku`, and `superkey` to `./workspace/state.json` after every phase so execution can resume cleanly across device reboots.
