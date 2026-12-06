#!/usr/bin/env bash
set -e -o pipefail

: "${USAGE_HELP:="Usage: release.sh [help|major|minor|patch]"}"

function undo() {
  if [[ -n "${TAGGED}" ]]; then git tag -d "v${VERSION}" >/dev/null || true; fi
  if [[ -n "${COMMITTED}" ]]; then git reset --quiet --soft HEAD~1 || true; fi
  if [[ -n "${STAGED}" ]]; then git reset --quiet -- pyproject.toml uv.lock || true; fi
  cp "${BACKUP}/pyproject.toml" "${BACKUP}/uv.lock" .
  rm -Rf "${BACKUP}"
}

# The newest release workflow run so far. The run the pushed tag starts is the
# first one after it.
function last_run() {
  gh run list --workflow release.yaml --limit 100 --json databaseId --jq 'map(.databaseId) | max // 0'
}

# Waits for GitHub to create the release workflow run that EVENT started for
# COMMIT after run AFTER, then follows it until it finishes. Fails when the
# run fails.
function watch_run() {
  local EVENT="${1}" COMMIT="${2}" AFTER="${3}" RUN=""
  for _ in {1..30}; do
    RUN=$(gh run list --workflow release.yaml --commit "${COMMIT}" --event "${EVENT}" --json databaseId \
      --jq "map(select(.databaseId > ${AFTER})) | min_by(.databaseId) | .databaseId // empty")
    if [[ -n "${RUN}" ]]; then break; fi
    sleep 2
  done
  if [[ -z "${RUN}" ]]; then
    echo "Could not find the release workflow run. List the runs with: gh run list --workflow release.yaml"
    return 1
  fi
  gh run watch "${RUN}" --exit-status
}

if [[ ${#@} -lt 1 ]]; then
  echo "${USAGE_HELP}"
  exit 0
fi

BUMP=""
for ARG in "${@}"; do
  case "${ARG}" in
  help | -h | --help)
    echo "${USAGE_HELP}"
    exit 0
    ;;
  major | minor | patch)
    BUMP="${ARG}"
    ;;
  *)
    echo "Unknown argument: ${ARG}"
    echo "${USAGE_HELP}"
    exit 1
    ;;
  esac
done

if ! git diff --quiet HEAD -- . ':(exclude)release.sh' ':(exclude)uv.lock'; then
  echo "Cannot proceed, there are uncommitted changes."
  echo "${USAGE_HELP}"
  exit 1
fi

if [[ -z "${BUMP}" ]]; then
  echo "Select one of: major, minor, patch"
  echo "${USAGE_HELP}"
  exit 1
fi

! gh auth status >/dev/null && exit 1

git fetch --quiet
BEHIND=$(git rev-list --count "HEAD..@{upstream}")
if [[ "${BEHIND}" -ne 0 ]]; then
  echo "Cannot proceed, the branch is behind its upstream."
  exit 1
fi

BRANCH=$(git branch --show-current)
if [[ "${BRANCH}" != "main" ]]; then
  echo "Cannot proceed, the branch is not 'main'."
  exit 1
fi

STAGED=""
COMMITTED=""
TAGGED=""
BACKUP=$(mktemp -d)
cp pyproject.toml uv.lock "${BACKUP}/"
# Set only once there is a backup to restore: undo on an earlier exit would
# copy from an empty path and turn every early exit into a failure.
trap undo EXIT

VERSION=$(uv version --short --bump "${BUMP}")
export VERSION
[[ -d ./dist ]] && rm -vRf ./dist
uv build

git add pyproject.toml uv.lock
STAGED=1
git commit -m "release version ${VERSION}"
COMMITTED=1
git tag -sa "v${VERSION}" -m "pypi version release v${VERSION}"
TAGGED=1

AFTER=$(last_run)

git push --atomic origin "${BRANCH}" "refs/tags/v${VERSION}"

trap - EXIT
rm -Rf "${BACKUP}"

echo "Pushed v${VERSION}. Following the release workflow; approve the pypi deployment on GitHub if it asks."
if ! watch_run push "$(git rev-parse HEAD)" "${AFTER}"; then
  echo "Version ${VERSION} is tagged and pushed, but its release workflow did not finish."
  echo "Fix the cause, then re-run the failed jobs with: gh run rerun --failed"
  echo "Do not run this script again for this version."
  exit 1
fi

echo "Done publishing ${VERSION}."
