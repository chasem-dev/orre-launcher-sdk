# Releasing the Orre Launcher SDK

Like [sms-mod-sdk](https://github.com/chasem-dev/sms-mod-sdk), the SDK uses `vX.Y.Z` for stable releases and `vX.Y.0-beta.N` for numbered prereleases. The first beta is `v1.0.0-beta.1`. Beta tags are opt-in. GitHub keeps the most recent stable release as Latest.

## Compatibility

- A major version changes the launcher contract. Coordinate a new major with the launcher before publishing campaigns that require it.
- A minor version adds compatible features. Test those features in numbered betas before declaring them stable. A feature introduced in beta may change in the next beta.
- A patch fixes the existing recipe, tools or documentation.
- A managed campaign pins the SDK version in its manifest. The launcher bundles the runtime from the matching SDK release. Changes to the recipe require a launcher update.

## Cut a release

1. Update `src/orre-sdk/VERSION` and the starter's `sdkRelease` without the leading `v`. Keep the starter campaign's own `version` independent. Update the example clone command in the README.
2. Record the changes in `CHANGELOG.md`. Use a heading such as `### 1.1.0-beta.1` under `## 1.1.0 (in beta)`. For a stable release, consolidate the beta notes under `## 1.1.0`.
3. Run the tests and check the tag before pushing. For example, for a new beta run the following from a clean checkout of the reviewed commit on main.

```sh
tag=v1.1.0-beta.1
python3 -B -m unittest discover -s src/orre-sdk/tests
tools/check-version.sh "$tag"
git tag "$tag"
git push origin "$tag"
```

The tag workflow checks the version and runs the offline tests on Linux and macOS. Only a successful run publishes the SDK source archive, SHA-256 checksum and changelog link. Never move a published tag. Cut another beta or patch for corrections.

## Update a campaign

Install the reviewed SDK alongside the project. Register a game in `src/game.c`. Move additional headers to `src/game` and declared data to `src/assets`. Remove the old project SDK, shell scripts and command wrappers. Set `recipe` to `game`, update `sdkRelease` and validate from the SDK folder. Review and test before publishing a new project commit. Keep the same ID and engine to preserve the player’s save profile.

## Publish a campaign update

The launcher team must first approve your public repository, campaign ID, engine and channel. Approval trusts future compatible releases to run native code on players’ computers. Protect the publishing branch and review each release.

1. Set the campaign’s `version` in `orre.json` to a higher three-part number, for example `1.2.3`. Keep `sdkVersion` and `sdkRelease` tied to the SDK you use.
2. Run `./orre validate ../my-quest`, build and test your campaign, then commit the manifest with the source.
3. For the default stable channel, publish a GitHub or GitLab release tagged `v1.2.3` at that commit. The version must match the manifest. Drafts, prereleases and tags without a published release are skipped.
4. Open Orre Expanded and refresh. The launcher reads the manifest at the published commit. A compatible update needs no launcher release.

For projects registered on the Beta channel, publish a release tagged `beta-<full 40-character commit SHA>` at that same commit instead. A newer published Beta can deliver a fix with the same campaign version. Shadow Legacy automates this from `main`, including changes to `orre.json` alone.
