# Instala Pillow y, opcionalmente, Emscripten dentro del proyecto.
param([switch]$Web,[switch]$Pruebas)
$ErrorActionPreference="Stop"
Set-Location "$PSScriptRoot/.."
function Invoke-Verified([string]$Tool,[string[]]$Params) {
    & $Tool @Params
    if ($LASTEXITCODE) {throw "Falló $Tool $Params"}
}
if (!(Test-Path build/venv/Scripts/python.exe)){
    Invoke-Verified "python" @("-m","venv","build/venv")
}
$localPython=(Resolve-Path build/venv/Scripts/python.exe).Path
Invoke-Verified $localPython @("-m","pip","install","Pillow==10.2.0")
if($Pruebas){
    Invoke-Verified $localPython @("-m","pip","install","playwright")
    Invoke-Verified $localPython @("-m","playwright","install","chromium")
}
if($Web){
    if (!(Test-Path build/emsdk/emsdk.py)){
        Invoke-Verified "git" @("clone","--branch","4.0.10","--depth","1","https://github.com/emscripten-core/emsdk.git","build/emsdk")
    }
    Push-Location build/emsdk
    try {
        Invoke-Verified $localPython @("emsdk.py","install","4.0.10")
        Invoke-Verified $localPython @("emsdk.py","activate","4.0.10")
    } finally {Pop-Location}
}
Write-Output "Activa el entorno con ./build/venv/Scripts/Activate.ps1 antes de compilar."
