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
- Start with host GPU and GLES3: `emulator.exe -avd <name> -no-audio -no-snapshot -gpu host -feature GLESDynamicVersion`. Add `-no-window` for headless.
- **Required.** With the default GPU mode, the emulators report GLES 2.0 (`ro.opengles.version=131072`). Chromium 158 needs GLES3, so the GPU process fails ("GLES3 is unsupported") and the browser aborts with `FATAL ... GPU process isn't usable`. With the flags above, they report GLES 3.1 on the host's RTX 5070 Ti.
- Google TV (API 34) shows its own "Set up Google TV" system prompt over apps. Dismiss it with Down then Select (Cancel). Its `dumpsys` line is `topResumedActivity`, not `mResumedActivity`.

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

- Package ID (Debug builds): `com.brave.browser_default`.
- Debug `x86`: `src/out/android_Debug_x86`, APK `apks/BraveMonox86.apk` (738 MB). First full build took 1 h 44 min on 2026-12-09.
  `pnpm run build Debug --target_os=android --target_arch=x86 --target_android_output_format=apk --gn symbol_level:1 --ninja j:10` (with `JAVA_OPTS="-Xmx10G -Xms1G"`).
  Peak memory: about 20 GB RAM plus 11 GB swap with `-j 10`.
- Debug `arm`: `src/out/android_Debug_arm`, APK `apks/BraveMonoarm.apk` (548 MB). Same command with `--target_arch=arm`. Built 2026-12-09 (35 min, reusing an interrupted attempt).
- Debug `arm64`: `src/out/android_Debug_arm64`, APK `apks/BraveMonoarm64.apk` (782 MB). Same command with `--target_arch=arm64`. Built 2026-12-09 in 1 h 44 min. Serves the phone and 64-bit Fire TVs.
- Disk after the three Debug out dirs: 274 GB used, 682 GB free.
- Unit tests: suite `brave_junit_tests` (Robolectric, `brave/android/junit/BUILD.gn`), binary `out/<dir>/bin/run_brave_junit_tests`. Run with `pnpm run test brave_junit_tests Debug --target_os=android --target_arch=x86` (see `brave/docs/running_test_suites.md`; `--filter=...` selects tests). Verified 2026-12-09: builds and passes all 1167 tests on stock v1.100.62 (about 15 min including the build).
- After a build, Android static analysis (lint and others) keeps running in the background. Wait for it with `python3 build/android/fast_local_dev_server.py --wait-for-idle` before starting another build.
- **Always `export TMPDIR=~/brave-tv/tmp` before building.** `/tmp` is a 12 GB RAM tmpfs, and siso's logs filled it, killing the first `arm` build (2026-12-09).
- Extra GN args: `--gn key:value`. Ninja options: `--ninja key:value`.

## Phase 0 check results

- 2026-12-09: the stock Debug `x86` build installs, launches and loads en.wikipedia.org on both `TV_API30` and `GoogleTV_API34`.
- Brave's first-run screen (`WelcomeOnboardingActivity`) can't be operated with the D-pad (nothing takes focus). For now, scripts tap "Maybe later" at (275, 952) on 1080p. Phase 2 skips onboarding in TV mode.

## Decisions

- 2026-12-09: no Fire TV available. The human chose to start Phase 1. Phase 0 stays open until the Fire TV check (adb setup, abilist, install, launch, load a page) passes.
- 2026-12-09 service decisions: component updater **kept** (Shields filter lists), Safe Browsing proxy **kept**, default search engine **DuckDuckGo** (not Brave Search), search suggestions kept (they come from DuckDuckGo).

## Phase 1: rebrand (2026-12-09)

- App ID `org.couchside.browser` (debug `org.couchside.browser_default`): one constant in `build/commands/lib/buildArgs.ts`. Chosen by Claude; the human can change it.
- App name `Couchside` (debug `Couchside - Debug`), chosen by the human (replaced the earlier pick "Tenfoot"), plus placeholder icons: generated by `tv/branding/make_placeholders.py` into `tv/branding/android/res_tvfork{,_default}{,_base}`. `build/commands/lib/branding.js` copies these instead of `app/theme/brave/android/res_brave*`.
- Chromium's `res_base/drawable/ic_launcher.xml` draws `layered_app_icon` over a **white** background, so the foreground PNG must be opaque.
- Merged manifest check (x86): every `android:authorities` value and custom permission used the old placeholder ID (re-verified on device after the rename: installs and runs as `org.couchside.browser_default`). The only remaining `com.brave` names are two Java class names (Playlist), which stay because Java packages aren't renamed.
- Installs next to stock `com.brave.browser_default` on the TV emulator.
- Still Brave-branded: the first-run screens (Brave logo, "Help Brave Search grow") use Brave's own onboarding art, not the branding sets. The Web Discovery screen is skipped when Web Discovery is managed by policy (`WelcomeOnboardingActivity`). User-facing strings: see `tv/docs/brave-strings.md` (1272 strings; `app/brave_strings.grd` has 640 of them).

## Phase 1: services via policy (2026-12-09)

- Mechanism: Brave's own policy providers (`components/brave_policy/brave_{browser,profile}_policy_provider.cc`) now always add the fixed list in `tv/policy/tv_policies.cc`. That's brave-core code, not a patch. The policies use `POLICY_SOURCE_BRAVE` like Brave Origin, which keeps Chromium's "managed by your organization" UI hidden. Brave's Android UI hides a feature when its pref is managed (for example `BraveRewardsPolicy.isDisabledByPolicy`).
- Profile-level: BraveRewardsDisabled, BraveWalletDisabled, BraveVPNDisabled, BraveAIChatEnabled=false, BraveNewsDisabled, BraveTalkDisabled, BraveWebDiscoveryEnabled=false.
- Browser-level (local state): BraveP3AEnabled=false, BraveStatsPingEnabled=false, MetricsReportingEnabled=false, ChromeVariations=2.
- Verified on the TV emulator (fresh data): `brave://policy` lists the 7 profile policies (source Brave, status OK). Browser-level ones aren't listed there on Android, because the page shows the profile's policy service. They do apply: onboarding skips the Web Discovery and analytics steps (`WelcomeOnboardingActivity` checks `isManagedPreference(P3A_ENABLED)`), and the toolbar's Rewards button is gone.
- Brave's provider unit tests (`EmptyPolicyBundle`) now expect exactly the TV policies. New tests: `tv/policy/tv_policies_unittest.cc` (in `brave_components_unittests`). Not run yet: C++ unit tests need a test APK on a device.
- Not covered by any policy: update checks, sponsored images, referrals. See the sections below.

## Phase 1: default search engine (2026-12-09)

- DuckDuckGo is the default for normal and private tabs. `GetDefaultEngine()` (`chromium_src/components/regional_capabilities/regional_capabilities_utils.cc`) returns the DuckDuckGo variant from the country's list (`_DE` for Germany, `_AU_NZ_IE` for AU/NZ/IE). Private tabs use `GetFallbackSearch()` instead of the hard-coded Brave Search engine (`browser/search_engines/search_engine_provider_util.cc`).
- KR's engine list has no DuckDuckGo, so it keeps Brave's default (Naver).
- Verified on the TV emulator (fresh data): an address-bar search goes to `duckduckgo.com/?q=...&t=brave`.
- `t=brave` (Brave's DuckDuckGo partner code) removed at the human's request: `t=brave`, `t=bravened` and `t=braveed` dropped from the DuckDuckGo URLs in `components/search_engines/brave_prepopulated_engines.cc`, and `kBraveCurrentDataVersion` bumped 35 -> 36 so existing profiles pick up the new URLs. Verified on the TV emulator: a search goes to `duckduckgo.com/?q=tenfoot+test&ia=web`.
- Brave tests that assume Brave Search as default: `brave_template_url_prepopulate_data_unittest.cc` (updated). Not yet checked: `browser/search_engines/search_engine_provider_service_browsertest.cc` (desktop browser tests).

## Phase 1: Sync off (2026-12-09)

- Profile policy `SyncDisabled=true` in `tv/policy/tv_policies.cc`. Chromium lists it as `future_on: android`, so `ConfigurationPolicyHandlerList` drops it on stable and beta channels unless it's named in `EnableExperimentalPolicies`; the fixed policies set that too. Debug builds (development channel) allow future policies anyway.
- Settings: `BraveMainPreferencesBase` removes the Sync row (and its settings-search entry) when `SyncService.isSyncDisabledByEnterprisePolicy()` is true or there is no SyncService (`--disable-sync`). This is Brave's own code, the same pattern as the Wallet/VPN/News policy checks, so it isn't in `tv-patches.md`.
- Verified on the TV emulator: `brave://sync-internals` shows Transport State "Disabled", Disable Reasons "Enterprise policy, Not signed in". Settings has no Sync row.
- Not verified on a stable-channel build (needs a Release build). Covered by the unit test `TvPoliciesTest.SyncDisabledIsAllowedAsExperimental`.

## Phase 1: sponsored images and referrals (2026-12-09)

- Referral pings (`BraveReferralsService`: promo init, finalization checks, Android conversion) all return early when `kStatsReportingEnabled` is false. The `BraveStatsPingEnabled=false` policy already sets that, so no change.
- Sponsored new-tab images: the component is only registered after the ads service starts (never, since `CanStartBatAdsService` needs Rewards supported) or when the user turns the sponsored pref on (the Android toggle is already hidden when Rewards is disabled by policy). For defense in depth, `ViewCounterService::CanShowNewTabTakeoverWallpaper()` now returns false when Rewards isn't supported (policy or feature), so the component isn't registered and nothing is shown. Brave's own code; not in `tv-patches.md`. Unit test: `ViewCounterServiceTest.CannotShowSponsoredContentIfRewardsIsDisabledByPolicy`.
- Unit tests compiled (single-file builds with `autoninja ... file.cc^`, needs `PYTHONPATH=brave/script` and `brave/vendor/depot_tools` on PATH) but not run: running C++ unit tests needs the test APK on a device.
- Verified on the TV emulator: app starts, no "NTP Sponsored Images" registration in logcat, no crash.

## Phase 1: update checks (2026-12-09)

- Chromium's Omaha client (`chrome/browser/omaha/android`) never runs: `OmahaBase.run()` returns when there is no `RequestGenerator`, which only Google's Chrome builds provide through `ServiceLoader`. No change needed.
- Brave's Play in-app update (`BraveActivity.checkAppUpdate()` and the `onResume` install-status check) is turned off with `IN_APP_UPDATES_ENABLED = false`. The app is sideloaded, so there are no auto-updates (PLAN: README must say how to get new versions). Brave's own code; not in `tv-patches.md`.
- Component updater stays on (human decision): it's how Shields lists update.
- Verified on the TV emulator: app starts, no Play Core app update calls in logcat.

## Phase 1: network check (2026-12-09)

- Method: fresh profile (`pm clear`), debug command line `--log-net-log=/data/data/<pkg>/cache/netlog.json` (needs `am set-debug-app --persistent <pkg>`), through first run, open example.com and one search, then idle 5 minutes. Hosts are pulled from `URL_REQUEST_START_JOB` urls. Only Chromium's network stack is covered: Java code that opens its own connections isn't in the net log.
- First run found `variations.brave.com/seed`. The `ChromeVariations=2` policy only stops field trials from being applied, not the fetch. Brave's `AppendBraveCommandLineOptions` (`components/variations/command_line_utils.cc`) adds `--variations-server-url`, which turns fetching on in non-Google builds. It now adds nothing unless `--variations-pr` is set. Brave's own code; not in `tv-patches.md`. Unit test updated.
- Result after the change (x86 debug, TV emulator), hosts other than the visited pages:
  - `go-updater.brave.com/extensions`: component updater (kept, human decision).
  - `www.googleapis.com/certificateprovisioning/...`: Chromium's MediaDrm origin-ID pre-provisioning at startup (`media::kMediaDrmPreprovisioningAtStartup`). Google, not Brave. Human decision (2026-12-10): provision on first protected playback instead. `BraveMainDelegate::AppendCommandLineOptions()` (Android only) appends `MediaDrmPreprovisioningAtStartup` to `--disable-features`, keeping any existing value. Done in Brave code to avoid patching `media_switches.cc`. Re-checked: no `googleapis.com` request in a fresh-profile run of more than 5 minutes. Not verified: that DRM playback still provisions on demand.
- Not seen: Safe Browsing proxy (no lookups were needed), P3A, stats, referrals, Rewards, News, Sync, variations.


## Phase 1: phone check (2026-12-10)

- Device: Samsung Galaxy S24 Ultra (SM-S928U1), Android 17, `arm64-v8a`. Installed `out/android_Debug_arm64/apks/BraveMonoarm64.apk` with `adb install --user 0` (the phone has a second user profile, and plain `pm list packages` fails without `--user 0`). It installs next to the user's own `com.brave.browser`.
- Phone layout (bottom toolbar), no TV mode (expected before Phase 2).
- Search from the address bar: `duckduckgo.com/?q=couchside+test&ia=web` (no `t=brave`).
- Settings rows: Shields & privacy, Search engines, Homepage, Home screen widget, Privacy Report, Notifications, Site settings, Downloads, Brave Origin, Default browser, Tabs and tab groups, Media, Appearance, New Tab Page, Accessibility, Languages, Autofill and passwords, Rate Brave, Developer options, About Brave. No Sync, Rewards, Wallet, VPN, Leo or News.
- Still visible: "Brave Origin" (Brave's paid subscription) and "Rate Brave" (Play Store link). Strings still say "Brave".
- Name check: a search for "couchside" shows getcouchside.com, an existing IPTV player app for TVs.

## Phase 1: Brave Origin and Rate Brave removed (2026-12-10, human decision)

- Brave Origin (Brave's paid subscription): `brave_origin::features::kBraveOrigin` defaults to disabled (`components/brave_origin/features.cc`). This hides the Settings row and turns off the other Origin entry points (subscription checks, deep links, renderer subscription observer). The fork's fixed policies don't depend on it: the policy providers add them whether or not Origin is purchased.
- Rate Brave: `RateUtils.shouldShowRateDialog()` always returns false, so the automatic prompt never shows. `BraveMainPreferencesBase` removes the "Rate Brave" row and its now-empty "Support" header. It was already left out of settings search.
- Brave's own code; not in `tv-patches.md`.
- Verified on the TV emulator and the phone (arm64): Settings has no Brave Origin or Rate Brave row.

## Phase 1: strings and onboarding logo (2026-12-10, human: "complete all open items")

- Strings: grit's `MessageNode.Translate` runs every message (English and `.xtb` translations, Android XML and `.pak`) through `tv/branding/rebrand_strings.py`. Product "Brave" becomes `APP_NAME` ("Couchside"), "Brave Shields"/"Brave shields" becomes "Shields". Kept: Brave's services (Search, Rewards, Sync, ...), company and legal names, "Brave servers/services", and "Brave" as the receiver of sent data ("sends ... to Brave"). The English before/after list is `tv/docs/brave-strings.md`. Recorded as `tv-patches.md` #2.
- To rebuild strings after changing the rules: `touch src/tools/grit/grit.py` (changes no content; every grit action depends on it). Ninja doesn't see Brave's grit overrides.
- Test: `python3 brave/tv/branding/rebrand_strings_test.py`.
- Onboarding logo: `tv/branding/android/res_onboarding/drawable/tv_splash.xml` (animated, group `brave_logo`) and `tv_brand.xml`, added to `//brave/browser/first_run/android:java_resources`. `ic_brave_splash_animated.xml` points at `tv_splash`; `ic_brave_brand.xml` is a layer-list over `tv_brand`. Placeholders only, no wordmark; final artwork is the human's.
- Verified on the TV emulator: onboarding shows the placeholder logo; Settings shows "Shields & privacy", "Shields global defaults", "About Couchside", no "Brave".
