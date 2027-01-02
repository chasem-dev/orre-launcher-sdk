# Registering an XD or Colosseum game

There are two registration steps. The launcher team approves a public repository, project ID, engine and default channel for the Orre Expanded shelf. The executable compiled from the [selected Stable or Beta commit](RELEASING.md#publish-a-campaign-update) registers one game with the selected host at startup. Each game gets a separate executable and save profile. Ordinary engine builds never install these hooks.

## Start a new game

Run the following from the SDK checkout. Use a new directory for each project.

```sh
./orre init ../my-quest
./orre validate ../my-quest
./orre check ../my-quest
./orre build ../my-quest
./orre play ../my-quest
```

Set `ORRE_XD` to your US disc image before building. The starter keeps XD's title and gameplay until you override them. The launcher supplies its own SDK. Authors use a separate SDK checkout to run the same recipe. Do not distribute a toolchain, executable or installer.

## Colosseum projects

Run `./orre init --engine colosseum ../my-quest` in place of the default init command. Use your own US revision 0 disc (`GC6E01`) through `ORRE_COLOSSEUM` or `discs/GC6E01.iso`. The campaign uses the same source and declared data rules. Build and play need just that disc. The compiled filename ends in `-colosseum` (plus `.exe` on Windows). On Windows the project profile supplies separate application data and cache paths.

Colosseum supports registration at boot, explicit level transitions, hero updates and final battle results. An update returning zero allows normal field processing. The game engine owns its scene and audio. Keep `field_floor`, `leave_floor`, `render`, `hide_particles` and `mix` zero. Registering these XD-only hooks on Colosseum fails at startup.

Publishing a Colosseum listing requires a launcher with support for this engine. Keep the engine and ID stable across updates.

## Replacing engine functions

Set `sdkRelease` to `1.0.0-beta.4` to use `wraps` or `graphics`. An XD or Colosseum game can override multiple game functions. List each one in the optional `wraps` field of `orre.json`:

```json
"wraps": ["FlashSystemDraw"]
```

Define `__wrap_FlashSystemDraw` in the game's source with the original calling convention and signature. Call `__real_FlashSystemDraw` when you want the original behavior. The SDK defines `ORRE_WRAPS` when the list is nonempty. Calls resolved within one compilation unit may never reach a linker wrapper.

`./orre validate` checks manifest syntax, paths and the limit of 256 unique names. **Run `./orre build` to verify overrides.** Before linking, the SDK reads the compiled campaign object. Every public wrapper must match the manifest, even when defined through a header or macro. Comments and unused declarations do not count. Original calls must also be declared.

The build derives eligible targets from the selected game's function table and compiled game and REL objects. It excludes data, stubs, runtime and host functions, ambiguous definitions and functions the engine already wraps. Use the exact compiled symbol name. Keep campaign helpers static to avoid naming conflicts. Recheck signatures when changing engine pins.

This validation checks how the game links. Native code retains the player's permissions. Only build a revision you trust, even if it declares no overrides.

## Optional graphics

Games build with OpenGL and the engine's own lighting. A game can ask for more in the optional `graphics` field of `orre.json`:

```json
"graphics": ["vulkan", "light"]
```

* `vulkan` also builds the engine's Vulkan renderer and starts the game with it. `SMS_GX_BACKEND=opengl` still selects OpenGL. The first build downloads the renderer's pinned sources.
* `light` adds a scene light to this game's copy of the drawing library: a sun or moon with shadows, sky, haze and lamps. It needs `vulkan` and the XD engine, and builds on Windows only so far. Include `orre_light.h`, call `orre_light()` for each picture and mark sky, water and windows with `orre_light_surface()`. Nothing changes until the game makes the first call. Further effects (sea, lava, clouds, night) are listed at the end of the header.

Both are off when they are not listed. A build without them uses the same options and engine sources as before, also after another game's build in the same folder.

## The entry point

[The starter](../src/game.c) defines `orre_game()` in `src/game.c`. Return a descriptor and level table with static lifetime. The SDK supplies `orre_game.h` and generates `ORRE_GAME_ID` from the validated manifest. A mismatched ID or API version, undersized descriptor, duplicate level ID, missing start level or rejected boot fails startup.

* `start` is the first registered level. Its loader receives `"boot"` before the host starts its game loop. Use it to initialize state. Defer requests for actors and graphics until the field is ready.
* Set `field_floor` to a valid XD floor to redirect the native title request. Returning zero from the field update lets XD handle that tick. Returning nonzero consumes the tick.
* `orre_enter("harbor", "west-door")` looks up a level by its stable string ID and calls its loader with the game-local integer key and named entrance. A successful load sets `orre_current()`. Check the door and resources before mutating the world. If the loader refuses, the registry retains the previous level. It cannot undo your own side effects. Recursive loads are rejected.
* `leave_floor` releases floor resources. Use `battle_return` to consume the native encounter ID and result. Returning from battle does not trigger the arrival loader again. Keep progress and inventory in your game's own save data. Store stable location IDs or explicitly mapped persistent keys, never memory addresses.
* `render` may replace an XD model pass. Return zero for the original drawing. The particle and stereo mixing callbacks are optional. The mixer runs on the audio path and must avoid blocking or accessing mutable game state without synchronization.

See the [C API](../src/orre-sdk/orre_game.h) and [tested two-level example](../src/orre-sdk/tests/test_registration.py). Run with `ORRE_TRACE=1` to log transitions and battle returns.

## Publish and review

Keep the ID permanent. Put additional headers in `src/game/`, assets in `src/assets/` and [optional shelf artwork](../README.md#shelf-artwork) in `art/`. Commit the manifest and game files, then run `./orre package ../my-quest` to inspect a source bundle. Share a public GitHub repository for personal testing or request a curated listing from the launcher maintainers. Follow the [campaign update guide](RELEASING.md#publish-a-campaign-update) to publish new builds and artwork.

The launcher fetches Git objects and stages only permitted source and data. Commands, symlinks, prebuilt binaries and project SDK copies cannot supply build steps. The compiled game is native code with the player's privileges. Review all native code on every update. Shadow Legacy's asset generators have an additional first-party approval in the launcher. New games cannot request that adapter or install their own generators.
