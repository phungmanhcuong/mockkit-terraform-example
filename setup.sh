#!/bin/bash
# Downloads the providers once, for all examples. One after the other: two downloads into one cache disturb each other.
set -e
cd "$(dirname "$0")"
export TF_PLUGIN_CACHE_DIR="${TF_PLUGIN_CACHE_DIR:-$PWD/.providers}" TF_PLUGIN_CACHE_MAY_BREAK_DEPENDENCY_LOCK_FILE=1
mkdir -p "$TF_PLUGIN_CACHE_DIR"
for d in 0[1-5]-*/ 06-with-pytest/infrastructure/ pipeline-rights/[01]*/; do
  echo "$d"
  (cd "$d" && "${MOCKKIT_TERRAFORM_BIN:-terraform}" init -input=false >/dev/null)
done
