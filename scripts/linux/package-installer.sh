#!/usr/bin/env bash
# Copyright (c) Piergiorgio Vagnozzi
# Licensed under the MIT License.

set -euo pipefail

print_help() {
  cat <<'EOF'
SYNOPSIS
  package-installer.sh --binary <path> --version <x.y.z> --output-dir <path>

DESCRIPTION
  Build a Linux setup bundle from a PyInstaller binary.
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

bundle_root="${output_dir}/edge-vision-setup-linux"
mkdir -p "${bundle_root}/bin"
cp "${binary}" "${bundle_root}/bin/edge-vision"
chmod +x "${bundle_root}/bin/edge-vision"

cat > "${bundle_root}/setup.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
target_dir="/opt/edge-vision"
sudo mkdir -p "${target_dir}"
sudo cp -f "${BASH_SOURCE%/*}/bin/edge-vision" "${target_dir}/edge-vision"
sudo chmod +x "${target_dir}/edge-vision"
echo "Edge Vision installed in ${target_dir}"
EOF
chmod +x "${bundle_root}/setup.sh"

tarball="${output_dir}/edge-vision-setup-linux-v${version}.tar.gz"
tar -czf "${tarball}" -C "${bundle_root}" .
echo "Installer bundle created: ${tarball}"

