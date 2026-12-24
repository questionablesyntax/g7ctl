# Changelog

Notable changes to this project. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [semantic versioning](https://semver.org/).

## [Unreleased]

## [0.4.4] - 2026-12-24

### Fixed

- A real apt install of the `.deb` (Mint, both 21.x and 22.x) could
  install cleanly and then crash `g7ctlc` on launch, two different ways:
  - `python3-pyqt6`/`python3-pyqt6.qtsvg` were only a `Recommends`, not a
    hard `Depends`, even though this package ships `g7ctlc`
    unconditionally -- an install path that skips Recommends (Mint's
    GDebi/Software Manager, a bare `dpkg -i`) left Qt missing entirely:
    `ModuleNotFoundError: No module named 'PyQt6'`.
  - `g7ctlc`'s theme wiring (`g7ctlc/theme_runtime.py`) called
    `QStyleHints.colorScheme()` unconditionally, which doesn't exist
    before Qt 6.5 -- Mint 21.x/Ubuntu 22.04's apt-packaged PyQt6 is
    older than that. Raising `gui`'s floor to `PyQt6>=6.7` for the
    October redesign (decision D5) papered over this in pip/Nix/Arch
    installs (all get a new enough PyQt6) without fixing it for apt,
    where nothing in any currently-shipping Ubuntu/Mint LTS reaches 6.7.
  Fixed both: `debian/control` now hard-`Depends` on PyQt6/qtsvg, and
  the floor (`pyproject.toml`) is back to `>=6.4` with the two
  version-gated calls (`QStyleHints.colorScheme()`,
  `QFont.setFeature` for tabular figures) `getattr`-guarded to degrade
  (dark-only theme, non-tabular digits) instead of crashing on an older
  binding. Reported by a real deb tester on Mint, 2026-12-24.

## [0.4.3] - 2026-12-21

### Added

- **Debian/Ubuntu packaging** (`debian/`), targeting Ubuntu 24.04+ /
  Debian 12+ / Mint 22.x+ -- one `g7ctl` package (CLI + GUI together,
  matching the single wheel this project already builds, not the Arch
  PKGBUILD's three-way split). Installs the udev rule and desktop
  entry/icon automatically, same as the Arch package. Older bases (Mint
  21.x included) ship a `setuptools` too old to build this project's
  `pyproject.toml` at all -- not supported for the `.deb` specifically,
  unaffected for the existing pip/venv install path. See README.md
  "Install" for the new section.
- CI (`deb-package.yml`): builds, lints, and genuinely `apt install`s
  the package on a clean `ubuntu:24.04` container on every push -- the
  real gate is the install succeeding, not just the build.

### Changed

- `pyproject.toml`'s `license` field switched from the newer SPDX-string
  form back to the older `{file = "LICENSE"}` dict form, and the
  `setuptools` build floor dropped from `>=77` to `>=61` -- the string
  form and `license-files` both need `>=77`, which no current Ubuntu LTS
  ships, and Debian-style packaging builds against the distro's own
  `setuptools`, not whatever this floor asks for. No change for a normal
  `pip install`, which always builds with real isolation regardless.

### Fixed

- **A confirmed GameSir G8 Plus (PID `0x1014`) is now rejected outright
  instead of being mistaken for a G7 Pro.** It shares this project's VID
  and happens to present the same interface shape `find_hid_device()`
  looks for mid-handshake, so the previously fully-permissive scan would
  claim it and write a G7 Pro vendor command onto what is, on this
  device, the XInput rumble-motor endpoint -- a vibration lockup that only
  a power cycle clears. Anyone with both a G7 Pro and a G8 Plus plugged
  in at once was at risk of this. It's just a different GameSir product,
  not a Nexus-controlled G7 Pro variant.

## [0.4.2] - 2026-11-02

### Changed

- **Export and Import in the desktop app no longer carry the Shift layer.** All
  four profiles share one Shift layer, so a snapshot of a single profile used to
  rewrite it for every profile when imported and synced. Exports now leave it
  out, and importing keeps the Shift layer the controller has. A snapshot saved
  by an older version that contains one still imports, with that part ignored.
  The Shift layer has its own **Export Shared Profile… / Import Shared Profile…**
  in the Snapshots menu. Whole-state files remain `g7ctl read-state --save` and
  `g7ctl write-state`. Thanks to @w33tti for finding this and for the design in
  PR #2, which this follows.

### Fixed

- **A page's Write button could stay greyed out with changes still pending.**
  Edit two pages, write one, and the other page's Write button came back
  disabled; cancelling the review screen left every page that way. They now
  re-enable as soon as the write or review ends. Reported on Reddit by
  GenderGambler.

- **Motion Output set to Right Stick produced no output.** Gyro motion kept
  landing on the Left stick's axes at full range instead, whatever Output was
  set to. The register write itself was correct; writing it now also repairs
  three undocumented bytes the firmware needs alongside it, matching what
  GameSir Nexus's own write does. Reported on Reddit by GenderGambler.
  **If a controller already has Output set to the broken value, re-apply it
  once:** in the desktop app, set Output to a different value and Write,
  then set it back and Write again -- the app only writes a setting that
  changed since its last confirmed read, so Output has to actually change
  to trigger the repair. `g7ctl motion-set` from the CLI always writes,
  with no re-apply needed.

- **The desktop app's editing profile selector didn't match the controller's
  active profile on connect.** Launching with the controller already on a
  profile other than 1 left the editor on Profile 1 until changed by hand,
  so Sync Now could write to the wrong profile. It now seeds from the active
  profile the first time a connection reports one, matching Nexus.

## [0.4.1] - 2026-10-29

### Fixed

- The desktop app failed to start on Python 3.9 (an import-time `TypeError` on
  the Buttons page). 3.9 is still the declared minimum, so it works there again.

## [0.4.0] - 2026-10-29

### Added

- **A redesigned desktop app (`g7ctlc`).** Pages down the left (Buttons,
  Sticks, Triggers, Motion, Vibration, Profile settings, plus the shared Shift
  layer and Dock), light and dark themes that follow the system setting,
  bundled fonts, keyboard navigation and accessible names throughout, and tray
  icon states that are told apart by shape, not colour alone.
- **The Buttons page is a drawing of the controller.** Click, or Tab to and
  press Enter on, any control to change its binding. Every one of the 21
  controls has a callout around the edge showing its current binding, with
  remapped ones highlighted.
- **Edits are drafts until written.** Each page has its own Write and Discard
  buttons and per-field Revert, "Write all changes" writes every edited page at
  once, and every write is read back from the controller and verified. A review
  screen appears only when something needs a look: a setting that changed on the
  controller since the last read, or a large batch on one page.
- **Importing a saved state says where it came from**, and is marked as not read
  from the controller until you read or write it.
- **`g7ctl snapshot` and `g7ctl diff`** save the controller's raw configuration
  to a file and compare two saved files, for checking exactly which bytes a
  change touched.

### Changed

- The GUI now needs PyQt6 6.7 or newer (`pip install "g7ctl[gui]"`).
- `g7ctl write-state` now reads the controller's current settings first and
  writes only what differs, as the GUI's Sync Now already did. It used to push
  every setting in the file (about 140 writes), which was slow and, on one wired
  controller, dropped the USB connection partway through and left the profile
  half written. If the current settings can't be read it stops without writing.
- `PROTOCOL.md`: the Xbox/Guide button is bindable (its record is the slot the
  button table leaves blank), and any other button can be made to send Guide
  with the `native_home` keycode. Both were confirmed on hardware.

### Fixed

- Sync Now no longer falls back to a blind full write when it cannot read the
  controller's current settings first; it stops without writing anything.
- A hand-edited state file that omits a key is no longer treated as an
  instruction to clear that setting.
- A large sync, a profile import, or `g7ctl write-state` of a profile that
  differs in many settings could drop the controller's USB connection partway
  through (`Errno 5`) and leave the profile partly written. The controller
  cannot take more than about 25 writes in a session without a read in between,
  so writes now slip in a small read every 15; a 124-setting change that failed
  every time now completes.

## [0.3.3] - 2026-09-17

### Changed

- **`udev/61-g7ctl.rules` grants access by GameSir's USB vendor ID
  (`3537`) instead of a per-PID whitelist.** The whitelist form silently
  reintroduced the exact problem the detection redesign (0.3.0) removed
  from the code: a brand-new G7-family variant would be recognized fine
  by `pyg7` and still denied raw USB access until someone found its PID
  and hand-added a udev line. Confirmed live over a dongle connection on
  existing hardware before landing.

### Fixed

A full review pass across the whole codebase turned up 20 real bugs,
each independently verified against source and fixed with a regression
test proving it fails against the old code and passes against the fix.

- **Importing a current Profile 2-4 export silently destroyed its real
  Shift bindings.** The importer's own "was this poisoned by a
  pre-0.1.4 bug" check stopped being able to tell current exports apart
  from genuinely poisoned ones the moment the underlying read was fixed
  (0.1.5) -- every Profile 2-4 export/import round trip since has had
  its real Shift bindings silently wiped on load. Fixed using each
  file's own save timestamp against the real fix's commit time, instead
  of a check that could no longer distinguish the two cases.
- **Selecting "(Default)" on a button binding updated the screen but
  never reached the device** -- the reset was never scheduled as a real
  write, so Sync reported success while the old binding stayed live on
  the controller.
- **Editing the left stick could silently remap the right stick's output
  mode** to match the left one, from an edit that never touched the
  right stick at all.
- **Motion's activate-button and directional-button clears had the same
  problem** -- clearing either one in the GUI updated the screen but
  scheduled no write, leaving the old binding active on the controller.
- **A batch script's `enter-vendor`/`diag` lines, or a device disconnect
  mid-batch, could silently do the wrong thing under `--continue-on-error`**
  -- a real USB disconnect was treated as an ordinary recoverable error
  and the next line ran against a session that was already gone; a
  malformed quoted line could crash the whole batch (or the interactive
  session outright) instead of being reported and skipped; `diag`
  validated clean in `--dry-run` but crashed when actually run.
- **Interactive batch mode (`g7ctl batch`) could lose the session while
  waiting on you to type the next command** -- nothing kept it alive
  during that pause, and the firmware drops an unheartbeated session
  within seconds.
- **Quitting the GUI while a Sync was in flight could interrupt a
  partial write to persistent device config.** Quit now asks first if a
  sync is genuinely in progress.
- **A failed USB claim could leave the kernel driver detached**,
  stranding the controller off `xpad`/`usbhid` until a manual replug.
- **Restoring a named curve preset from a device-read snapshot silently
  reverted it to Custom.** Applying a named preset already writes its
  real shape in one go; a stale follow-up points-write was overwriting
  that with Custom's index right after.
- **Switching between two named curve presets left the graph showing
  the previous preset's shape** instead of the one actually selected.
- **"Read from Device" could leave an unsynced Dock Settings edit in
  place and mark it as confirmed**, even though the explicit intent of
  that button is to discard local edits and show the controller's real
  state.
- **The Report Rate selector wasn't locked during an unconfirmed reading
  or an in-flight Sync/Read**, the one control on the main screen that
  had escaped that protection.
- **Toggling one checkbox or slider could silently round a different,
  untouched control's exact off-scale value** (Dock LED Brightness,
  Vibration levels) to its nearest coarse display stop.
- **A malformed or hand-edited state file with the wrong top-level JSON
  shape crashed with a raw Python error** instead of a clear message.
- **`stick-set`/`dpad`/similar CLI flags silently accepted a typo'd
  boolean or trajectory value** ("flase", "onn", "rew") as if it were
  false/circle, instead of rejecting it.
- **Deadline and backoff timers throughout the connection/read/write
  path used the adjustable wall clock**, so a clock correction (NTP, a
  manual change) could cause a premature timeout or an over-long wait.
- **The `-git` (VCS) Arch package never declared its test dependencies**,
  so a clean build environment could fail to even run the test suite, or
  silently skip most of it.
- **A test suite helper leaked an open log-file handle on every run.**

Additionally, while fixing the stick output-mode bug above: a brand-new
("New State") configuration defaulted both sticks' output mode to
"Left Stick" -- a real device's actual factory default is unconfigured
for both. Now matches hardware.

## [0.3.2] - 2026-09-02

### Maintenance

- **Repo restructure and maintenance.** General repository housekeeping:
  git history cleaned up, stale local build artifacts reviewed, `.gitignore`
  tightened. No functional changes to `pyg7`/`g7ctl`/`g7ctlc`.

### Fixed

- **The GUI could re-enumerate the controller extra times after a live
  profile switch to one that needs the keyboard/mouse (HID) interface,**
  occasionally with a visible disconnect in between. Root-caused live,
  reproduced in isolation: the connect sequence's full warmup (24
  heartbeats, ~6s, zero reads) before its first real read is itself what
  destabilizes the connection specifically in that window -- a read
  attempted after a couple heartbeats of warmup succeeds instantly in the
  same scenario the full warmup doesn't. `_establish()` now tries a short
  warmup and a single quick read first, falling back to the original full
  warmup (still needed for a genuinely fresh, cold connection) only if
  that doesn't land. `VendorSession.probe_controller_live()` also gained
  its own short retry against the specific transient USB error this
  window produces, rather than giving up and paying for a full
  teardown-and-backoff cycle on the first hit. Confirmed live afterward
  across four back-to-back profile-switch cycles: zero extra
  re-enumerations, versus one on nearly every cycle beforehand.

- **A stuck-disabled Sync/Read UI after clicking Release Device right
  after Sync Now.** A job queued in the up-to-250ms window before pause()
  landed used to be silently dropped -- the watcher tore the session down
  without ever checking the queue, so `sync_finished`/`read_finished`
  never fired and the buttons stayed disabled until an app restart. Any
  queued job is now drained against the still-live session before pause
  takes effect.

- **An edit made while a Sync/Read was in flight could be silently
  discarded, or corrupt the state being written underneath it.** Nothing
  disabled tab content during a job in flight -- only the action buttons
  around it -- so a landing read could overwrite an edit made after it
  started, and the GUI thread could keep mutating the same state dict the
  watcher thread was iterating on the sync path. Every settings tab is
  now locked for the duration of an in-flight job, the same mechanism
  already used to show "not yet confirmed" state. The tray icon's own
  Release Device action, and Import/Export, had no such guard at all and
  could bypass it entirely -- both now gated the same way every other
  control already was.

- **Two real data-corruption bugs.** Right Trigger's curve and several of
  its long-form Deadzone/Anti-Deadzone writes could cross a byte-address
  page boundary a core comment claimed couldn't happen, silently dropping
  the tail of the write on real hardware. Separately, declaring only one
  of Trigger Force/Sync in a write could silently clobber the other back
  to "off" instead of preserving the device's current value. Both are
  reachable from a normal Sync to Device, not just constructed inputs.

- **A curve preset dropdown could save an unconfigured, all-zero curve
  instead of the shape actually shown on screen.** Switching a Sticks/
  Triggers curve preset to "custom" emitted the save signal one step
  before the widget's placeholder values were replaced with the preset's
  real shape, so Sync to Device or Export could push a curve that never
  matched what was on screen.

- **`sticks.py`'s Deadzone Initial/Max writes were one byte too long** in
  their long-form suffix, violating the same length invariant
  `triggers.py` already asserts and `motion.py` already documents --
  fixed, and the missing assertion added so a future regression here
  fails loudly instead of writing a malformed payload.

- **`g7ctl enter-vendor` exited 0 on a handshake failure that doesn't
  raise an exception**, letting a chained script (`enter-vendor &&
  next-step`) proceed as if the handshake had succeeded.

- **Left/Right Trigger Force and Sync went completely unvalidated** in
  `validate_state()` -- a hand-edited or scripted state dict with, e.g.,
  `"left_trigger_force": "off"` (a natural mistake, since this same
  library's own string-token form legitimately uses "on"/"off" elsewhere)
  wrote the opposite of what was declared, with no error anywhere in the
  pipeline. The same int-valued trigger-flags path in `pyg7.vibration`
  also accepted any value 0-255 with no range check, though only bits 0-1
  are documented/confirmed.

- **The routing added for the page-crossing fix above broke the Triggers
  "custom" curve preset specifically** -- its hardware-confirmed wire
  format deliberately doesn't count its own trailing byte in the LEN
  field, which the generic page-splitting path got wrong for every
  "set curve to custom" call. Fixed by sending "custom"'s exact captured
  bytes directly, bypassing the generic path for this one preset.

- **Dock LED Brightness fell back to 100% for any value outside the
  five GUI presets** (a value set via CLI or an older export, for
  example) instead of the nearest stop -- and editing anything else on
  the Settings tab would then silently write that wrong 100% back to the
  device. Now picks the nearest preset for display, matching how
  Vibration already handles the same kind of off-scale value.

- **Refocusing the app faster than the watcher's own poll cadence after
  an auto-release could permanently strand the controller released**,
  with nothing left to trigger a reconnect on any later focus change.

- **A `USBError` raised by `settle()`/the liveness probe during connect
  could leak a claimed session** with the interface never released,
  turning a transient bus blip into a stuck "device busy" state until a
  replug or restart.

- A widened shutdown thread-join timeout (2s to 10s, with a logged
  warning if it's still not enough) gives an in-flight sync a fair chance
  to finish before the process tears down along with its open USB
  session.

Found across two independent bug-hunt review passes plus tonight's live
hardware debugging session; every fix above shipped with a regression
test confirmed to fail against the prior code and pass against the fix.
545/545 passing, ruff clean.

## [0.3.1] - 2026-09-02

### Added

- **Active-debugging infrastructure**, closing a real gap: real debug
  instrumentation already existed in `pyg7`/`g7ctlc` but had no way to
  ever actually reach anyone. `g7ctl -v`/`--verbose` and `g7ctlc -v` both
  now lower logging to DEBUG level; the GUI additionally keeps a rotating
  log at `~/.config/g7ctl/g7ctlc.log` regardless (the app has no visible
  console on a normal desktop-icon launch, so raising the level alone
  wouldn't have helped). An unhandled exception in a GUI slot -- confirmed
  not to abort the app on the shipped PyQt6 version, same/cross-thread
  alike -- now logs at CRITICAL and shows a dialog pointing at the log
  file, instead of vanishing into whatever terminal happened to launch
  it. `pyg7/device.py`'s structural USB classification (every finder's
  own foundation since the PID-agnostic detection redesign) now logs why
  a device's descriptors couldn't be read, specifically calling out a
  likely missing-udev-rule permissions problem rather than treating it
  identically to a benign mid-re-enumeration blip. `g7ctl diag` now tails
  the GUI's log alongside its existing `dmesg` capture. See README's new
  "Filing a bug report" section.

- **A reject list for other GameSir Nexus-family devices confirmed NOT to
  be a G7 Pro.** `pyg7.variants.UNSUPPORTED_PIDS` (empty today -- grows
  only as a PID gets confirmed via a community report) is checked before
  any finder claims or handshakes a device, so a known-bad PID is refused
  outright instead of being attempted and failing confusingly downstream.
  `g7ctl diag` reports a matching device by name even though it now skips
  it everywhere else. A product-string filter (`iProduct`) was considered
  and ruled out: confirmed unstable across real re-enumerations of the
  *same* PID, and not even meaningful when stable -- this project's own
  native and baseline identities have reported the identical string
  despite being structurally unrelated. An unrecognized PID is still
  attempted, deliberately -- the reject list only intercepts PIDs already
  confirmed to be something else, never gates on the absence of
  confirmation, so a genuinely new G7 Pro variant keeps working immediately
  (the point of the 2026-08-29 detection redesign).

### Changed

- **BREAKING (pyg7 API): every USB identity PID moved out of
  `pyg7.constants` into a new `pyg7.variants` module, and out of named
  module-level constants entirely.** No PID lives in `pyg7.constants`
  anymore -- `pyg7.variants` is where USB identity data lives, full stop,
  not split by how many variants currently happen to share a value: a PID
  is a fact about specific hardware, including this project's own
  reference unit ("Shadow Ember"), not a more fundamental thing just
  because it's currently confirmed shared with another variant.
  `identify_variant()` and `VARIANT_NAMES` (renamed
  `KNOWN_VARIANTS`, a tuple of `Variant(name, xid_pid, dongle_pid, hid_pid,
  native_pid)`, the last two `Optional` and filled in only where
  independently confirmed, instead of a plain dict) moved the same way --
  each variant's PIDs are now inlined directly into its own
  `KNOWN_VARIANTS` entry as literals, not a separately-declared constant
  referenced once. No aliases for any of this (pre-1.0, same no-back-compat
  policy as the 0.3.0 rename). `pyg7.device.XID_PID_CANDIDATES` is gone --
  replaced by `pyg7.variants.is_known_dongle_pid()`, equivalent data minus
  a redundant half (a wired PID could never satisfy that lookup anyway).
  `device.py`'s own detection logic no longer imports a single PID
  constant -- it's fully structural end to end, only ever handling
  whatever `idProduct` it already read off a real device.
- **`identify_variant()` no longer misses a known unit just because it's
  sitting at its HID or native identity instead of baseline.** Falls back
  to the new `hid_pid`/`native_pid` fields when the baseline PID doesn't
  match, but only when the value is unambiguous -- both currently collide
  across confirmed variants (0x100a: Shadow Ember + White Trimode; 0x1022:
  Shadow Ember + Zenless Zone Zero, a real hardware fact per
  `VARIANT_PIDS.md`, not a code gap), so today's data still returns `None`
  honestly rather than guessing one name out of a genuine collision. Note
  that 0x100a and 0x1022 are NOT confirmed for every known variant --
  White Trimode's native PID and Zenless Zone Zero's HID PID are
  explicitly unconfirmed per `VARIANT_PIDS.md`'s "Gaps" section.

## [0.3.0] - 2026-08-30

### Changed

- **BREAKING (pyg7 API): retired "vendor mode" from the code itself, not
  just the docs and comments.** Full account in `PROTOCOL.md` "Device
  identities" and `FINDINGS.md`'s "vendor mode misconception" entry --
  short version: `PID_XINPUT`/`PID_VENDOR` were never an "XInput
  personality" and a "vendor/config mode"; both are, and always were,
  fully working XInput identities, and the config protocol never needed
  a special one. Renamed to name what's actually true instead:
  - `PID_XINPUT` -> `PID_HID` (presents the extra keyboard/mouse HID
    interface), `PID_VENDOR` -> `PID_XID` (baseline, doesn't) --
    likewise `PID_VENDOR_TRIMODE`/`PID_VENDOR_ZZZ` -> `PID_XID_TRIMODE`/
    `PID_XID_ZZZ`. `PID_DONGLE` is unchanged -- it's a bridge identity,
    not a personality pair (the dongle presents one fixed PID regardless
    of what the controller behind it is doing over RF -- unconfirmed
    hypothesis, see its own comment in `constants.py`, hardware to test
    it is currently broken).
  - `pyg7.device.is_xinput_personality()` -> `has_hid_interface()`,
    `find_xinput_device()` -> `find_hid_device()`,
    `enter_vendor_mode()` -> `switch_to_xid()`.
  - `VENDOR_PID_CANDIDATES` -> `XID_PID_CANDIDATES`,
    `PERSONALITY_INTERFACE` -> `KEYBOARD_MOUSE_INTERFACE`.

  No back-compat aliases for the Python names -- pyg7 is pre-1.0 with no
  confirmed external consumer yet, and this project already treats
  pre-1.0 as allowing real breaking changes. **The `g7ctl enter-vendor`
  CLI subcommand string is deliberately kept stable** despite the
  function behind it being renamed -- an intentional exception, not an
  oversight, to avoid breaking anyone's existing scripts; a rename with
  an internal alias is planned for a later pass.

  Also fixed two real bugs found during this same sweep, unrelated to
  naming: the regular CLI path (`remap`, `write-state`, etc., not just
  `diag`) printed the same "already in vendor mode" overclaim `diag` was
  already fixed for, when connecting via the dongle without a handshake;
  and the GUI watcher's own connect logic checked a narrower PID than the
  CLI did, which could miss a controller needing a handshake on
  variant/firmware combinations already seen in the wild (Tri-mode, ZZZ).

- **Detection stopped depending on already knowing a variant's PID.**
  `find_hid_device()`/`find_writable_device()`/`find_native_identity()`
  used to check a hardcoded list of known PIDs (`XID_PID_CANDIDATES`,
  `PID_HID`, `PID_NATIVE`); a brand-new variant's PID had to be
  community-reported and added to that list before this project could
  even see the controller, the exact bar the previous entry's own
  `diag` subcommand was built to lower. Every finder now scans any
  `0x3537` (GameSir's own USB vendor ID) device and classifies it
  structurally instead:
  - Needs a handshake, or already config-ready: `has_hid_interface()`'s
    existing interface-1 descriptor-class check (unchanged) -- now run
    against every VID match rather than a fixed PID list.
  - Stuck in the native/GIP identity, unusable by this tool: a new
    structural check (`_has_vendor_interface()`) rather than a bare
    `PID == PID_NATIVE` match -- the real signature every usable identity
    has and the native one lacks entirely ("two plain HID-class
    interfaces, no vendor-specific class at all", per `PROTOCOL.md`
    "Device identities"), so a future variant's native identity is
    recognized even if it doesn't land on the same PID number a past one
    did.

  `XID_PID_CANDIDATES` survives only as a cosmetic dongle-vs-wired label
  for log messages now, not a functional lookup -- and speaking of which:

- **BREAKING (pyg7 API): `VendorSession` stopped trying to detect wired
  vs. dongle for timeouts.** Confirmed, not guessed, that a wired
  baseline identity and its dongle counterpart share an identical USB
  descriptor shape end to end -- the PID is the only thing that differs,
  and GameSir's own firmware doesn't create a structural signal to tell
  them apart (see `FINDINGS.md`, private notes, for the full account).
  `SETTLE_HEARTBEATS_DONGLE` and
  `READ_CHUNK_TIMEOUT_DONGLE` are gone -- `SETTLE_HEARTBEATS` and
  `READ_CHUNK_TIMEOUT` now always use the more patient value regardless
  of connection type, and `probe_controller_live()` (the dongle
  liveness check) now runs unconditionally rather than being gated on
  `via_dongle`. Cost of always erring patient: a few extra seconds of
  settle warmup for a wired connection, once, at connect -- the
  alternative (guessing wired and being wrong) risked a real, confusing
  timeout failure instead. `via_dongle` still exists on `VendorSession`
  and in `find_writable_device()`'s/`switch_to_xid()`'s return value,
  but it's cosmetic-only now (display/logging), not authoritative.

  Two real bugs found the very next day by actually running the redesign
  against real hardware, not caught in review: the GUI's "no_controller"
  state showed "Dongle detected, no controller responding" on a *wired*
  connection (the label predated the probe becoming unconditional and
  never got updated for it); and `probe_controller_live()` occasionally
  hit a real `USBError` errno 19 on a wired connection fresh off a
  handshake-triggered re-enumeration -- the same "not fully settled yet"
  quirk `settle()` already exists to protect against, in a window this
  exact read never ran in before. Both fixed: the label reworded to be
  connection-medium-agnostic, and errno 19 specifically caught inside
  `probe_controller_live()` and treated the same as a timeout (`False`)
  rather than raised.

  A third bug surfaced by further live testing that same night:
  `g7ctlc`'s reconnect loop retried a fresh claim on every poll tick
  (1s) after a failed probe, with no pacing at all -- unlike an actual
  handshake send, which `HANDSHAKE_MIN_INTERVAL` already paces. Since a
  session that started on HID-needing content round-trips straight back
  to `PID_HID` on release, losing the connection and retrying
  immediately just re-triggers the whole handshake cycle again --
  confirmed live as a sustained oscillation. Added `PROBE_FAILURE_BACKOFF`
  (reuses `HANDSHAKE_MIN_INTERVAL`'s own value) -- the watcher now skips
  attempting a fresh claim entirely for that interval after either
  failure path (the initial connect, or losing an already-connected
  session), rather than retrying every poll tick.

- **Entering vendor mode now names the connected G7 Pro variant, when it's
  one this project has a confirmed report on.** `pyg7.constants.identify_variant()`
  looks up the PID against the three confirmed editions (Shadow Ember,
  White Trimode, Zenless Zone Zero) and the log line says which one
  landed, e.g. `Now in vendor mode (3537:1003, ...) -- White Trimode`.
  Real answer to a question this project spent six live sessions trying
  to answer a harder way (a `CMD=0x01` selector sweep, all 256 values now
  behaviorally mapped, none of them ever carried a colourway value) -- the
  PID itself turned out to already be the per-variant identifier,
  confirmed on 3 SKUs with zero counterexamples once the v0.2.1 PID
  reports came in. An unconfirmed PID (a working identity this project
  just hasn't matched to a name yet) logs with no suffix, not a
  placeholder.

- **`g7ctl diag`: a diagnostic subcommand for community bug reports**
  (roadmap item 46). The v0.2.1 PID fixes happened because two reporters
  were unusually capable and patient (one hand-edited `constants.py` and
  a `udev` rule from a Reddit-DM'd script); this is meant to lower that
  bar for the next report, not raise the bar on what this project will
  build a fix from. Reporting one now needs a checkout of this (tiny)
  repo and one command — `g7ctl diag` — rather than deep git/Python
  setup.

  Sends the real, ordinary handshake — the exact same `enter_vendor_mode()`
  call `g7ctl enter-vendor` makes, through this project's own `pyg7`
  protocol code rather than a separate reimplementation of it — when it
  finds a controller currently presenting the keyboard/mouse HID
  interface, specifically so it can also capture the PID it lands on
  without that interface. That's not optional: a USB device can only
  present one identity at a time, so a purely passive read can only ever
  show whichever *one* identity a controller happens to be in at the
  moment, and for a first-time reporter that's usually the one with the
  HID interface -- capturing the other one is exactly the gap that made
  the v0.2.1 fixes need two unusually capable volunteers in the first
  place. When the controller already answers a read without needing the
  handshake at all, reports that directly rather than guessing why: not
  "already in vendor mode," a claim a real test found this tool couldn't
  actually verify at the time -- later fully explained (see PROTOCOL.md
  "Device identities"): both identities the controller can present are
  fully working XInput, and which one it lands on tracks the active
  profile's own keyboard/mouse bind content, not a switchable
  "personality." No config writes, no per-setting protocol traffic
  beyond that one switch.

  Reports the same shape of info `VARIANT_PIDS.md` tracks (variant name
  if known, PID, `bcdDevice`, whether interface 1 shows a HID
  alt-setting, whether a kernel driver is bound to interface 0, firmware
  version) for every GameSir-VID device found, not just PIDs this
  project already recognizes — the whole point is surfacing ones it
  doesn't yet. Reports the HID-interface check and the kernel-driver
  check as separate, raw facts rather than collapsing them into one
  confident label -- for the same reason the corrected model exists at
  all: neither one alone reliably tells you what a report needs to know,
  and a bug report is more useful with the raw signals than with a
  guessed conclusion. Scoped deliberately to diagnostic capture only;
  testing an actual code fix is a real step up in what's needed and this
  subcommand doesn't pretend otherwise.

  This went through two earlier, now-abandoned shapes before landing
  here: first a standalone `curl | bash` script using only `lsusb`
  (read-only, so it could never actually capture the non-HID-interface
  PID unless the device happened to already be presenting it), then a
  standalone `curl | python3` script using `pyusb` directly (could send
  the handshake, but duplicated protocol logic `pyg7` already has,
  tested, and maintains). Landing it as a real subcommand trades away
  the original "no checkout needed" goal — a reporter now needs this
  repo, not one curl'd file — for reusing `pyg7`'s actual, proven
  protocol functions instead of a second copy of them.

  **A note on terminology, for anyone reading this changelog alongside
  the code.** "Vendor mode" in this entry (and in `g7ctl`'s own current
  log messages and constant names, e.g. `PID_VENDOR`, `enter_vendor_mode()`)
  describes a model this project has since corrected -- see PROTOCOL.md
  "Device identities" for the full account, and this file's own
  commentary above. The code/naming rename that follows from that
  correction is tracked separately and hadn't landed as of this entry.

## [0.2.1] - 2026-08-28

### Fixed

- **At least two other G7 Pro variants couldn't enter vendor mode at
  all, wired or wireless.** Reported by community members testing a
  "Tri-mode" G7 Pro (pre-production unit) and a G7 Pro "Zenless Zone
  Zero" edition: the handshake was sent successfully, but
  `enter_vendor_mode()` only ever checked two vendor-identity PIDs, and
  each of these variants uses a different one. No timeout, however
  long, was ever going to help -- it was watching the wrong addresses.
  `g7ctl` now also recognizes `3537:1003` and `3537:105d` (wired vendor
  mode) and `3537:1004` (the Tri-mode variant's 2.4GHz dongle), all
  confirmed on the reporters' own hardware -- real config round trips,
  not just matching USB descriptor shapes. The `udev` rules needed for
  raw access without root didn't list any of them -- added. Purely
  additive: no behavior change for the standard `109b`/`109c`
  identities.

- **Entering vendor mode could time out repeatedly against a controller
  that was actually right there, just still re-enumerating.** The
  handshake used to fire the instant any XInput-mode device was found,
  using that one snapshot for the pacing wait and then for the handshake
  itself. If the device re-enumerated again during that wait -- which can
  happen for several minutes in a bad stretch -- every step after was
  silently operating on a device that no longer existed at that address,
  so the handshake never reached the device that *did*, and the attempt
  spent its full timeout waiting for a re-enumeration nothing had
  triggered. Confirmed against a real stuck-for-several-minutes incident,
  captured on the wire: GameSir Nexus's own successful recovery sent a
  byte-for-byte identical handshake, and differed only in landing after
  the device had already been sitting stable for a moment. `g7ctl` now
  re-checks the device is genuinely still there, at the same address,
  right up until it sends the handshake, instead of trusting an
  increasingly stale snapshot across the whole wait. If the device
  never settles, the error message now says so plainly (still cycling,
  not missing) rather than a generic timeout.

- **An unconfirmed tab's scrollbars were locked along with everything
  else, so a user couldn't even scroll to see its full content before
  connecting.** Reported on Reddit (u/Rokofur). Disabling the whole tab
  widget to show "this isn't real data yet" took the scrollbars down
  with every actual control -- browsing isn't editing. Now disables
  each tab's content specifically, leaving the tab widget itself (and
  scrolling) always interactive.

- **Triggers, Vibration, and Settings could force the whole main window
  taller than it needed to be**, regardless of which tab was actually
  visible -- Qt sizes a tab widget's minimum height to fit its *largest*
  page. Triggers was the main offender (two curve editors with a fixed
  200px minimum height each, unscrolled); Vibration a secondary
  contributor. All three now scroll their own content instead of
  forcing the window to fit it.

## [0.2.0] - 2026-08-18

**Motion (Aim/Tilt gyro) is implemented -- the last tab GameSir Nexus
exposes that this project didn't yet.** `pyg7/motion.py`, CLI (`motion-set`),
GUI (a new Motion tab), and full state-schema coverage: Deadzone/
Anti-Deadzone, Curve preset, X/Y Sensitivity Scale, Invert Y, Activate
Method/Button, X-Axis Output Mode, and Output -- including Output's Button
Binds mode, which turned out to have its own field set (Overlap Area, four
directional keycode binds) not on any earlier capture plan, discovered live
while confirming the rest. Every address is measured off the wire, not
inferred from the register block's shape -- see PROTOCOL.md "Motion" for
the full field table and the three-pass history (an earlier session
declared this implementation-ready off an inferred layout alone, which cost
a booked VM slot; this time every field was captured individually before
any code was written). **The shipped module was then write->read->compare
confirmed on real hardware** (seven fields across both sub-tabs, Profile 4
scratch slot) -- the same bar every other category had to clear before
counting as done, not just implemented.

### Added

- **Motion tab: Deadzone, Anti-Deadzone, Curve preset, X/Y Sensitivity
  Scale, Invert Y, Activate Method** (Off/Hold to Activate/Press to
  Activate/Always On), **Activate Button, X-Axis Output Mode, and Output**
  (L Stick/R Stick/Button Binds/Mouse -- same enum as the Sticks tab's own
  Output mode), on both Aim and Tilt sub-tabs.
- **Output's Button Binds mode**, its own field set found live rather than
  from a capture plan: Overlap Area and four directional keycode bindings
  (Up/Down/Left/Right -- no "ring" zone, motion has no stick click), each a
  genuinely independent single-byte write rather than one bulk write the
  way the Sticks tab's own direction bindings are.
- **A second invert toggle, Invert Roll (Aim only)**, distinct from Invert
  Yaw -- gated by a different setting (X-Axis Output Mode's Yaw+Roll
  option) than the one that first looked like it controlled it (Output's
  Button Binds setting), which is what made the two look like a
  contradiction before the live UI settled it. See PROTOCOL.md "Motion"
  for the full account.
- Motion's own Curve Adjustment presets (Standard/Concave/S-Curve), with
  shape data specific to Motion -- numerically different from the Sticks/
  Triggers curve, same underlying structure.

### Fixed

- The Buttons tab's "Continuous Trigger" column header overflowed its own
  90px column into whatever sat next to it -- the label is wider than the
  checkbox column beneath it, unlike every other header on that tab. Now
  word-wraps onto two lines instead.

### Known gaps, stated rather than silently absent

- Motion's Curve Adjustment presets are implemented; dragging individual
  Custom curve points is not -- never captured on the wire (same gap the
  Sticks/Triggers tabs already have for their own curves).
- Mouse output mode may have its own extra field the way the Sticks tab's
  Mouse mode has DPI -- never captured, no capture attempted.
- The Tilt-side address for the byte labelled "Invert Yaw" outside Button
  Binds mode is confirmed; whether Nexus still calls it that on Tilt
  specifically is not.

## [0.1.10] - 2026-08-18

**One fix, for a controller you just plugged in.** g7ctl decided whether the
controller was in config mode by looking at its USB id. A freshly plugged-in
controller can sit at the id g7ctl read as "already in config mode" while
working perfectly well as a gamepad, so the tool would take it over and then
get nothing back. Replugging made it worse, not better. g7ctl now asks what
the controller is actually presenting instead.

### Fixed

- **After plugging the controller in, g7ctl could fail to connect to it at
  all.** A freshly plugged-in controller can sit at USB id `3537:109b` while
  working perfectly well as a gamepad. g7ctl read that id as "already in
  config mode", so it would take the controller over — pulling it away from
  whatever was using it — and then get no answers back, reporting a timeout
  that looked like the controller had locked up. Unplugging and replugging
  didn't help, because that is the state that causes it.

  g7ctl now identifies the controller by what it is actually presenting
  rather than by its USB id, so it leaves a working gamepad alone and does
  the proper handshake instead. This also fixes the same controller being
  reported as "no device found": the search only ever looked for it at
  `3537:100a`, where it sits after a config session ends but not necessarily
  when freshly plugged in.

  Seen on firmware v2.4.4. Whether earlier firmware behaves the same way has
  not been tested, so this is not a reason to assume an older controller is
  unaffected.

## [0.1.9] - 2026-08-17

**Loose ends.** The controller could already tell you three things this
project had never asked it: which profile it is actually playing, what
firmware it runs, and how much charge is left. None of them needed new
protocol work. Alongside those, the interface stopped describing two
settings incorrectly, and stopped presenting values it had never read as
though it had.

### Added

- **The GUI now shows which profile the controller is actually on.** The
  profile selector marks it "(in use)". Choosing a profile in the app has
  always meant "which one to read and write" rather than "which one the
  controller is playing" — the two are independent and both work correctly —
  but nothing on screen said so, so it was easy to think you were editing the
  profile you were using when you were not. `g7ctl active-profile` reports it,
  and `read-state` now says plainly when you are inspecting a different one.
- **Firmware version.** `g7ctl firmware` reports the controller's firmware
  version, and the GUI shows it in the connection status tooltip. Useful on
  its own for bug reports, and the groundwork for anything that ever needs to
  know what the controller is running.
- **Battery level in the GUI.** The charge now shows in the status bar
  whenever the controller is connected, alongside whether it is charging. It
  updates on its own and costs nothing: the controller already broadcasts
  its charge while connected, so nothing extra is asked of it. The reading
  disappears when the device is released rather than leaving a stale number
  on screen, and turns amber below 20%.

### Changed

- **Vibration levels are now five values (0/25/50/75/100), not a free
  0-100 range.** Storage was always exact — writing 47 and reading it back
  really does give 47 — but felt-testing the physical motors found a hard
  floor: nothing below 25 was perceptible on either grip motor, and 25,
  50, 75 and 100 are each felt as distinctly stronger with no in-between
  steps that matter. GameSir Nexus has only ever offered these same five
  values. The GUI's sliders now snap to them, matching what Nexus shows,
  and `g7ctl vibration-set` rejects anything else with a clear error
  instead of silently accepting a value that was never going to do
  anything different from its nearest neighbor. If you scripted a
  different value before, it needs updating to one of the five.

  This is a rule about what gets *written*, not about what the controller
  is allowed to be holding. A controller left at some other level by an
  earlier version still reads back correctly and reports its real value,
  snapshots exported before this change still import, and a sync only
  objects if it would actually have to write one of the offending values —
  so an old level you aren't touching doesn't block syncing anything else.

### Fixed

- **Continuous Trigger was described as rapid-fire in the interface.** The
  Buttons tab labelled the column "Rapid-fire" and its tooltip said the
  button repeats while held; `g7ctl continuous-trigger --help` said the
  same. The setting is a latch — press once and it stays held until you
  press it again — and it does not repeat, which is also why there is no
  rate setting to go with it. Labels, tooltips and help text now say what
  it actually does. Behaviour is unchanged; only the description was wrong.
- **The sync summary counted Continuous Trigger writes as button writes.**
  The line `g7ctl write-state` logs after a sync — the quickest way to tell
  "nothing to do because everything already matched" from "nothing to do
  because the diff is broken" — tallied Continuous Trigger changes in its
  button-write count, so a sync that changed only a latch setting reported
  it as a binding change.
- **The GUI could drop Continuous Trigger state on read.** A Read from
  Device (including the automatic one on connect, or the one triggered by
  switching profiles) merged buttons, D-pad, sticks, triggers, vibration,
  report rate and dock settings from the device — and silently dropped
  Continuous Trigger, painting every checkbox unchecked regardless of the
  controller's actual state. Not just cosmetic: any edit followed by Sync
  Now would have pushed those false values back and cleared Continuous
  Trigger set from GameSir Nexus or the CLI. Reported from a game, where a
  button was visibly repeating while its checkbox showed off.
- **An unread or stale tab looked exactly like a confirmed one.** Before a
  first successful Read from Device — or after one fails or is declined —
  every tab showed plausible values with nothing to say they hadn't come
  from the controller. Switching profiles was the sharpest case: a failed
  or declined read left the *previous* profile's real values on screen
  looking like a confirmed reading of the newly selected one. Unconfirmed
  tabs now grey out and an explanatory banner appears above them, on top of
  the existing Sync Now guard.

## [0.1.8] - 2026-08-12

**Two settings the controller had all along.** Continuous Trigger was decoded
four days ago and never wired up; battery turned out to be broadcast continuously
on a stream this project had been reading — and discarding — since the input
stream was first decoded. Neither needed new protocol work, only noticing.

### Added

- **Per-button Continuous Trigger.** The controller can latch a button —
  press once and it stays held until you press it again — and that setting is
  now readable and writable: a checkbox per button on the Buttons tab,
  `g7ctl continuous-trigger <button> on|off`, and a `continuous_trigger`
  section in state files. It is independent of the button's binding: it
  doesn't change what the button sends, only how long it stays sent. Not
  offered for LT/RT, which store their bindings differently and have no such
  setting to write.
- **Battery level.** `g7ctl battery` reports the controller's charge and
  whether it is charging. This costs nothing on the wire: the controller
  broadcasts its charge continuously while connected, so reading it sends no
  command at all — in particular no config read, the operation implicated in
  the firmware wedge. Available as `VendorSession.read_battery()`.
- `VendorSession.read_input_frame()`, returning one frame of the
  controller's live input stream (sticks, buttons, triggers, gyroscope,
  accelerometer, battery). Groundwork for driving the GUI from the
  controller itself.

## [0.1.7] - 2026-08-11

**Protecting the controller from itself.** Switching in and out of config
mode too quickly can wedge a G7 Pro -- it stops answering reads while still
accepting everything else, and the only recovery erases your remaps on the
profile you are using. This release stops the tool from being able to do
that, and documents the hazard so it is avoidable regardless of which
software you use.

### Changed

- **The tool now waits before re-entering the controller's config mode.**
  Switching in and out of config mode too quickly can wedge the controller:
  it stops answering reads while still accepting everything else, and the
  only way out is holding Share+Menu — which erases every keyboard/mouse
  remap on the profile you are using plus the Shift layer. So `g7ctl` will
  now pause up to 5 seconds before switching modes if the controller only
  just reconnected.

  In practice most people will never see it. The GUI already takes longer
  than that to read a profile on connect, so it was never able to go fast
  enough to matter, and it is unchanged. The pause shows up if you run
  several `g7ctl` commands back to back in a shell loop — and for that,
  **`g7ctl batch` is the better answer**: one connection for many commands,
  no pause at all.

  Worth knowing regardless of this tool: **holding Share+Menu costs you the
  active profile's remaps**, and it is also the documented fix for a wedged
  controller. See PROTOCOL.md.

### Added

- **`--unsafe-no-wait`** skips that pause. Intended for testing; the name is
  a warning.

## [0.1.6] - 2026-08-08

**Custom stick and trigger curves, with a graphical editor.** The last
settings area GameSir Nexus exposed that this tool did not. A curve turns
out to be five handles, and two of them were controls you already had: the
Deadzone and Anti-Deadzone sliders are the curve's endpoints. The three
interior control points are new, and now readable, writable, editable by
dragging, and round-tripped through Export/Import.

Underneath, the config protocol turned out to be a single mechanism rather
than a dozen category-specific ones -- see the Documentation notes below.
That reframing is what made the rest of this release findable.

### Fixed

- **The Buttons tab showed both the Default and Shift columns on every fresh
  launch.** Switching to any other profile corrected it and it stayed
  corrected for the rest of the session, so it looked like a redraw glitch
  rather than a missing call. The Shift layer is shared by all four
  profiles, so a Shift column sitting inside the per-profile screen implies
  a scope it does not have — which is exactly what moving Shift into the
  profile selector was meant to stop showing.

### Added

- **Custom curve control points.** A stick or trigger curve has five
  handles: the two endpoints are the Deadzone and Anti-Deadzone sliders you
  already had (their X and Y coordinates respectively), and the three
  interior points are new. `pyg7` reads and writes them, `g7ctl read-state`
  reports them, and they round-trip through Export/Import. The Sticks and
  Triggers tabs gain a "Custom curve points" group, editable when the curve
  preset is Custom.

  **A draggable curve editor** sits alongside the numeric fields: five
  handles, the outer two being the Deadzone/Anti-Deadzone endpoints and the
  inner three the curve's control points. Drag the graph or type in the
  fields; they stay in step. Handles cannot cross, matching Nexus.

  The curve is drawn as straight segments between handles, which is what
  Nexus draws for a Custom curve. That is a statement about Nexus's
  rendering — how the controller itself shapes the response between control
  points is not known, and the tooltip says so rather than implying the
  picture is authoritative.

  A profile whose curve was never configured (Profiles 3 and 4 ship this
  way) says so on the graph instead of drawing three handles stacked at the
  origin, and selecting Custom seeds the points from whichever preset was
  showing. A non-Custom preset declares no points at all, since whether the
  firmware honours a point edit under a named preset is untested.

### Changed

- **The "Swap Left Stick and D-pad" tooltip no longer understates what is
  known about it.** It described the setting as not yet confirmed against
  hardware while pointing at the source file that records it as
  hardware-verified since 2026-07-29.

### Documentation

- **The config protocol is a paged register file, and PROTOCOL.md now says
  so.** Every config write is `03 [PROFILE] [PAGE] [OFFSET] [LEN]` followed
  by `LEN` bytes, writing at `(PAGE << 8) + OFFSET` — verified against every
  config write in the capture corpus. Several things previously documented
  as separate mechanisms are the same one: the prefix's third byte is a
  256-byte page selector (which is why Sticks and the dock share a `0x100`
  base), the byte after `SETTING_ID` is a length rather than a format
  marker, and `SETTING_ID` is itself a byte address. Buttons' "allocate
  form" and "compact form" are one format at two addresses — the allocate
  write includes the record's `01` marker byte and the compact one does not,
  which is the whole reason a compact write to an unconfigured button
  vanishes.
- **Custom stick and trigger curves are decoded**, and the "custom curve" is
  not a separate feature at all — it is a second view onto the Deadzone and
  Anti-Deadzone sliders. A curve is five handles: two endpoints, whose X
  coordinates *are* the deadzone registers and whose Y coordinates *are* the
  anti-deadzone registers, plus three interior points with addresses of
  their own. Which also explains what Anti-Deadzone is geometrically: the Y
  of the curve's endpoints. Confirmed on the left stick, right stick and
  both triggers, and implemented — see Added above. Two things stay flagged
  as unresolved rather than assumed: the endpoints use a 0–100 scale while
  interior points run past 200 (the conversion between them is a guess), and
  the interpolation drawn between points is unknown, which is why nothing
  draws the curve.
- **Continuous Trigger** is byte 4 of each button's 7-byte record — a plain
  boolean, present on every button.
- **The motion/gyro register block is located.** Nexus's Motion tab is
  structurally a stick config, and stores itself in a stick-shaped record at
  stick offset + `0x61`. This was the region previously catalogued as "a
  block nothing ever writes" — nothing had ever captured the Motion tab.
  Individual settings are not decoded.
- **Corrected a claim about the shared Shift layer that was wrong in two
  different ways.** 0.1.5 retracted "the Shift layer has its own curves" in
  PROTOCOL.md but left the retracted claim standing in `pyg7/state.py`,
  complete with a measurement date and a cross-reference to a section that
  no longer existed. The sentence that replaced it then overstated the other
  way, calling the Shift blob's non-button bytes identical to an untouched
  profile's; measured, they differ in five bytes, all of them left-stick
  curve control points. The conclusion both versions supported is unchanged
  and the code was always correct: nothing can write those bytes, so reading
  only the Default layer is right.
- Recorded two unmapped areas rather than leaving them undocumented: five
  undecoded bytes in every button-table record (not always zero), and two
  stick-shaped configuration blocks nothing has ever been seen writing.

- **Switching profiles on the controller re-enumerates it, twice.** Pressing
  `M`+`Y`/`B`/`A`/`X` drops the controller off the USB bus, brings it back as
  a different USB device for roughly 45 seconds, then drops it again on the
  way back. This is GameSir firmware — it happens with nothing running — but
  it has two consequences worth knowing, now documented in the README and
  PROTOCOL.md. Steam and anything else tracking gamepads sees a different
  device and loses a custom controller name. And keyboard/mouse remaps stop
  working for that window, because the HID interfaces that emit them do not
  exist in the other identity — while the gamepad itself keeps working, so it
  presents as "my remaps broke" rather than "my controller disconnected".

## [0.1.5] - 2026-08-07

**The Shift layer is one layer, shared by all four profiles.** 0.1.4 stopped
it corrupting Profile 1, but explained it wrongly and locked it to Profile 1
as a result. It is now a fifth entry in the profile selector — a peer of the
four profiles, which is how the controller actually stores it — and editable
again from anywhere.

### Changed

- **The Shift layer is now its own entry in the profile selector**, sitting
  after Profile 4 as "Shift Layer (shared)", and the per-profile Buttons tab
  no longer has a Shift column. The controller has exactly **one** Shift
  layer, shared by all four profiles — so a global column inside a
  per-profile screen was the wrong shape, and 0.1.4 made it worse by
  disabling that column everywhere except Profile 1. Selecting the Shift
  entry shows Buttons only: the other tabs and Report Rate are profile-scoped
  and cannot be written to the Shift layer at all.
- **Shift bindings can be edited from any profile again.** 0.1.4 refused them
  outside Profile 1, which was safe but wrong — the write was never
  profile-specific in the first place.

### Fixed

- **A state file exported before 0.1.4 has its Shift section dropped on
  load**, with a warning. Those files recorded Profile 1's *Default* layer as
  the profile's Shift layer (the pre-0.1.4 read fell back to it). Harmless
  while Shift writes were refused; now that they work, importing one would
  push Profile 1's default bindings over the Shift layer every profile shares.

### Documentation

- 0.1.4's release note below says the controller "stores Shift-layer bindings
  for Profile 1 only". That is **not correct** — it stores one Shift layer for
  the whole device. The corruption 0.1.4 fixed was real and the fix was right;
  only the explanation was wrong. PROTOCOL.md now carries the evidence,
  including GameSir Nexus's own read pattern.
- PROTOCOL.md also retracts the claim that the Shift layer has its own stick
  curves, deadzones and vibration levels. It compared the Shift blob against
  the one *configured* profile and read configured-versus-factory as
  layer-scoping. The Shift layer is button bindings only.

## [0.1.4] - 2026-08-07

**Update if you use more than one profile.** On 0.1.3 and earlier, editing
the Shift layer on Profiles 2-4 wrote into Profile 1's Default layer. If you
have done that, check Profile 1's bindings against what you expect before
syncing anything else — this release stops the damage but cannot undo it.

### Added

- **`g7ctl --version`.** There was no way to ask the CLI what it was; the
  GUI has shown its version in About since 0.1.0. It reports the running
  package's own `__version__` and the directory it was imported from,
  because the number alone cannot answer the question people actually need
  answered: `g7ctl-git` builds the same `pyproject.toml` version as `g7ctl`
  (only its pacman version carries the revision), so the path is what
  separates a release from a VCS build, and a checkout from site-packages.
  Installed distribution metadata is appended only when it disagrees with
  the running module — which means a checkout shadowing an installed
  package, or genuine version drift.
- **A test pinning the five version strings a release bumps by hand**
  (`pyproject.toml`, the three packages' `__init__.py`, and the release
  PKGBUILD's `pkgver`). Nothing checked they agreed, and a miss is silent in
  the worst place: `--version` reporting one number while the wheel metadata
  and pacman report another.

### Fixed

- **Editing the Shift layer on Profiles 2-4 overwrote Profile 1.** The
  controller stores Shift-layer bindings for Profile 1 only. Asking for one
  on another profile produced category `0x06`/`0x07`/`0x08`, which the
  firmware does not implement and does not reject: it falls back to Profile
  1's Default-layer blob. So the Buttons tab's Shift column, on Profiles
  2-4, wrote each binding into Profile 1's Default layer -- and then read
  Profile 1's bindings back and displayed them as that profile's Shift
  layer, which is why the damage was invisible from inside the app. If you
  have edited Shift bindings on Profiles 2-4, check Profile 1's Default
  layer against what you expect. The Shift column is now disabled on those
  profiles, reads return no Shift layer for them, and the protocol layer
  refuses to put an unimplemented category on the wire at all. This is a
  limit of what g7ctl can currently address, not a proven limit of the
  hardware: no category byte reaches a Shift layer for Profiles 2-4, but
  users report per-profile Shift bindings working in GameSir Nexus, so
  there is likely a mechanism still to be found. Tracked in PROTOCOL.md.
- **`--version` and `-h` could kill a running batch session.**
  `_NonExitingArgumentParser` exists so one bad line in a hundred-line
  script doesn't end the process, but it overrode only `error()` — and
  argparse's version and help actions print and then call `exit()` directly,
  never touching `error()`. Both now raise the same per-line error as any
  other invalid line. Latent before this release, since neither option
  existed at the top level; adding `--version` would have made it reachable.

## [0.1.3] - 2026-08-01

A packaging release, cut so the corrected launcher entry actually reaches
installed systems: `packaging/PKGBUILD` builds from a release tarball, so
0.1.2's packages still ship the old one no matter what `main` says. No
change to the library, CLI, or GUI code — the protocol path is identical to
0.1.2.

### Changed

- **`packaging/g7ctlc.desktop` is now the single source of the launcher
  entry.** Both PKGBUILDs used to carry their own heredoc copy, so the same
  content lived in three places and had already drifted apart in structure.
  They now derive the installed entry from that one file, rewriting only the
  three lines that must differ (`Exec`/`Icon` to their installed forms,
  `Path=` dropped) and stripping comments. Editing the entry is now a
  one-file change.
- **The launcher entry gained `Keywords`, `GenericName` and a corrected
  `Categories`.** It was `Categories=Utility;` with no search terms, so it
  surfaced only for someone already typing its name. It now sits under
  `Settings;HardwareSettings;`, where a user looks for device configuration,
  and matches searches for gamesir, controller, gamepad, remap, deadzone and
  so on. Deliberately one main category: keeping `Utility` alongside
  `Settings` makes some menus list the app twice, which
  `desktop-file-validate` warns about. Both the checkout and packaged forms
  validate clean.

### Added

- **A VCS PKGBUILD at `packaging/git/`**, building the tip of `main` rather
  than a release tarball: `cd packaging/git && makepkg -si`. Protocol fixes
  here land well before a version is cut, and until now the only packaged
  path was a tagged release — you could not build what was on `main`, let
  alone check that a change still packaged before tagging it. Produces
  `python-pyg7-git`/`g7ctl-git`/`g7ctlc-git`, which provide and conflict
  with their stable counterparts, version each build as `<latest tag>.rN.g<hash>`
  so pacman orders them correctly, and run the 209-test suite during the
  build.

## [0.1.2] - 2026-08-01

The 2.4GHz dongle release. Everything this project had written down about
the dongle since 2026-07-26 was wrong in the same way: it had only ever been
observed while our own tool was holding it, so the state it idles in was
never once seen. Correcting that fixed a slow connect, a session running the
wrong timeouts, and a README that told wireless users the opposite of the
truth.

### Added

- **The GUI now says on screen that the controller isn't playable while the
  app holds it.** An amber note in the status bar, next to the connection
  state and directly beneath the "Release Device" button that clears it,
  shown only while a session is actually held; the tray tooltip's "Connected"
  label says the same, since a user who just found a dead pad is likely
  looking at the tray rather than a hidden window. This was previously a
  README-only caveat — and one the README got wrong for wireless users, who
  had no reason to connect a dead gamepad to this app at all.

### Changed

- **`pyg7.device.enter_vendor_mode()` now returns `(device, via_dongle)`**
  instead of just `device`, matching `find_writable_device()`. Callers need
  the flag to pick the session's timeouts and to decide whether the
  controller-liveness probe applies; returning only the device is what let
  both in-tree call sites hardcode `via_dongle=False`. Breaking for anyone
  scripting against the library directly — unpack the tuple.

### Fixed

- **The 2.4GHz dongle is not exempt from "Release Device".** The README,
  `PROTOCOL.md`, and the `PID_DONGLE` comment all said the dongle accepted
  configuration writes while continuing to work as a plain gamepad, so the
  README told wireless users they could leave the app connected and never
  think about it. They cannot: the controller is held in its vendor identity
  over the dongle exactly as it is over the cable, and is just as unplayable.
  Verified from daily use and with `g7ctlc` connected over the dongle —
  interface 0 bound to `usbfs`, nothing bound to `xpad`, no `/dev/input/js*`.
- **The wireless dongle does take the mode-switch handshake, and
  `enter_vendor_mode()` never waited for its landing PID.** An idle dongle
  enumerates as `100a` (an ordinary Xbox pad, `xpad` bound), takes the same
  `"gamesirapp"` handshake as the wired controller, and re-enumerates as
  `109c` about two seconds later on the same USB port. `enter_vendor_mode()`
  polled for `109b` alone, so every dongle connect from idle burned its full
  10-second timeout and logged `Timed out waiting for vendor-mode
  re-enumeration` before the caller's next `find_writable_device()` poll
  quietly succeeded. It now accepts either landing PID and reports which one
  it got.
- **A dongle reached via the handshake ran with wired timeouts.** Both call
  sites passed `via_dongle=False` after `enter_vendor_mode()`, so a session
  established that way used the tighter wired read timeout and settle count
  over the extra RF hop, and skipped `probe_controller_live()` entirely.
  Only sessions that found an already-switched dongle got the relaxed
  handling.
- The docs said the opposite of all of this: `PROTOCOL.md` had the dongle as
  a single-identity device that "can't re-enumerate over RF" and needed no
  handshake, dated 2026-07-26. That was inferred from only ever seeing the
  dongle mid-session — it stays in `109c` while anything heartbeats it, and
  a previous session had always left it there. The identity table, the
  mode-switch section, `PID_DONGLE`/`PID_XINPUT`'s comments, and the README
  are corrected.

## [0.1.1] - 2026-07-31

Documentation and packaging fixes. No functional change to the library, CLI,
or GUI; the protocol code is byte-for-byte identical to 0.1.0.

### Fixed

- **The Arch package could not be installed.** All three split packages
  shipped the wheel's single `.dist-info` directory, so `pacman` refused the
  transaction with "exists in both" on every file in it. One wheel is one
  Python distribution with one metadata directory, and it cannot be divided
  three ways; `python-pyg7` now owns it exclusively, and since both other
  packages depend on it the metadata is still always present exactly once.
- **The README credited `g7ctlc_launcher.py` with the `prctl` process
  rename** and steered readers away from `python3 -m g7ctlc`. The rename
  actually happens in `g7ctlc.app.main()`, so the launcher script,
  `python -m g7ctlc`, and the installed `g7ctlc` command all behave
  identically.
- Building a wheel emitted seven setuptools warnings: `project.license` as a
  TOML table (deprecated, removal scheduled 2027-Feb-18), a superseded
  license classifier, and `g7ctlc.assets` being an importable directory
  absent from the `packages` configuration. All cleared.

### Added

- **"Release Device" is now documented.** To read or write configuration the
  controller must sit in its vendor identity, and in that identity it is not
  an XInput pad and cannot emit remapped keys — so over USB it is not usable
  for playing while the GUI is connected. The button that reverts it was
  present in the UI but appeared nowhere in the README. (This entry
  originally claimed the 2.4GHz dongle was exempt; it isn't — corrected in
  0.1.2 above.)
- A repository-layout table in the README, explaining `g7ctl_tool.py` and
  `g7ctlc_launcher.py` — the two root-level scripts that let a fresh clone
  run with nothing installed.
- A GUI screenshot in the README.
- PEP 639 licensing metadata. Both license texts now ship in the wheel
  (`LICENSE` and `pyg7/LICENSE`); previously only the GPL one did, which
  understated the dual licensing.
- A real `sha256sum` in the PKGBUILD, and a header recording exactly what has
  been build-tested.

## [0.1.0] - 2026-07-31

Initial public release. Covers every settings category GameSir Nexus exposes
as a page of its own, with no Windows involvement anywhere in the stack. Not
parity with the whole app -- Nexus has scattered options not yet enumerated,
and motion/gyro is unimplemented by choice.

### Added

- **`pyg7`, a standalone protocol library** (Apache-2.0) implementing the
  GameSir G7 Pro's vendor configuration protocol over raw USB. Depends only
  on PyUSB, so it can be embedded in a service, a udev hook, or a one-off
  script without pulling in a GUI toolkit.
- **`g7ctl`, a scriptable CLI.** Per-category subcommands (`remap`,
  `stick-set`, `trigger-set`, `vibration-set`, `report-rate-set`, `dpad-set`,
  `dock-set`), whole-configuration `read-state`/`write-state` via JSON
  snapshots, `list` for the known button and keycode names, and `raw` for
  protocol exploration. It enters vendor mode on its own rather than
  requiring a separate setup command first.
- **`batch` mode** -- one continuous session for many commands, read from a
  script file, stdin, or an interactive prompt. A whole "read baseline →
  apply changes → read back to verify" sequence costs one handshake instead
  of one per command. `--dry-run` validates syntax without touching the
  device; `--continue-on-error` skips a bad line instead of stopping.
- **`g7ctlc`, a PyQt6 GUI and tray app** ("G7 Control Center",
  GPL-3.0-or-later) covering Buttons, Sticks, Triggers, Vibration and Report
  Rate, plus a Settings tab for the two device-global dock settings. It reads
  the selected profile's real current state on connect and on every profile
  switch, so it never sits showing stale values after a change made
  elsewhere. "Sync Now" reads a fresh baseline first and writes only what
  actually differs. Export/Import save and load the full state as JSON.
- **Full read and write coverage** of every Nexus settings page: button
  remapping across 21 buttons and both the Default and Shift layers, stick
  settings, trigger settings, vibration, report rate, D-pad options
  (including "Swap Left Stick and D-pad"), and the dock's LED brightness and
  auto on/off.
- **A complete keycode table** -- 119 values spanning keyboard, numpad,
  mouse, and every native gamepad and paddle function. The last five
  Controller-native gaps (`0x0D`, `0x11`, `0x12`, `0x1F`, `0x20`) were
  resolved by writing raw values to a scratch profile and reading back
  Nexus's own labels for them, rather than inferring from a read alone.
- **Explicit profile targeting.** Every per-profile category addresses one of
  the controller's four onboard slots directly, so no on-device button combo
  is ever needed to choose which profile a change lands in.
- **Wireless dongle support**, including a real liveness probe: the dongle is
  a separate USB device that enumerates and heartbeats happily on its own, so
  the tool checks that a controller is actually answering rather than
  reporting a false "connected".
- **Safe long-form writes.** Several settings (stick and trigger
  deadzone/anti-deadzone, and "Swap Left Stick and D-pad") use a write whose
  payload spans storage it doesn't conceptually own. Each reads that live
  span immediately before writing and replays it unchanged, instead of
  trusting a captured constant that would overwrite neighbouring settings
  with stale data.
- **udev rule** using systemd-logind's `uaccess`, so the CLI and GUI run as a
  normal user -- no group, no `usermod`, no re-login.
- **202 tests**, no controller required. Every payload builder and blob
  decoder runs against a fake session, with a fixture captured from real
  hardware. CI runs the suite and `ruff` on Python 3.9, 3.12, and 3.13.
- **[PROTOCOL.md](PROTOCOL.md)** -- a self-contained wire-format reference
  for the whole protocol, marking throughout which values are
  hardware-confirmed and which are predicted from a confirmed pattern.
- **Arch packaging** (`packaging/PKGBUILD`) producing three packages --
  `python-pyg7`, `g7ctl`, and `g7ctlc` -- from the single source tree.

### Licensing

- `pyg7/` (the protocol library) is **Apache-2.0**; `g7ctl/`, `g7ctlc/`, and
  the distribution as a whole are **GPL-3.0-or-later**. The library is
  permissive so anything can talk to this controller -- a distro daemon, a
  Steam Input helper, another config tool -- while the apps stay copyleft.
  Apache-2.0 rather than MIT for the patent grant and its explicit refusal to
  license trademarks.
- No GameSir code, firmware, or documentation is redistributed here. The tray
  icons are abstract gamepad-outline glyphs carrying no product likeness. See
  the README's non-affiliation and trademark notice.

### Known limitations

- Curve control-point editing, the motion/gyro tab, and Bluetooth mode are
  not implemented. Battery level was investigated and not solved. See
  [PROTOCOL.md](PROTOCOL.md) "Not implemented / out of scope" for the full
  list and what is known about each.
- The PKGBUILD is structurally validated but has not been build-tested
  against a real release tarball.

[Unreleased]: https://github.com/questionablesyntax/g7ctl/compare/v0.4.1...HEAD
[0.4.1]: https://github.com/questionablesyntax/g7ctl/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/questionablesyntax/g7ctl/compare/v0.3.3...v0.4.0
[0.3.3]: https://github.com/questionablesyntax/g7ctl/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/questionablesyntax/g7ctl/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/questionablesyntax/g7ctl/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/questionablesyntax/g7ctl/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/questionablesyntax/g7ctl/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.10...v0.2.0
[0.1.10]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.9...v0.1.10
[0.1.9]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.8...v0.1.9
[0.1.8]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.7...v0.1.8
[0.1.7]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.6...v0.1.7
[0.1.6]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/questionablesyntax/g7ctl/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/questionablesyntax/g7ctl/releases/tag/v0.1.0
