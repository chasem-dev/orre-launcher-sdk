# Orre Launcher SDK project guide

Keep the SDK separate from campaign repositories. Run these commands from the trusted SDK checkout.

| Command | Result |
| --- | --- |
| `./orre init ../my-quest` | Create an XD project. Add `--engine colosseum` for Colosseum. |
| `./orre validate ../my-quest` | Inspect the manifest and allowed source paths offline. |
| `./orre check ../my-quest` | Install the game interface on the pinned engine export. |
| `./orre build ../my-quest` | Compile the game and verify the declared files. |
| `./orre play ../my-quest` | Start the game using its separate profile. |
| `./orre package ../my-quest` | Export committed campaign files to `preview/<id>-<version>.tar.gz`. |

## Build tools

The first check or build needs network access. The recipe downloads the [pinned dependencies](xd.sh) into `.deps/` and reuses them for later builds. Each project needs a separate dependency folder. Use `ORRE_DEPS` to move it.

### Ubuntu and Debian

```sh
sudo apt install build-essential cmake git python3-venv pkg-config libpng-dev libcairo2 \
    libsdl2-dev libegl-dev libgl-dev rsync
```

### macOS

Install the Xcode command line tools with `xcode-select --install`, then use Homebrew.

```sh
brew install cmake ninja llvm lld pkg-config libpng cairo python
```

### Windows

Use an [MSYS2](https://www.msys2.org/) MINGW64 shell. Run the following before cloning the SDK.

```sh
pacman -S --needed git make util-linux mingw-w64-x86_64-gcc mingw-w64-x86_64-cmake \
    mingw-w64-x86_64-ninja mingw-w64-x86_64-pkgconf mingw-w64-x86_64-SDL2 \
    mingw-w64-x86_64-libpng mingw-w64-x86_64-cairo mingw-w64-x86_64-python \
    mingw-w64-x86_64-python-pip mingw-w64-x86_64-python-numpy mingw-w64-x86_64-python-scipy \
    mingw-w64-x86_64-python-pillow mingw-w64-x86_64-python-cffi
```

## Manifest and inputs

For new projects, set `sdkRelease` in `orre.json` to the exact version in `src/orre-sdk/VERSION`. Beta 4 also accepts existing Beta 2 and 3 projects. Pin Beta 4 to use `wraps` or `graphics`. Use `sdkVersion` 1, `engine` of `xd` or `colosseum` and `recipe` of `game`. Set a nonempty `name`, a lowercase hyphenated `id`, a `major.minor.patch` version and a `status` of `development`, `early-access` or `stable`.

Optionally set top-level `logo` and `background` paths for [Orre Expanded artwork](../../README.md#shelf-artwork). Commit these PNGs in `art/` at the repository root. Only list an image in `outputs` if the game itself needs it under `src/assets/`.

Declare input keys in `inputs.check`, `inputs.build` and `inputs.play`. Build must include all images used for checks or play. Play requires the selected engine disc and cannot require a cartridge. Colosseum projects use exactly `["colosseum"]` for both build and play. The SDK checks image headers before each phase.

| Key | Image | Default location | Override |
| --- | --- | --- | --- |
| `xd` | US Pokémon XD | `discs/GXXE01.iso` | `ORRE_XD` |
| `colosseum` | US Colosseum, revision 0 | `discs/GC6E01.iso` | `ORRE_COLOSSEUM` |
| `ultra` | Decrypted Ultra Sun or Ultra Moon | `discs/ultra.3ds` | `ORRE_ULTRA` |

Set absolute paths in your shell. The SDK ignores project `local.env` files. Set `ORRE_PROFILE` to override the default `~/.local/share/<id>-<engine>` directory.

## Customize a campaign

1. Define the game descriptor and its levels in `src/game.c`. Put additional `.h` and `.inc` files in `src/game/`. See [Registering a game](../../docs/REGISTERING_GAMES.md).
2. Add data under `src/assets/` and declare each file in `outputs`. For example, `src/assets/port/map.bin` becomes `assets/port/map.bin` in the manifest and in the game's working directory. Supported types are `.png`, `.bin`, `.dat` and `.rgba`.
3. Use letters, digits, underscores and hyphens in path components. Use regular files without executable bits or symlinks. Keep project documentation and shelf artwork outside `src/`.
4. Test with the same SDK release as the launcher. The recipe has no project-defined shell commands, Python tools or startup hooks. Projects needing new engine features should request an SDK change.

Native code is unrestricted once running. Review all changes, including headers, before approving any revision. Build only in your own development workspace. Never accept a pre-populated `.deps` or `preview` folder from another project. The launcher fetches Git objects and stages only the approved source types into its own build area.
