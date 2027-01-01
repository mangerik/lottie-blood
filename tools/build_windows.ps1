# Builds build/lottie.exe on Windows. `blood build` links the C runtime as a DLL that Windows does not
# come with, so this links that part into the program instead. Needs what Blood itself needs there.
$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
$ir = Join-Path (Get-Location) 'build/windows-ir'
New-Item -ItemType Directory -Force -Path build | Out-Null
blood build lottie.main --release --emit ir --target x86_64-pc-windows-msvc -o $ir
if ($LASTEXITCODE -ne 0) { throw 'blood build failed' }

# Blood writes a script that compiles and links the result. Only its choice of runtime changes.
$script = Get-Content -Raw "$ir/bootstrap.ps1"
foreach ($change in @(
        @("'-Wl,/NODEFAULTLIB:libcmt'", "'-Wl,/NODEFAULTLIB:msvcrt', '-Wl,/NODEFAULTLIB:vcruntime', '-Wl,/NODEFAULTLIB:libucrt'"),
        @("'-lmsvcrt'", "'-llibcmt'"), @("'-lvcruntime'", "'-llibvcruntime'"))) {
    if (-not $script.Contains($change[0])) { throw "bootstrap.ps1 has no $($change[0]). Has Blood changed?" }
    $script = $script.Replace($change[0], $change[1])
}
$script = $script.Replace('-fms-runtime-lib=dll', '-fms-runtime-lib=static')
[System.IO.File]::WriteAllText("$ir/bootstrap.ps1", $script)
$manifest = (Get-Content -Raw "$ir/MANIFEST.txt").Replace('-fms-runtime-lib=dll', '-fms-runtime-lib=static')
[System.IO.File]::WriteAllText("$ir/MANIFEST.txt", $manifest)
& "$ir/bootstrap.ps1"
Copy-Item "$ir/blood0.exe" build/lottie.exe -Force
Write-Output "build/lottie.exe $([int]((Get-Item build/lottie.exe).Length / 1KB)) KB"
