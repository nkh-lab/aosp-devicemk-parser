#!/usr/bin/env bash
# Generates .vscode/aosp.env: a snapshot of the environment produced by
#   . build/envsetup.sh && lunch <target>
# which launch.json loads via "envFile" before starting the debuggee.
#
# Re-run this whenever you switch lunch targets or update the AOSP tree.
#
# Usage: .vscode/gen_aosp_env.sh [aosp_root] [lunch_target] [out_file]

# NOTE: no `set -u` — AOSP's build/envsetup.sh relies on unset variables.
set -eo pipefail

script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

aosp_root=${1:-/home/mykola/Projects/8255-anole/android}
lunch_target=${2:-gen4_gvm_gy-userdebug}
out_file=${3:-$script_dir/aosp.env}

tmp_before=$(mktemp)
tmp_after=$(mktemp)
trap 'rm -f "$tmp_before" "$tmp_after"' EXIT

env -0 > "$tmp_before"

cd "$aosp_root"
. build/envsetup.sh
lunch "$lunch_target" > /dev/null

env -0 > "$tmp_after"

# Emit only the variables created or changed by envsetup + lunch.
declare -A before_map
while IFS= read -r -d '' kv; do
    before_map["${kv%%=*}"]="${kv#*=}"
done < "$tmp_before"

: > "$out_file"
while IFS= read -r -d '' kv; do
    name="${kv%%=*}"
    value="${kv#*=}"
    if [[ "${before_map[$name]+set}" != set || "${before_map[$name]}" != "$value" ]]; then
        # Escape for .env (dotenv) quoting rules.
        value=${value//\\/\\\\}
        value=${value//\"/\\\"}
        value=${value//$'\n'/\\n}
        printf '%s="%s"\n' "$name" "$value" >> "$out_file"
    fi
done < "$tmp_after"

echo "Wrote $(wc -l < "$out_file") vars to $out_file (lunch: $lunch_target)"
