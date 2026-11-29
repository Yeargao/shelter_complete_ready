param(
    [string]$Commit,
    [string]$Output = (Join-Path $env:TEMP 'shelter-chatbot-research'),
    [switch]$Watch
)
$ErrorActionPreference = 'Stop'
$repo = 'Yeargao/shelter_complete_ready'
$expectedBranch = 'improve/chatbot-shared-migration'
function Invoke-Gh {
    $result = & gh @args
    if ($LASTEXITCODE -ne 0) { throw "GitHub CLI returned exit code $LASTEXITCODE" }
    return $result
}

$branch = git branch --show-current
if ($LASTEXITCODE -ne 0 -or $branch -ne $expectedBranch) { throw 'Wrong working branch' }
$pr = Invoke-Gh api "repos/$repo/pulls/4" | ConvertFrom-Json
if (-not $pr.draft -or $pr.state -ne 'open' -or $pr.head.ref -ne $expectedBranch -or $pr.base.ref -ne 'main') {
    throw 'Expected open draft PR #4 targeting main'
}
if (-not $Commit) { $Commit = $pr.head.sha }
if ($Commit -notmatch '^[a-f0-9]{40}$') { throw 'A full commit SHA is required' }
$directory = Join-Path $Output $Commit
New-Item -ItemType Directory -Force -Path $directory | Out-Null

$required = @(
    'chat-agent-regression.yml', 'reversible-care-regression.yml', 'chatbot-hybrid-scenarios.yml',
    'chatbot-isolated-browser.yml', 'chatbot-research-validation.yml', 'chatbot-semantic-pilot.yml'
)
$collection = Invoke-Gh api "repos/$repo/actions/runs?head_sha=$Commit&branch=$expectedBranch&per_page=100" | ConvertFrom-Json
$evidence = @()
foreach ($file in $required) {
    $run = $collection.workflow_runs | Where-Object { $_.path.Split('@')[0] -eq ".github/workflows/$file" } |
        Sort-Object created_at -Descending | Select-Object -First 1
    if (-not $run) {
        $evidence += [pscustomobject]@{ workflow = $file; status = 'missing_run' }
        continue
    }
    if ($Watch -and $run.status -ne 'completed') {
        Invoke-Gh run watch $run.id --repo $repo --interval 15 | Out-Host
    }
    $runInfo = Invoke-Gh run view $run.id --repo $repo --json 'headSha,status,conclusion,jobs,url' | ConvertFrom-Json
    if ($runInfo.headSha -ne $Commit) { throw "SHA mismatch in run $($run.id)" }
    $artifacts = Invoke-Gh api "repos/$repo/actions/runs/$($run.id)/artifacts" | ConvertFrom-Json
    $evidence += [pscustomobject]@{ workflow = $file; id = $run.id; status = $runInfo.status;
        conclusion = $runInfo.conclusion; jobs = $runInfo.jobs; artifacts = $artifacts.artifacts; url = $runInfo.url }
    if ($runInfo.status -eq 'completed') {
        $log = if ($runInfo.conclusion -eq 'success') { '--log' } else { '--log-failed' }
        Invoke-Gh run view $run.id --repo $repo $log | Set-Content (Join-Path $directory "$($run.id).log") -Encoding utf8
        if ($artifacts.artifacts | Where-Object { -not $_.expired }) {
            $artifactDir = Join-Path $directory "$($run.id)"
            Invoke-Gh run download $run.id --repo $repo --dir $artifactDir
        }
    }
}
ConvertTo-Json -InputObject $evidence -Depth 30 |
    Set-Content (Join-Path $directory 'github-evidence.json') -Encoding utf8
$matrix = $evidence | Where-Object workflow -eq 'chatbot-hybrid-scenarios.yml'
if ($matrix.conclusion -eq 'success') {
    $reportDir = Join-Path $directory "$($matrix.id)"
    $files = foreach ($mode in ('llm_first','hybrid','rule_based')) {
        Join-Path $reportDir "hybrid-scenarios-$mode/hybrid-scenarios-$mode.json"
    }
    foreach ($file in $files) {
        $document = Get-Content -LiteralPath $file -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($document.commit_sha -ne $Commit -or $document.llm_enabled) { throw "Unexpected scenario provenance in $file" }
    }
    python "$PSScriptRoot/../tests/analyze_chatbot_experiment.py" @files --output (Join-Path $directory 'paired-offline.json')
    if ($LASTEXITCODE -ne 0) { throw 'Paired analysis failed' }
    $research = $evidence | Where-Object workflow -eq 'chatbot-research-validation.yml'
    if ($research.status -eq 'completed') {
        $historical = @(Get-ChildItem (Join-Path $directory "$($research.id)") -Recurse -Filter 'baseline.json' |
                        Sort-Object DirectoryName | Select-Object -ExpandProperty FullName)
        if ($historical.Count -eq 2) {
            python "$PSScriptRoot/../tests/analyze_chatbot_experiment.py" @historical $files[1] --output (Join-Path $directory 'paired-historical.json')
            if ($LASTEXITCODE -ne 0) { throw 'Historical paired analysis failed' }
        }
    }
}
$evidence | Format-Table workflow,id,status,conclusion
if ($evidence | Where-Object { $_.status -ne 'completed' -or $_.conclusion -ne 'success' }) { exit 1 }
