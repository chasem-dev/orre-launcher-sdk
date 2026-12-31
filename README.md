# Orre Launcher SDK

Register, build and package a game on the XD or Colosseum engine for [Orre Launcher](https://github.com/chasem-dev/orre-launcher). This repository includes the `orre` command, both build recipes and a working starter. You can create a project without downloading Shadow Legacy or installing the launcher.

## Create your first campaign

Start with Git, Bash and Python 3. Run these commands in a directory where you want both the SDK and your new project.

```sh
git clone --branch v1.0.0-beta.2 --depth 1 https://github.com/chasem-dev/orre-launcher-sdk.git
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

### Share a project

Commit your campaign to Git. Run `./orre package ../my-quest` from the SDK to export the committed project. Only share source and assets you can distribute. Players provide the required game images.

Launcher maintainers review and register public repositories for Orre Expanded. Once approved, a campaign can [publish updates](docs/RELEASING.md#publish-a-campaign-update) from its own repository. Stable follows published releases and Beta follows every commit on `main`. The launcher ships its own reviewed copy of the [SDK runtime](src/orre-sdk/README.md).

## Versions

**Upgrading from Beta 1?** Beta 2 moves build and launch commands into the SDK. Follow the [campaign migration steps](docs/RELEASING.md#update-a-campaign) before using an existing project.

Pin a [release tag](https://github.com/chasem-dev/orre-launcher-sdk/releases) when starting a campaign. Use the same version as the launcher and the campaign manifest.

| Field in `orre.json` | Purpose |
| --- | --- |
| `sdkVersion` | Major compatibility level understood by the launcher. |
| `sdkRelease` | Exact version required from the launcher or local SDK installation. |
| `version` | Your campaign release, independent of the SDK. |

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
