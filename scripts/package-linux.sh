#!/usr/bin/env bash
# Build a standalone Linux x86-64 Development package with the checked-in materials.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
: "${UE_ROOT:?Set UE_ROOT to the Unreal Engine 5.8.4 installation directory}"
uat="$UE_ROOT/Engine/Build/BatchFiles/RunUAT.sh"
[[ -f "$uat" ]] || { echo "Missing $uat" >&2; exit 1; }
out=$(realpath -m "${1:-Saved/Package}")
if [[ -e "$out/Linux" ]]; then
    echo "Choose a new output directory. $out/Linux already exists." >&2
    exit 1
fi
python3 scripts/linux/scans.py --check
python3 scripts/linux/fetch-carla.py --check
for file in Content/World/Materials/{M_OsdsRealWater,M_OsdsThin,M_OsdsAnimal,M_OsdsOvercast,DA_OsdsCarlaCookList}.uasset Content/Vehicle/Materials/M_OsdsGlassRain.uasset; do
    [[ -s "$file" ]] || { echo "Missing material or cook list: $file" >&2; exit 1; }
done
grep -aq EvenRoad Content/Vehicle/Materials/LF_OsdsLowBeam.uasset || { echo 'Outdated low beam material' >&2; exit 1; }
bun install --frozen-lockfile --ignore-scripts
mkdir -p Saved/LinuxTools
bun build --compile --minify --target=bun-linux-x64 helper/atlas.mjs --outfile Saved/LinuxTools/atlas
bash "$uat" BuildCookRun "-project=$root/OSDS.uproject" -noP4 -platform=Linux \
    -clientconfig=Development -build -cook -map=/Engine/Maps/Entry -stage -pak \
    -archive "-archivedirectory=$out" -unattended -utf8output -nodebuginfo \
    "-AdditionalCookerOptions=-CoreLimit=${OSDS_COOK_CORES:-6} -AsyncStaticMeshCompilationMaxConcurrency=1 -AsyncTextureCompilationMaxConcurrency=2 -ini:Editor:[CookSettings]:MemoryMinFreePhysical=4096" \
    "-ubtargs=-MaxParallelActions=${OSDS_MAX_JOBS:-4}"
python3 scripts/linux/stage.py "$out/Linux"
chmod +x "$out/Linux/OSDS.sh" "$out/Linux/OSDS/Binaries/Linux/OSDS" "$out/Linux/OSDS/tools/atlas"
echo "Launch $out/Linux/OSDS.sh"
