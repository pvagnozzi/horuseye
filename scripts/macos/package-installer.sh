#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

print_help() {
  cat <<'EOF'
SYNOPSIS
  package-installer.sh --binary <path> --version <x.y.z> --output-dir <path>

DESCRIPTION
  Build a macOS setup bundle from a PyInstaller binary.
EOF
}

binary=""
version=""
output_dir=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --binary) binary="${2:-}"; shift 2 ;;
    --version) version="${2:-}"; shift 2 ;;
    --output-dir) output_dir="${2:-}"; shift 2 ;;
    -h|--help) print_help; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; print_help; exit 2 ;;
  esac
done

if [[ -z "${binary}" || -z "${version}" || -z "${output_dir}" ]]; then
  print_help
  exit 2
fi
if [[ ! -f "${binary}" ]]; then
  echo "Binary not found: ${binary}" >&2
  exit 1
fi

bundle_root="${output_dir}/edge-vision-setup-macos"
mkdir -p "${bundle_root}/usr/local/bin"
cp "${binary}" "${bundle_root}/usr/local/bin/edge-vision"
chmod +x "${bundle_root}/usr/local/bin/edge-vision"

pkg_path="${output_dir}/edge-vision-setup-macos-v${version}.pkg"
if command -v pkgbuild >/dev/null 2>&1; then
  pkgbuild \
    --root "${bundle_root}" \
    --identifier "com.pvagnozzi.edgevision" \
    --version "${version}" \
    "${pkg_path}"
  echo "Installer package created: ${pkg_path}"
else
  tarball="${output_dir}/edge-vision-setup-macos-v${version}.tar.gz"
  tar -czf "${tarball}" -C "${bundle_root}" .
  echo "pkgbuild not available; fallback bundle created: ${tarball}"
fi

