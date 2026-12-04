#!/usr/bin/env bash
set -e -o pipefail

: "${PYPI_REPO:=test}" # or main
: "${USAGE_HELP:="Usage: release.sh [help|major|minor|patch]"}"

if echo "$@" | grep -q -- 'help' || [[ ${#@} -lt 1 ]]; then
  echo "${USAGE_HELP}"
  exit 0
fi

if ! git diff --quiet HEAD -- . ':(exclude)release.sh' ':(exclude)uv.lock'; then
  echo "Cannot proceed, there are uncommitted changes."
  echo "${USAGE_HELP}"
  exit 1
fi

if ! echo "$1" | grep -qE "major|minor|patch"; then
  echo "Select one of: major, minor, patch"
  echo "${USAGE_HELP}"
  exit 1
fi

case "${PYPI_REPO}" in
  main) PYPI_PUBLISH_URL="https://upload.pypi.org/legacy/" ;;
  test) PYPI_PUBLISH_URL="https://test.pypi.org/legacy/" ;;
  *)
    echo "PYPI_REPO must be one of: test, main"
    echo "${USAGE_HELP}"
    exit 1
    ;;
esac

! gh auth status >/dev/null && exit 1

export PYPI_REPO_USER="PYPI_${PYPI_REPO^^}_USER"
export PYPI_REPO_AUTH="PYPI_${PYPI_REPO^^}_AUTH"
if [[ -z "${!PYPI_REPO_USER}" || -z "${!PYPI_REPO_AUTH}" ]]; then
  echo "You must set environment variable ${PYPI_REPO_USER} and ${PYPI_REPO_AUTH}"
  echo "${USAGE_HELP}"
  exit 1
fi

# The version bump is kept only once a main release is published. A test
# release, or a failure before that point, leaves the files as they were.
BACKUP=$(mktemp -d)
cp pyproject.toml uv.lock "${BACKUP}/"
restore() {
  cp "${BACKUP}/pyproject.toml" "${BACKUP}/uv.lock" .
  rm -Rf "${BACKUP}"
}
trap restore EXIT

VERSION=$(uv version --short --bump "${1}")
export VERSION

[[ -d ./dist ]] && rm -vRf ./dist

uv build

# A published version cannot be replaced, so the upload comes before the
# commit, the tag, and the GitHub release that announce it.
uv publish --publish-url "${PYPI_PUBLISH_URL}" --token "${!PYPI_REPO_AUTH}"

if [[ "${PYPI_REPO}" == "main" ]]; then
  trap - EXIT
  rm -Rf "${BACKUP}"

  git add pyproject.toml uv.lock
  git commit -m "release version ${VERSION}"
  git push
  git tag -sa "v${VERSION}" -m "pypi version release v${VERSION}"
  git push origin "v${VERSION}"
  gh release create "v${VERSION}" ./dist/* --generate-notes
fi

echo "Done publishing ${VERSION}."