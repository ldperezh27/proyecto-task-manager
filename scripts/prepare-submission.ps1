[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$Nombre,

    [Parameter(Mandatory = $true)]
    [string]$Apellido,

    [string]$OutputDirectory = (Split-Path -Parent $PSScriptRoot)
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$AcademicSource = Join-Path $RepoRoot 'docs\mapa-estrategia-pruebas-academico.md'
$PdfSource = Join-Path $RepoRoot 'entrega\mapa-estrategia-pruebas.pdf'
$EvidenceSource = Join-Path $RepoRoot 'entrega\evidencias'

function Get-SafeName {
    param([string]$Value)

    $normalized = $Value.Trim() -replace '[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9-]', ''
    if ([string]::IsNullOrWhiteSpace($normalized)) {
        throw 'El nombre o apellido no contiene caracteres válidos.'
    }
    return $normalized
}

if (-not (Test-Path -LiteralPath $AcademicSource -PathType Leaf)) {
    throw "No existe la fuente académica: $AcademicSource"
}
if (-not (Test-Path -LiteralPath $PdfSource -PathType Leaf)) {
    throw "No existe el PDF académico: $PdfSource"
}
if (-not (Test-Path -LiteralPath $EvidenceSource -PathType Container)) {
    throw "No existe la carpeta de evidencias: $EvidenceSource"
}

$academicText = Get-Content -Raw -LiteralPath $AcademicSource
$markers = @(
    '[NOMBRE DEL ESTUDIANTE]',
    '[APELLIDO]',
    '[ASIGNATURA]',
    '[DOCENTE]',
    '[INSTITUCIÓN]',
    '[FECHA]'
)
$pendingMarkers = @($markers | Where-Object { $academicText.Contains($_) })
if ($pendingMarkers.Count -gt 0) {
    throw ('Complete los datos personales antes del ZIP. Marcadores pendientes: ' + ($pendingMarkers -join ', '))
}

$evidenceFiles = @(
    Get-ChildItem -LiteralPath $EvidenceSource -File |
        Where-Object { $_.Extension.ToLowerInvariant() -in @('.png', '.jpg', '.jpeg', '.webp') }
)
if ($evidenceFiles.Count -lt 4) {
    throw "Se requieren al menos cuatro capturas reales en entrega\evidencias. Encontradas: $($evidenceFiles.Count)."
}

$safeNombre = Get-SafeName $Nombre
$safeApellido = Get-SafeName $Apellido
$zipName = 'actividad1_' + $safeNombre + $safeApellido + '.zip'
$outputRoot = [System.IO.Path]::GetFullPath($OutputDirectory)
[System.IO.Directory]::CreateDirectory($outputRoot) | Out-Null
$zipPath = Join-Path $outputRoot $zipName

if (Test-Path -LiteralPath $zipPath) {
    throw "El ZIP ya existe y no se sobrescribirá: $zipPath"
}

$tempBase = [System.IO.Path]::GetFullPath([System.IO.Path]::GetTempPath())
$tempName = 'actividad1-staging-' + [guid]::NewGuid().ToString('N')
$tempRoot = Join-Path $tempBase $tempName
$stagingRoot = Join-Path $tempRoot 'entrega'
$codeTarget = Join-Path $stagingRoot 'codigo'
$evidenceTarget = Join-Path $stagingRoot 'evidencias'

try {
    [System.IO.Directory]::CreateDirectory($codeTarget) | Out-Null
    [System.IO.Directory]::CreateDirectory($evidenceTarget) | Out-Null

    Copy-Item -LiteralPath $PdfSource -Destination (Join-Path $stagingRoot 'mapa-estrategia-pruebas.pdf')

    $evidenceArgs = @(
        $EvidenceSource,
        $evidenceTarget,
        '/E',
        '/R:1',
        '/W:1',
        '/NFL',
        '/NDL',
        '/NJH',
        '/NJS',
        '/NP'
    )
    & robocopy @evidenceArgs | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "Robocopy falló al copiar evidencias. Código: $LASTEXITCODE"
    }

    $excludedDirectories = @(
        'node_modules',
        '.git',
        '.expo',
        'coverage',
        '.cache',
        '.tmp',
        'tmp',
        'dist',
        'build',
        'android',
        'ios',
        'entrega'
    )
    $excludedFiles = @(
        '.env',
        '.env.*',
        '*.env',
        '*.env.*',
        '*.log',
        '*.tmp',
        '*.temp',
        '*.tsbuildinfo',
        'actividad1_*.zip',
        '.DS_Store',
        'Thumbs.db'
    )

    $codeArgs = @(
        $RepoRoot,
        $codeTarget,
        '/E',
        '/R:1',
        '/W:1',
        '/NFL',
        '/NDL',
        '/NJH',
        '/NJS',
        '/NP',
        '/XD'
    ) + $excludedDirectories + @('/XF') + $excludedFiles

    & robocopy @codeArgs | Out-Null
    if ($LASTEXITCODE -ge 8) {
        throw "Robocopy falló al crear la copia limpia. Código: $LASTEXITCODE"
    }

    $forbidden = @(
        Get-ChildItem -LiteralPath $stagingRoot -Recurse -Force |
            Where-Object {
                $_.Name -in @('node_modules', '.git', '.expo', 'coverage') -or
                $_.Name -like '.env*'
            }
    )
    if ($forbidden.Count -gt 0) {
        throw 'La copia temporal contiene elementos excluidos; no se generará el ZIP.'
    }

    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::CreateFromDirectory($stagingRoot, $zipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)
    Write-Host "ZIP generado: $zipPath"
    Write-Host "Capturas incluidas: $($evidenceFiles.Count)"
}
finally {
    if (Test-Path -LiteralPath $tempRoot) {
        $resolvedTempRoot = [System.IO.Path]::GetFullPath($tempRoot)
        $expectedPrefix = [System.IO.Path]::GetFullPath((Join-Path $tempBase 'actividad1-staging-'))
        if (-not $resolvedTempRoot.StartsWith($expectedPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
            throw "Se evitó limpiar una ruta temporal inesperada: $resolvedTempRoot"
        }
        Remove-Item -LiteralPath $resolvedTempRoot -Recurse -Force
    }
}
