# Orre Launcher SDK

Register, build and package a game on the XD or Colosseum engine for [Orre Launcher](https://github.com/chasem-dev/orre-launcher). This repository includes the `orre` command, both build recipes and a working starter. You can create a project without downloading Shadow Legacy or installing the launcher.

## Create your first campaign

Start with Git, Bash and Python 3. Run these commands in a directory where you want both the SDK and your new project.

```sh
git clone --branch v1.0.0-beta.4 --depth 1 https://github.com/chasem-dev/orre-launcher-sdk.git
cd orre-launcher-sdk
./orre init ../my-quest
./orre validate ../my-quest
```

Choose a new directory with a lowercase name, using hyphens between words. The directory name becomes the project ID. Keep the SDK in its own directory. Run the commands below from that trusted SDK checkout. A generated campaign contains its manifest, source and assets. It has no build scripts, run scripts or SDK copy.

To target Colosseum instead, run `./orre init --engine colosseum ../my-quest` for a new project. Supply a US revision 0 disc at `../my-quest/discs/GC6E01.iso` or set `ORRE_COLOSSEUM`. This target has its own executable and profile. See [registration and supported callbacks](docs/REGISTERING_GAMES.md).

### Build and play

Install the [platform tools](src/orre-sdk/README.md#build-tools) and supply the disc for the selected engine. For the default XD target, use your own US Pokémon XD disc image. Put it at `../my-quest/discs/GXXE01.iso` or set `ORRE_XD` to its absolute path.

```sh
./orre check ../my-quest
./orre build ../my-quest
./orre play ../my-quest
```

The first build downloads the pinned engine and tools. The starter registers its title and keeps normal gameplay. Your compiled game lives under `preview/` and your save profile defaults to `~/.local/share/my-quest-<engine>`.

### Make it yours

Follow [Registering a game](docs/REGISTERING_GAMES.md) for the versioned C interface, level loading, battle returns, rendering and publication.

| File | What to change |
| --- | --- |
| [orre.json](orre.json) | Set the display name, version, status, required images and generated files. Keep the ID stable across releases. |
| [src/game.c](src/game.c) | Register one game with a table of level IDs and engine callbacks. Keep additional headers in `src/game/`. |
| `src/assets/` | Supply ordinary `.png`, `.bin`, `.dat` or `.rgba` files. Declare them under `assets/` in the manifest's `outputs`. |

The SDK controls the compiler, engine, build steps and launch command. A campaign cannot provide an installer, shell hook, alternate toolchain or launch command. The compiled game runs native code with your permissions. Review the exact source before building or playing it. Keep local build directories and toolchains under your own control.

### Shelf artwork

Use [SDK Beta 3](https://github.com/chasem-dev/orre-launcher-sdk/releases/tag/v1.0.0-beta.3) to validate and package optional artwork for Orre Expanded. New projects use `1.0.0-beta.4`.

Add either or both fields at the top level of `orre.json`, alongside `name` and `version`.

```json
{
  "logo": "art/logo.png",
  "background": "art/background.png"
}
```

- A wide transparent **logo** works well for the title and the disc label.
- A landscape **background** fills the Play screen and the disc. Keep important details away from the edges, which may be cropped.
- Use repository-relative PNG paths with forward slashes, letters, numbers, underscores and hyphens. Each path can be up to 160 characters. Each PNG can be up to 8 MiB and 4096 pixels per side.
- Put the images in `art/` at the project root and commit them with the manifest. Shelf images need no entry in `outputs`. Run `./orre validate ../my-quest` to check the files. The SDK includes the declared images in `./orre package`.

Both curated and personal GitHub adventures load images from the selected commit. Beta picks up new artwork on `main`. Stable picks it up with the next numbered release. The launcher keeps the default title or background if an image is unavailable.

### Share a project

Commit your campaign to Git. Run `./orre package ../my-quest` from the SDK to export the committed project. Only share source and assets you can distribute. Players provide the required game images.

Launcher maintainers review and register public repositories for Orre Expanded. Once approved, a campaign can [publish updates](docs/RELEASING.md#publish-a-campaign-update) from its own repository. Stable follows published releases and Beta follows every commit on `main`. The launcher ships its own reviewed copy of the [SDK runtime](src/orre-sdk/README.md).

## Versions

**Upgrading from Beta 1?** Beta 2 moves build and launch commands into the SDK. Follow the [campaign migration steps](docs/RELEASING.md#update-a-campaign) before using an existing project.

Pin a [release tag](https://github.com/chasem-dev/orre-launcher-sdk/releases) when starting a campaign. Use a version supported by the launcher. Existing Beta 2 and Beta 3 projects can keep their pins with the Beta 4 tools.

| Field in `orre.json` | Purpose |
| --- | --- |
| `sdkVersion` | Major compatibility level understood by the launcher. |
| `sdkRelease` | Exact SDK release targeted by the campaign. The launcher and local CLI must support this pin. |
| `version` | Your campaign release, independent of the SDK. |
| `wraps` | Optional [game function overrides](docs/REGISTERING_GAMES.md#replacing-engine-functions) in Beta 4. |
| `graphics` | Optional [Vulkan and scene lighting](docs/REGISTERING_GAMES.md#optional-graphics) in Beta 4. |

See the [changelog](CHANGELOG.md) and [release guide](docs/RELEASING.md) for the stable and beta process.

## Develop the SDK

`./orre --version` reports the SDK release. The `sdkVersion` field in a campaign manifest selects the supported manifest format. The campaign's own `version` names its source bundle.

Run the offline checks without game files.

```sh
./orre validate
python3 -B -m unittest discover -s src/orre-sdk/tests
```

## License

The SDK and starter code use the [MIT License](LICENSE). You choose the license for your own campaign. External dependencies, games and game assets retain their own terms.
