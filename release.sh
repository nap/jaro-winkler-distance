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

if [[ "${PYPI_REPO}" == "main" ]]; then
  # The release is pushed after the upload, which cannot be undone. Make sure
  # that push can succeed before anything is published.
  git fetch --quiet
  BEHIND=$(git rev-list --count "HEAD..@{upstream}")
  if [[ "${BEHIND}" -ne 0 ]]; then
    echo "Cannot proceed, the branch is behind its upstream."
    echo "${USAGE_HELP}"
    exit 1
  fi
fi

# Until the upload succeeds nothing leaves this machine, and a failure leaves
# the repository as it was: the release commit and tag are local, and are
# undone along with the version bump. A test release ends the same way.
STAGED=""
COMMITTED=""
TAGGED=""
BACKUP=$(mktemp -d)
cp pyproject.toml uv.lock "${BACKUP}/"
undo() {
  if [[ -n "${TAGGED}" ]]; then git tag -d "v${VERSION}" >/dev/null || true; fi
  if [[ -n "${COMMITTED}" ]]; then git reset --quiet --soft HEAD~1 || true; fi
  if [[ -n "${STAGED}" ]]; then git reset --quiet -- pyproject.toml uv.lock || true; fi
  cp "${BACKUP}/pyproject.toml" "${BACKUP}/uv.lock" .
  rm -Rf "${BACKUP}"
}
trap undo EXIT

VERSION=$(uv version --short --bump "${1}")
export VERSION

[[ -d ./dist ]] && rm -vRf ./dist

uv build

if [[ "${PYPI_REPO}" == "main" ]]; then
  git add pyproject.toml uv.lock
  STAGED=1
  git commit -m "release version ${VERSION}"
  COMMITTED=1
  git tag -sa "v${VERSION}" -m "pypi version release v${VERSION}"
  TAGGED=1
fi

uv publish --publish-url "${PYPI_PUBLISH_URL}" --token "${!PYPI_REPO_AUTH}"

if [[ "${PYPI_REPO}" == "main" ]]; then
  # The version is public from here on and cannot be published again.
  unfinished() {
    echo "Version ${VERSION} is published, but its release is incomplete."
    echo "Push the commit and the v${VERSION} tag, then create the GitHub release by hand."
    echo "Do not run this script again for this version."
  }
  trap unfinished EXIT
  rm -Rf "${BACKUP}"

  git push
  git push origin "v${VERSION}"
  gh release create "v${VERSION}" ./dist/* --generate-notes
  trap - EXIT
fi

echo "Done publishing ${VERSION}."