# Orre Launcher SDK changelog

## 1.0.0 (in beta)

### 1.0.0-beta.4

- Declare game function overrides in `wraps`. The build checks compiled wrappers against the selected game's functions and rejects conflicts with the engine.
- Keep Beta 2 and Beta 3 campaigns on their existing pins. The SDK uses the launcher's updated engine with Windows startup and linking fixes.
- Let a game ask for the Vulkan renderer and a scene light with the optional `graphics` field. Both stay off for every other game.

### 1.0.0-beta.3

- Set optional `logo` and `background` PNG paths in `orre.json` for Orre Expanded. Validation checks the images and packaging includes the committed files.
- Create XD or Colosseum projects pinned to Beta 3 and keep using existing Beta 2 projects without editing their manifests.
- Follow the [adventure publishing guide](docs/RELEASING.md#publish-a-campaign-update) to offer every commit on `main` through Beta and numbered releases through Stable.

### 1.0.0-beta.2

- Create a Colosseum project with `./orre init --engine colosseum ../my-quest`. The default starter still targets XD.
- Keep the build and launch commands in the SDK. Generated projects no longer contain a shell entry point, startup scripts or their own SDK copy.
- Register one game with XD using a versioned C interface, named levels and optional engine callbacks. Reject unrecognized files, links and manifest commands.
- Pass the campaign folder to the SDK command for validation, building, playing and packaging. Beta 1 projects need migration.

### 1.0.0-beta.1

- Create an independent XD campaign with `./orre init` and verify its manifest offline.
- Pin the SDK release in each project and check it against the bundled tools before building or playing.
- Build locally using a pinned engine and toolchain, with incremental compilation and a separate save profile for each project.
- Package committed campaign source for review and distribution. The SDK license stays separate from the campaign license.
