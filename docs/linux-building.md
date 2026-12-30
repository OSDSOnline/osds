# Build OSDS on Linux x86-64

Use the installed Linux build of Unreal Engine 5.8.4 (CL 58902052). Extract it
onto a case-sensitive filesystem that supports executable files. Set `UE_ROOT`
to the directory containing `Engine`. The installed build includes Clang and
.NET. Install Git, Git LFS, Python 3, curl and Bun for the packaging scripts.
The game uses Vulkan SM6. Run the commands below from the repository root.

## Build and run from source

```bash
export UE_ROOT=/path/to/UE_5.8.4
bash "$UE_ROOT/Engine/Build/BatchFiles/Linux/Build.sh" OSDSEditor Linux Development \
  -Project="$PWD/OSDS.uproject" -MaxParallelActions=4
"$UE_ROOT/Engine/Binaries/Linux/UnrealEditor" "$PWD/OSDS.uproject" \
  -game -vulkan -DisablePlugins=ModelContextProtocol,AllToolsets
```

The last command disables experimental editor tools for this game session.
Omit the flags to open the editor. A source checkout alone lacks the external
art below, so fetch it before comparing the scenery with a release.

## Prepare the art

```bash
python3 scripts/linux/fetch-carla.py
python3 scripts/linux/scans.py
```

The first command uses Git LFS and a dedicated sparse clone in
`.cache/carla-content`. Use `--cache /path/to/dedicated-cache` to place it
elsewhere. Allow space for the LFS objects, checkout and installed art
(about 33 GB combined). The selection follows `scripts/fetch-carla.ps1` and
`data/carla/skip.json`. The second command checks downloaded images against
the SHA-256 hashes in `data/assets/cc0-manifest.json`. Both scripts support
`--check` for offline validation.

## Package and play

```bash
scripts/package-linux.sh
./Saved/Package/Linux/OSDS.sh
```

This produces a standalone Development build using the committed materials.
If material code changes, regenerate the assets before packaging with
`"$UE_ROOT/Engine/Binaries/Linux/UnrealEditor-Cmd" "$PWD/OSDS.uproject" -run=OsdsBuildWorldMaterials -unattended -nop4 -nosplash`.
Review the resulting binary changes separately.

Pass a fresh output directory as the first argument to keep an earlier build.
The script refuses to merge into an existing Linux archive. It limits C++
compilation to four parallel actions and cooking to six cores by default.
Override these with `OSDS_MAX_JOBS` and `OSDS_COOK_CORES`. The initial cook
can take a while as Unreal compiles shaders and builds meshes.

Keep the entire `Linux` folder together, preserving executable permissions.
The game and its bundled atlas helper run without Unreal Editor or Bun.
For an offline launch on the bundled streets use
`./OSDS.sh -OsdsBundledStart -OsdsNoLive` from that folder.

### Test the package without the editor

From the packaged `Linux` directory, run a short automated drive on Ocean Drive.
Use an empty output folder. This example requests asynchronous screenshots
so the visual checks have frames to evaluate.

```bash
out=$(mktemp -d)
OSDS_MAP_OFFLINE=1 ./OSDS.sh -vulkan -RenderOffscreen -ResX=1280 -ResY=720 \
  -OsdsWorld -OsdsNoLive -OsdsBundledStart -OsdsCar=nb2001_lowered \
  -OsdsGraphics=high -OsdsViewCheck -OsdsPreflight -OsdsAsyncPreflight \
  -OsdsPreflightRoad=ocean-drive -OsdsPreflightSeconds=20 \
  "-OsdsPreflightOut=$out" -nosplash -unattended "-abslog=$out/drive.log"
cat "$out/preflight.json"
```

Check `result` and `reasons` in the report even if the process exited normally.
For timing only, replace `-OsdsAsyncPreflight` with `-OsdsPreflightNoFrames`.
That mode deliberately skips the pictures required by the judge and will
report `few-frames-0`. The optional live map layers can report offline cache misses on a new machine.
