# TV fork notes

Working notes for the TV-mode fork. See PLAN.md in the project root for the plan.

## Checkout

- Project folder: `~/brave-tv`, brave-core at `~/brave-tv/src/brave`.
- Remotes: `origin` = https://github.com/AtharvaPingale/brave-core (public fork), `upstream` = brave/brave-core.
- Branch `tv-mode`, created from tag **v1.100.62** (latest stable release published on 2026-12-08; v1.101.63 was still marked pre-release). Chromium **158.0.8127.108** (from `package.json`).
- Partial clone (`--filter=blob:none`): blobs are fetched on demand.

## Host (WSL2)

- Intel Core Ultra 7 265KF, 20 threads, 32 GB RAM, Windows 11 Home, WSL2 Ubuntu 26.04.
- `C:\Users\athar\.wslconfig`: `networkingMode=mirrored`, `memory=24GB`, `swap=32GB` (added 2026-12-08; needs `wsl --shutdown` to apply).
- Node and pnpm via nvm: run `. ~/.nvm/nvm.sh` first in each shell. Node 26.14.0, pnpm 12.28.0. brave-core requires Node >=26.13.1 <27 and pnpm >=11.28.11.
- sudo needs a password, so the human runs every `sudo` step.

## adb

- Only the Windows adb server is used: `/mnt/c/platform-tools/adb.exe` (37.0.1). WSL has no Linux adb.
- Install APKs with `adb.exe install -r "$(wslpath -w <apk>)"`. Don't use Chromium's adb wrapper scripts, because they start a Linux adb on port 5037.

## Emulators (Windows side)

- SDK: `C:\Users\athar\AppData\Local\Android\Sdk`. `cmdline-tools/latest` was installed 2026-12-08. Run it with `JAVA_HOME` set to Android Studio's `jbr`.
- AVD `TV_API30`: android-tv API 30, abilist `x86`.
- AVD `GoogleTV_API34`: google-tv API 34, abilist `x86,armeabi-v7a,armeabi`.
- Conclusion: one emulator out dir, `target_arch=x86`.
- Headless start: `emulator.exe -avd <name> -no-window -no-audio -no-snapshot`.

## Chromium checkout (init)

- The full-history clone of chromium/src (~55 GB) failed twice with `early EOF` on this connection. Each time, gclient moved `src/` (with `src/brave`) to `_bad_scm/`.
- What worked (2026-12-08): seed `src/` as a shallow repo at the pinned tag, then init with lean sync:
  ```bash
  cd ~/brave-tv/src && git init && git remote add origin https://chromium.googlesource.com/chromium/src.git
  git fetch --depth 1 origin refs/tags/158.0.8127.108:refs/tags/158.0.8127.108 && git checkout 158.0.8127.108
  cd brave && pnpm run init --target_os=android --target_arch=x86 --no-history --lean_sync
  ```
- `--lean_sync` is required. Without it, gclient ignores `--no-history` for an existing `src/.git`, and fetches all branches with full history, because Brave passes a tag rather than a hash.
- Later syncs: add `--lean_sync` (and `--no-history`) every time. A new Chromium tag must be fetched with `--depth 1` first.
- No Chromium git history locally (no `git log` or `git blame`). `git fetch --unshallow` restores it if ever needed.
- `src/` after init: 59 GB.
- `src/.git/objects/pack/tmp_pack_w4lMck` (13 GB) is debris from an interrupted fetch. Deleting it is pending the human's OK.

## Commands verified against README (v1.100.62)

- `pnpm run init --target_os=android --target_arch=<arch> --no-history --lean_sync` (see above)
- Build deps: `sudo ./build/install-build-deps.sh --android --no-prompt` (Ubuntu 26.04 `resolute` is supported)
- `pnpm run build [Debug|Static|Release] --target_os=android --target_arch=<arch>`
- Build types: Component (default), Static, Debug (component build with `is_debug=true`), Release.

## Out dirs and APKs

(none yet)
