# Excel考核统计工具 - 自动编译脚本
# 用法：
#   1. 直接运行（编译为单文件exe，输出到 Out 目录）：
#      .\build.ps1
#
#   2. 清理编译临时文件后重新编译：
#      .\build.ps1 -Clean
#
#   3. 指定输出目录：
#      .\build.ps1 -OutputDir "D:\release"
#
#   4. 编译为目录模式（启动更快，但文件较多）：
#      .\build.ps1 -OneFile $false

param(
    [switch]$Clean,
    [string]$OutputDir = "",
    [bool]$OneFile = $true
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$MainScript = Join-Path $ProjectRoot "main.py"
$DefaultOutDir = Join-Path $ProjectRoot "Out"
$BuildDir = Join-Path $ProjectRoot "build"
$ExeName = "Excel考核统计工具"

if (-not $OutputDir) {
    $OutputDir = $DefaultOutDir
}

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Excel考核统计工具 - 自动编译" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/4] 检查依赖..." -ForegroundColor Yellow
$pyinstaller = Get-Command pyinstaller -ErrorAction SilentlyContinue
if (-not $pyinstaller) {
    Write-Host "  未找到 pyinstaller，正在安装..." -ForegroundColor Yellow
    pip install pyinstaller
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  安装 pyinstaller 失败！" -ForegroundColor Red
        exit 1
    }
}
Write-Host "  pyinstaller 已就绪" -ForegroundColor Green

$pandas = python -c "import pandas; print(pandas.__version__)" 2>$null
if (-not $pandas) {
    Write-Host "  未找到 pandas，正在安装依赖..." -ForegroundColor Yellow
    pip install -r (Join-Path $ProjectRoot "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  安装依赖失败！" -ForegroundColor Red
        exit 1
    }
}
Write-Host "  pandas==$pandas" -ForegroundColor Green

$openpyxl = python -c "import openpyxl; print(openpyxl.__version__)" 2>$null
Write-Host "  openpyxl==$openpyxl" -ForegroundColor Green

Write-Host ""
Write-Host "[2/4] 清理旧文件..." -ForegroundColor Yellow
if ($Clean -and (Test-Path $BuildDir)) {
    Remove-Item -Recurse -Force $BuildDir
    Write-Host "  已清理 build 目录" -ForegroundColor Green
}
if ($Clean -and (Test-Path $OutputDir)) {
    Remove-Item -Recurse -Force $OutputDir
    Write-Host "  已清理输出目录" -ForegroundColor Green
}
if (Test-Path (Join-Path $ProjectRoot "$ExeName.spec")) {
    Remove-Item -Force (Join-Path $ProjectRoot "$ExeName.spec")
}

Write-Host ""
Write-Host "[3/4] 编译中..." -ForegroundColor Yellow
$commonArgs = @(
    "--name", $ExeName,
    "--distpath", $OutputDir,
    "--workpath", $BuildDir,
    "--specpath", $BuildDir,
    "--noconfirm",
    "--windowed",
    "--hidden-import", "pandas",
    "--hidden-import", "openpyxl"
)

if ($OneFile) {
    $commonArgs += "--onefile"
    Write-Host "  模式: 单文件 (--onefile)" -ForegroundColor Gray
} else {
    Write-Host "  模式: 目录模式" -ForegroundColor Gray
}

Write-Host "  输出目录: $OutputDir" -ForegroundColor Gray
Write-Host "  入口脚本: $MainScript" -ForegroundColor Gray

pyinstaller @commonArgs $MainScript
if ($LASTEXITCODE -ne 0) {
    Write-Host "  编译失败！" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[4/4] 清理临时文件..." -ForegroundColor Yellow
if (Test-Path $BuildDir) {
    Remove-Item -Recurse -Force $BuildDir
    Write-Host "  已清理 build 目录" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  编译完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

if ($OneFile) {
    $exePath = Join-Path $OutputDir "$ExeName.exe"
} else {
    $exePath = Join-Path $OutputDir "$ExeName\$ExeName.exe"
}
if (Test-Path $exePath) {
    $size = (Get-Item $exePath).Length / 1MB
    Write-Host "  输出文件: $exePath" -ForegroundColor Green
    Write-Host "  文件大小: $([math]::Round($size, 1)) MB" -ForegroundColor Green
} else {
    Write-Host "  警告: 未找到输出文件" -ForegroundColor Red
}
