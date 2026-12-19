# Run in a trusted, committed checkout. Keep scheduled code outside mutable worktrees.
param(
    [datetime]$FirstNight = (Get-Date).Date,
    [switch]$StageOnly
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
$python = (Get-Command python.exe).Source
$pythonw = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
$git = (Get-Command git.exe).Source
$node = (Get-Command node.exe).Source
$repo = Split-Path -Parent (git rev-parse --path-format=absolute --git-common-dir)
$revision = git rev-parse --verify HEAD
if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $pythonw)) { throw 'Need Git and pythonw' }
$homeDir = Join-Path $env:LOCALAPPDATA 'Pandora\ResearchBody'
$folder = Join-Path $homeDir "versions\$revision"
$name = 'Pandora-Research-Homeostasis'
if (!(Test-Path -LiteralPath $folder)) {
    $null = New-Item -ItemType Directory -Path $folder -Force
    $archive = Join-Path $folder 'local.zip'
    $parts = @(
        'librarian/*.py','pandora/*.py','pandora/*.mjs','mendel/*.py','sphero/*.py',
        'volumes/*.py','volumes/*.mjs','oppenheimer/flags.py','debt/_common.py',
        'genome/whole-t1.json','genome/curious-t1.json','genome/frankenbolt.json','genome/words.json',
        'docs/fly/fly_field.js','docs/fly/fly_parts.js','volumes/t1_geometry.json','docs/memory/parts.js',
        'docs/recursive-hive/*.js','docs/pillbug/*.mjs','docs/sphero/*.mjs',
        'docs/frankenbolt/tissue.mjs','docs/memory/engine.js','docs/bolt/recall/motor-energy.js',
        'docs/bolt/tapear.js','docs/bolt/tapear-weights.js',
        'docs/kraken/kraken.js','kraken/lab.cjs','kraken/kraken.shape.json','kraken/genome.json',
        'kraken/grown/clock16/descriptor.json','autobrain/bodies/kraken.body.json',
        'walk/web/*.js','walk/web/*parts.json','water/web/*.js','water/web/*parts.json'
    )
    # Pin the tested implementations, controls and evidence. No live branch code.
    $shelf = git show "${revision}:insight/grown.json" | Out-String | ConvertFrom-Json
    $parts += @('insight/*.py','insight/*.cjs','insight/grown.json','insight/shelf.json',
        'agent_shelf/communication/*.py','agent_shelf/compose.py','agent_shelf/routing/collect.py',
        'experiments/*.json','pandora/*.cjs','volumes/*.cjs','autobrain/dna/*.py',
        'erasure/*.py','playground/highlife/*.py','argiope/*.py','argiope/site.json')
    $parts += @('ouroboros/return-seams.json','ouroboros/rail/scores.json','ouroboros/meaning/scores.json')
    foreach ($seed in 11,29) {
        $parts += @("ouroboros/rail/$seed-AB.json","ouroboros/rail/$seed-BA.json",
                    "ouroboros/meaning/$seed-ordinary.json","ouroboros/meaning/$seed-reverse.json")
    }
    $parts += $shelf.files.PSObject.Properties.Name
    foreach ($id in $shelf.studies.PSObject.Properties.Name) {
        $study = git show "${revision}:experiments/$id.json" | Out-String | ConvertFrom-Json
        $parts += $study.sources
    }
    $parts = @($parts | Sort-Object -Unique)
    git archive --format=zip --output=$archive $revision -- @parts
    if ($LASTEXITCODE -ne 0) { throw 'Cannot export committed runtime' }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$folder)
    Remove-Item -LiteralPath $archive
}
$config = @{revision=$revision;repo=$repo;first_night=$FirstNight.ToString('yyyy-MM-dd')
    tools=@((Split-Path -Parent $node),(Split-Path -Parent $git))}
[IO.File]::WriteAllText((Join-Path $folder 'installation.json'),($config|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
$scriptFile = Join-Path $folder 'librarian\wake.py'
if (!(Test-Path -LiteralPath $scriptFile)) { throw 'Incomplete installation' }
if ($StageOnly) { Write-Output $scriptFile; return }
if (!(Test-Path -LiteralPath (Join-Path $repo '.git'))) { throw 'Expected a primary checkout' }
$action = New-ScheduledTaskAction -Execute $pythonw -WorkingDirectory $folder -Argument ('-I -B -S "' + $scriptFile + '"')
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(30) -RepetitionInterval (New-TimeSpan -Minutes 30)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 20)
$principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$description = 'Pandora local research body. Public Git checks, verified storage maintenance and isolated Dreamscape.'
$previous = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($previous -and ($previous.Description -ne $description -or $previous.State -eq 'Running')) {throw 'Task name busy'}
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description $description -Force
Start-ScheduledTask -TaskName $name
