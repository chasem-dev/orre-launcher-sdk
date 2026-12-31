#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tag=${1:?usage: tools/check-version.sh vX.Y.Z or vX.Y.0-beta.N}
version=$(cat src/orre-sdk/VERSION)
# The CLI can accept older compatible projects. The starter must use this tag.
./orre validate
python3 -c 'import json, sys
with open("orre.json", encoding="utf-8") as manifest:
    if json.load(manifest)["sdkRelease"] != sys.argv[1]:
        sys.exit("Update the starter sdkRelease to " + sys.argv[1])' "$version"
[[ "$tag" == "v$version" && "$(./orre --version)" == "Orre Launcher SDK $version" ]] ||
    { echo "Tag $tag does not match SDK $version" >&2; exit 1; }
heading="## $version"
if [[ $version == *-beta.* ]]; then
    heading="### $version"
    grep -Fxq "## ${version%-beta.*} (in beta)" CHANGELOG.md
fi
grep -Fxq "$heading" CHANGELOG.md || { echo "Missing changelog entry for $version" >&2; exit 1; }
grep -Fq -- "--branch $tag " README.md || { echo "Update the README clone command to $tag" >&2; exit 1; }
echo "$tag matches the CLI, starter, changelog and README"
