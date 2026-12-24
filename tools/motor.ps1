param([ValidateSet("web","windows")]$Target="windows",[switch]$Package,[switch]$HD)
$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/.."
$VS=& "${env:ProgramFiles(x86)}/Microsoft Visual Studio/Installer/vswhere.exe" -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if ($VS) {
    $bin="$VS/Common7/IDE/CommonExtensions/Microsoft/CMake"
    $env:PATH="$bin/CMake/bin;$bin/Ninja;$env:PATH"
}
$build="build/isla-$Target"
if ($Target -eq "web") {
    $sdk=if(Test-Path build/emsdk){(Resolve-Path build/emsdk).Path}else{$env:EMSDK}
    if(!$sdk){throw "Instala Emscripten 4.0.10 en build/emsdk o define EMSDK"}
    $env:EMSDK=$sdk
    $env:EM_CONFIG="$sdk/.emscripten"
    $env:PATH="$sdk/upstream/emscripten;$sdk/upstream/bin;$env:PATH"
    cmake -S . "-DPython3_EXECUTABLE=$((Get-Command python.exe).Source)" "-DISLA_HD:BOOL=$($HD.IsPresent)" -B $build -G Ninja "-DCMAKE_TOOLCHAIN_FILE=$sdk/upstream/emscripten/cmake/Modules/Platform/Emscripten.cmake" -DCMAKE_BUILD_TYPE=Release
} else {
    # La cabecera de recursos supera el espacio de direcciones del compilador de 32 bits.
    $version = (Get-Content "$VS/VC/Auxiliary/Build/Microsoft.VCToolsVersion.default.txt" -Raw).Trim()
    $compiler = (Resolve-Path "$VS/VC/Tools/MSVC/$version/bin/Hostx64/x64").Path
    if (!(Test-Path "$compiler/cl.exe")) { throw "Falta el compilador MSVC de 64 bits en $compiler" }
    $build = "build/isla-windows-x64"
    cmake -S . "-DPython3_EXECUTABLE=$((Get-Command python.exe).Source)" "-DISLA_HD:BOOL=$($HD.IsPresent)" -B $build -G "Visual Studio 17 2022" -A x64 -T host=x64
}
if ($LASTEXITCODE) {exit $LASTEXITCODE}
if ($Target -eq "windows") {
    cmake --build $build --config Release --parallel 5 -- "/p:CLToolPath=$compiler"
} else {
    cmake --build $build --config Release --parallel 5
}
if ($LASTEXITCODE) {exit $LASTEXITCODE}
if ($Target -eq "windows") {
    ctest --test-dir $build -C Release --output-on-failure
    if ($LASTEXITCODE) {exit $LASTEXITCODE}
}
if ($Package) {
    cpack --config "$build/CPackConfig.cmake" -C Release -B dist/nativo
}
exit $LASTEXITCODE

