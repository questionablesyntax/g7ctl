{
  description = "Configure a GameSir G7 Pro controller on Linux, without Windows or the Nexus app";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = import nixpkgs { inherit system; };
        python3 = pkgs.python3;
        py = python3.pkgs;

        version = "0.4.3";

        # One wheel builds pyg7 (library), g7ctl (CLI) and g7ctlc (GUI)
        # together -- see packaging/PKGBUILD's header for why the source
        # tree isn't split into three independently-versioned projects yet.
        # PKGBUILD works around that by installing the one wheel three times
        # and pruning two-thirds of each copy, because pacman refuses to let
        # two packages own the same file. Nix has no such constraint --
        # every derivation gets its own store path -- so there's nothing to
        # work around: one derivation, with `withGui` deciding whether PyQt6
        # (and the desktop entry/icon/udev rule) comes along, is the real
        # shape of the thing here.
        mkG7ctl =
          { withGui }:
          py.buildPythonApplication {
            pname = if withGui then "g7ctlc" else "g7ctl";
            inherit version;
            pyproject = true;

            src = ./.;

            build-system = [ py.setuptools ];
            dependencies = [ py.pyusb ] ++ pkgs.lib.optional withGui py.pyqt6;

            # PyQt6 here always, not just when withGui -- PKGBUILD's own
            # checkdepends does the same for both its split packages, and
            # for real reason, not just habit: confirmed by testing this
            # flake directly, at least one GUI test module's setUpClass
            # (tests/test_gui_watcher.py) calls QApplication.instance()
            # unconditionally rather than skip-guarding it, so the suite
            # errors rather than skips without PyQt6 present. No hardware
            # involved either way -- every write goes to a fake session
            # that records calls.
            nativeCheckInputs = [ py.pyqt6 ];
            checkPhase = ''
              runHook preCheck
              python -m unittest discover -s tests -t . -q
              runHook postCheck
            '';

            postInstall =
              ''
                # pyproject.toml declares both entry points unconditionally
                # (console_scripts and gui_scripts aren't extras-gated), so
                # buildPythonApplication wraps both regardless of withGui.
                # Confirmed by testing this flake directly: the g7ctl
                # (withGui = false) build's leftover bin/g7ctlc wrapper runs
                # and fails with ModuleNotFoundError: PyQt6, since that
                # closure never has it. Prune the one each build doesn't
                # own, same as packaging/PKGBUILD's package_g7ctl() and
                # package_g7ctlc() each do to the other's binary.
              ''
              + (if withGui then ''rm -f "$out/bin/g7ctl" "$out/bin/.g7ctl-wrapped"'' else ''rm -f "$out/bin/g7ctlc" "$out/bin/.g7ctlc-wrapped"'')
              + ''

                # Shipped by both builds, matching how the Arch package
                # bundles it with python-pyg7 (the dependency common to
                # g7ctl and g7ctlc) rather than only the GUI one -- raw USB
                # access matters for a headless/scripted CLI too.
                # Registered at the path services.udev.packages expects
                # (see this flake's nixosModules.default below), so this
                # takes effect without a manual "Running without root" step
                # on NixOS.
                install -Dm644 udev/61-g7ctl.rules \
                  "$out/lib/udev/rules.d/61-g7ctl.rules"
              ''
              + pkgs.lib.optionalString withGui ''
                # packaging/g7ctlc.desktop hardcodes a checkout path in its
                # Exec=/Path=/Icon= lines on purpose (see README.md "GUI") --
                # wrong for an installed closure, so rewrite just those
                # three lines the same way packaging/PKGBUILD does, rather
                # than keeping a second copy of this file here.
                install -Dm644 g7ctlc/assets/icon_black.png \
                  "$out/share/icons/hicolor/512x512/apps/g7ctlc.png"
                sed -e 's|^Exec=.*|Exec=g7ctlc|' \
                    -e 's|^Icon=.*|Icon=g7ctlc|' \
                    -e '/^Path=/d' \
                    -e '/^#/d' \
                    packaging/g7ctlc.desktop \
                    > g7ctlc.desktop
                install -Dm644 g7ctlc.desktop "$out/share/applications/g7ctlc.desktop"
              '';

            meta = {
              description = "Configure a GameSir G7 Pro controller on Linux, without Windows or the Nexus app";
              homepage = "https://github.com/questionablesyntax/g7ctl";
              # The distribution as a whole is GPL-3.0-or-later (it contains
              # the GPL-licensed GUI); pyg7/ alone is separately
              # Apache-2.0 -- see README.md "License". One derivation here,
              # so one license, same as packaging/PKGBUILD's own g7ctl/g7ctlc
              # sub-packages (as opposed to its python-pyg7 one).
              license = pkgs.lib.licenses.gpl3Plus;
              platforms = pkgs.lib.platforms.linux;
              mainProgram = if withGui then "g7ctlc" else "g7ctl";
            };
          };
      in
      {
        packages = {
          g7ctl = mkG7ctl { withGui = false; }; # library + CLI only, no PyQt6
          g7ctlc = mkG7ctl { withGui = true; }; # + GUI, desktop entry, icon, udev rule
          default = self.packages.${system}.g7ctlc;
        };

        apps = {
          g7ctl = flake-utils.lib.mkApp { drv = self.packages.${system}.g7ctl; };
          g7ctlc = flake-utils.lib.mkApp { drv = self.packages.${system}.g7ctlc; };
          default = self.apps.${system}.g7ctlc;
        };

        checks.default = self.packages.${system}.g7ctlc;

        devShells.default = pkgs.mkShell {
          packages = [
            (python3.withPackages (ps: [
              ps.pyusb
              ps.pyqt6
            ]))
            pkgs.ruff
          ];
        };
      }
    )
    // {
      # Not part of eachDefaultSystem -- a NixOS module is system-agnostic
      # until it's imported into an actual configuration. Registers the
      # udev rule the way `services.udev.packages` expects: without this,
      # `environment.systemPackages` alone gets you the binaries but NOT
      # uaccess on the USB device, the same gap README.md's "Running
      # without root" section exists to cover by hand on other distros.
      nixosModules.default =
        { config, pkgs, ... }:
        {
          services.udev.packages = [ self.packages.${pkgs.system}.g7ctlc ];
        };
    };
}
