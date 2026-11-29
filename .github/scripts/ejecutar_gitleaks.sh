#!/usr/bin/env bash
# Descarga el binario oficial de gitleaks, verifica su suma SHA-256
# y recorre el árbol de trabajo. Si hay una rama por defecto remota,
# también revisa solo los commits nuevos respecto a ella.
# No recorre todo el historial: pueden quedar residuales anteriores
# hasta que se autorice su limpieza.
# Uso (en la raíz del repo, con historial completo):
#   bash .github/scripts/ejecutar_gitleaks.sh
set -euo pipefail

GITLEAKS_VERSION="8.30.1"
# Suma publicada en gitleaks_8.30.1_checksums.txt para linux_x64.tar.gz
GITLEAKS_TARBALL_SHA256="551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb"
ARCHIVE="gitleaks_${GITLEAKS_VERSION}_linux_x64.tar.gz"
URL="https://github.com/gitleaks/gitleaks/releases/download/v${GITLEAKS_VERSION}/${ARCHIVE}"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "${WORKDIR}"' EXIT

curl --fail --silent --show-error --location "${URL}" -o "${WORKDIR}/${ARCHIVE}"
echo "${GITLEAKS_TARBALL_SHA256}  ${WORKDIR}/${ARCHIVE}" | sha256sum --check --strict
tar -xzf "${WORKDIR}/${ARCHIVE}" -C "${WORKDIR}" gitleaks
chmod 0755 "${WORKDIR}/gitleaks"

"${WORKDIR}/gitleaks" version
"${WORKDIR}/gitleaks" dir --redact --verbose --no-banner .

DEFAULT_BRANCH=""
if git rev-parse --verify origin/main >/dev/null 2>&1; then
  DEFAULT_BRANCH="origin/main"
elif git rev-parse --verify origin/master >/dev/null 2>&1; then
  DEFAULT_BRANCH="origin/master"
fi

if [[ -n "${DEFAULT_BRANCH}" ]]; then
  if [[ "$(git rev-list --count "${DEFAULT_BRANCH}"..HEAD)" -gt 0 ]]; then
    "${WORKDIR}/gitleaks" git --redact --verbose --no-banner --log-opts="${DEFAULT_BRANCH}..HEAD"
  fi
fi
