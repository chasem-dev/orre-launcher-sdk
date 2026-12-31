# Orre Launcher SDK changelog

## 1.0.0 (in beta)

### Unreleased

- Set optional `logo` and `background` PNG paths in `orre.json` for Orre Expanded. Validation checks the images and packaging includes the committed files.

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
