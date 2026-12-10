#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
  '') opciones_chromium=() ;;
  --con-dependencias) opciones_chromium=(--with-deps) ;;
  *) printf 'Uso: bash verificar-ubuntu.sh [--con-dependencias]\n' >&2; exit 2 ;;
esac

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

version_uv=0.13.9
directorio_linux="${XDG_DATA_HOME:-$HOME/.local/share}/bolivar-en-cifras"
directorio_uv="$directorio_linux/uv-$version_uv"
uv="$directorio_uv/uv"

if [[ ! -x "$uv" ]]; then
  instalador=$(mktemp)
  trap 'rm -f -- "$instalador"' EXIT
  curl --fail --silent --show-error --location \
    "https://astral.sh/uv/$version_uv/install.sh" --output "$instalador"
  UV_UNMANAGED_INSTALL="$directorio_uv" sh "$instalador"
fi

# Cada copia del proyecto tiene su propio entorno en el disco de Linux.
huella=$(printf '%s' "$PWD" | sha256sum)
export UV_PROJECT_ENVIRONMENT="$directorio_linux/entornos/${huella%% *}"

"$uv" sync --locked --managed-python
"$uv" run --locked bolivar validar
"$uv" run --locked bolivar compilar
"$uv" run --locked playwright install "${opciones_chromium[@]}" chromium
"$uv" run --locked pytest -q
