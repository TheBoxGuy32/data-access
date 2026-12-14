#!/bin/bash
# keystore.sh - keep data-source API keys in the macOS login Keychain.
#
# The key is typed or pasted by a person at a hidden prompt. It never appears
# on screen, in the shell history, in the process list or in any file.
#
#   keystore.sh set NAME       prompt for a key and store it (replaces an old one)
#   keystore.sh check NAME     say "found, N characters" or "not found"; never prints the key
#   keystore.sh delete NAME    remove the key (asks first)
#   keystore.sh list           list the names stored by this tool (no keys)
#
# NAME is a short source id such as opentopography or api-data-gov
# (letters, digits, dot, dash, underscore). Items are stored as generic
# passwords with service "data-access.NAME" and account "data-access".
#
# Projects read a key at run time with scripts/dakit.py (get_key) or with:
#   security find-generic-password -s data-access.NAME -a data-access -w
set -euo pipefail

PREFIX="data-access."
ACCOUNT="data-access"

die() { echo "keystore: $*" >&2; exit 1; }

[ "$(uname)" = "Darwin" ] || die "macOS only (uses the login Keychain). On other systems use the .env fallback; see references/keys.md."

usage() { sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }

valid_name() {
  [[ "$1" =~ ^[A-Za-z0-9._-]{1,64}$ ]] || die "bad NAME '$1' (letters, digits, . _ - only)"
}

cmd="${1:-}"; name="${2:-}"

case "$cmd" in
  set)
    valid_name "$name"
    [ -t 0 ] || die "run this in a Terminal window: the key must be pasted by a person, not piped in."
    printf 'Paste the key for %s and press Return (nothing will show): ' "$name" >&2
    IFS= read -rs key; echo >&2
    [ -n "$key" ] || die "nothing pasted; nothing stored."
    # Keys go to `security` on stdin (interactive mode), never as an argument,
    # so they never show in the process list. Refuse characters that would
    # break the quoting rather than escape them.
    case "$key" in
      *'"'*|*'\'*|*$'\n'*|*$'\r'*) unset key; die "the key contains a quote, backslash or line break; store it by hand with Keychain Access." ;;
    esac
    key="${key#"${key%%[![:space:]]*}"}"; key="${key%"${key##*[![:space:]]}"}"   # trim spaces from a sloppy paste
    printf 'add-generic-password -U -s "%s" -a "%s" -l "data-access: %s" -j "API key stored by data-access keystore.sh" -w "%s"\n' \
      "$PREFIX$name" "$ACCOUNT" "$name" "$key" | security -i >/dev/null
    n=${#key}; unset key
    echo "stored: $name ($n characters) in the login Keychain."
    ;;
  check)
    valid_name "$name"
    if v=$(security find-generic-password -s "$PREFIX$name" -a "$ACCOUNT" -w 2>/dev/null); then
      echo "found, ${#v} characters"; unset v
    else
      echo "not found"; exit 1
    fi
    ;;
  delete)
    valid_name "$name"
    [ -t 0 ] || die "run this in a Terminal window."
    read -rp "Delete the stored key for $name? Type yes: " ans
    [ "$ans" = "yes" ] || die "not deleted."
    security delete-generic-password -s "$PREFIX$name" -a "$ACCOUNT" >/dev/null && echo "deleted: $name"
    ;;
  list)
    security dump-keychain 2>/dev/null \
      | sed -n 's/^ *"svce"<blob>="'"${PREFIX//./\\.}"'\(.*\)"$/\1/p' | sort -u
    ;;
  *) usage ;;
esac
