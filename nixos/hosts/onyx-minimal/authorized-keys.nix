# UNVERIFIED / NOT BUILT / NOT FLASHABLE
# Forwarding layer only (2026-12-25): single source of truth is
# authorized-keys.txt (KEY_INJECTION_2026-12-24.md). Do not add keys here.
let
  lines = builtins.filter (l: l != "" && builtins.substring 0 1 l != "#")
    (builtins.filter builtins.isString
      (builtins.split "\n" (builtins.readFile ./authorized-keys.txt)));
in
lines
