# scripts/env.sh — source this, do not run it.
# Exports the Aleph API key from the macOS Keychain. The key never goes to a file.
# Keychain item: service "vulcan-aleph", account "TYK_KEY".
if [ -z "${ALEPH_API_KEY:-}" ]; then
  ALEPH_API_KEY="$(security find-generic-password -s vulcan-aleph -a TYK_KEY -w)" || {
    echo "env.sh: cannot read Keychain item vulcan-aleph (account TYK_KEY)" >&2
    return 1
  }
  export ALEPH_API_KEY
fi
export ALEPH_BASE_URL="https://inference.vulcan.alliancecan.ca/v1"
