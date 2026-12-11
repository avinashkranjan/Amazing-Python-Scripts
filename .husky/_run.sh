# Shared helper for the hooks in this folder (sourced, not executed):
# finds a Python 3.8+ interpreter and runs a hook script from tools/hooks/.
aps_python() {
  for candidate in python3 python py; do
    if command -v "$candidate" >/dev/null 2>&1 &&
       "$candidate" -c 'import sys; sys.exit(sys.version_info < (3, 8))' 2>/dev/null; then
      echo "$candidate"
      return 0
    fi
  done
  return 1
}

run_hook() {
  if [ -n "$SKIP_HOOKS" ]; then exit 0; fi
  hook_script="$1"
  shift
  PY=$(aps_python) || { echo "⚠️  Python 3.8+ not found; skipping $hook_script."; exit 0; }
  exec "$PY" "tools/hooks/$hook_script" "$@"
}
