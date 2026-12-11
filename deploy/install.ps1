<#
.SYNOPSIS
    Install the JD Bank on a fresh box from an offline bundle. No internet required.

.DESCRIPTION
    Takes the directory `bundle.ps1` produced and brings up a working stack: loads the
    images, restores the Postgres Bank and the Neo4j vector store, starts the app, and
    VERIFIES what it installed against the bundle's manifest.

    IT NEVER REACHES THE NETWORK. Every compose call passes `--no-build --pull never`,
    so a missing image FAILS LOUDLY instead of silently reaching for Docker Hub. That is
    the whole point: an install that quietly pulls has not proved anything about the
    offline box you actually care about.

    THE RESTORE TRAP THIS SCRIPT REFUSES TO WALK INTO
    `pg_restore --data-only` into an already-migrated database silently destroys the
    Bank and exits 0 — measured on a real dump, recorded in docs/archive/. So this
    script restores a FULL custom-format dump into an EMPTY database, and REFUSES to run
    if the target database already has tables. Use -Force only if you mean to discard
    what is there.

    WHAT IT DOES NOT DO
    Ingest. Migrate from scratch. Embed. The bundle already carries a parsed, clustered,
    embedded Bank — running `make ingest` here would be re-doing work you shipped.

.PARAMETER BundleDir
    The bundle directory (contains images.tar, postgres.dump, neo4j.dump, MANIFEST.txt).

.PARAMETER ProjectName
    Compose project name. Default: THIS CHECKOUT'S project — `COMPOSE_PROJECT_NAME`
    from the environment, then the checkout's `.env`, then the compose file's `name:`
    (`jd-bank`). Override to REHEARSE an install beside a live stack — a different name
    means different volumes and containers, so nothing existing is touched. See
    -Isolated, which sets the ports for you.

    GUARDED (deploy\BankTarget.ps1): refused if the project's containers were created
    from another checkout, if this is a linked git worktree aiming at the live project
    name, or if -Force (restore OVER existing data) targets a project that is not this
    checkout's own and no container proves this checkout created it.

.PARAMETER AllowForeignProject
    Override the guard above. Typed by a person, on purpose, or not at all.

.PARAMETER Isolated
    Install a COMPLETE second stack beside the live one, on its own ports and volumes,
    touching nothing that already exists. This is how you test the deploy on a box that
    is already running JD Bank.

    Sets the project name to `jd-bank-test` (unless -ProjectName says otherwise) and
    claims the 259xx port block:

        API 25900 · Postgres 25932 · Neo4j 25974/25987 · Redis 25979

    It exists because the alternative was exporting five JD_*_PORT variables by hand
    before every run — a setup step you have to be TOLD, which is exactly what
    Directive #1 says a deploy must not require.

    Tear it down with:  .\teardown.ps1 -ProjectName jd-bank-test -Volumes

.PARAMETER SkipImages
    Do not `docker load`. For a re-run on a box whose images are already loaded.

.PARAMETER Force
    Allow restoring over a database that already has tables. DESTRUCTIVE.

.PARAMETER NoCas
    Start the API with CAS SSO off, so the UI is reachable without an SFU login.

.EXAMPLE
    .\deploy\install.ps1 -BundleDir .\dist\jd-bank-bundle
    The normal fresh-box install.

.EXAMPLE
    .\deploy\install.ps1 -BundleDir .\dist\jd-bank-bundle -Isolated -NoCas
    Test the deploy on a box already running JD Bank: a whole second stack on its own
    ports and volumes, live stack untouched. Opens on http://localhost:25900.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$BundleDir,
    [string]$ProjectName,
    [switch]$Isolated,
    [switch]$SkipImages,
    [switch]$Force,
    [switch]$NoCas,
    [switch]$AllowForeignProject
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
Set-Location -LiteralPath (Join-Path $PSScriptRoot '..')

function Write-Step { param([string]$T) Write-Host "`n=== $T ===" -ForegroundColor Cyan }
function Write-Ok { param([string]$T) Write-Host "  [ok]   $T" -ForegroundColor Green }
function Write-Warn { param([string]$T) Write-Host "  [warn] $T" -ForegroundColor Yellow }
function Write-Info { param([string]$T) Write-Host "  $T" }
function Write-Fail { param([string]$T) Write-Host "  [FAIL] $T" -ForegroundColor Red }

function Invoke-Checked {
    param([string]$What, [scriptblock]$Body)
    & $Body
    if ($LASTEXITCODE -ne 0) { throw "$What failed (exit $LASTEXITCODE)" }
}

# -Isolated claims a whole alternate port block so a second stack can run beside the live
# one. This MUST resolve before $ComposeBase below, which bakes the project name in — an
# earlier cut set the ports here and left $ComposeBase holding a null name.
#
# The ports are set as PROCESS env vars because that is how docker compose interpolates
# `${JD_*_PORT}` out of docker-compose.yml. An already-exported variable wins: the block
# is a default, not an override.
if ($Isolated) {
    if (-not $ProjectName) { $ProjectName = 'jd-bank-test' }
    $isolatedPorts = [ordered]@{
        JD_API_PORT        = '25900'
        JD_PG_PORT         = '25932'
        JD_NEO4J_HTTP_PORT = '25974'
        JD_NEO4J_BOLT_PORT = '25987'
        JD_REDIS_PORT      = '25979'
    }
    foreach ($name in $isolatedPorts.Keys) {
        if (-not [Environment]::GetEnvironmentVariable($name)) {
            [Environment]::SetEnvironmentVariable($name, $isolatedPorts[$name])
        }
    }
}
# The image TAG the bundle was cut with (MANIFEST `image_tag`), unless this checkout
# names one itself. Without it a bundle cut from a second Bank (`jd-bank-api:v9`) would
# install looking for `:latest` and fail the image check below — loudly, but uselessly.
. (Join-Path $PSScriptRoot 'BankTarget.ps1')
$repoRoot = (Get-Location).Path
$bundleManifest = Join-Path $BundleDir 'MANIFEST.txt'
if (-not $env:JD_IMAGE_TAG -and -not (Read-DotEnv (Join-Path $repoRoot '.env'))['JD_IMAGE_TAG'] -and
    (Test-Path -LiteralPath $bundleManifest)) {
    $tagLine = Get-Content -LiteralPath $bundleManifest | Where-Object { $_ -match '^image_tag\s*:\s*(\S+)' } | Select-Object -First 1
    if ($tagLine -and $tagLine -match '^image_tag\s*:\s*(\S+)') { $env:JD_IMAGE_TAG = $Matches[1] }
}

# WHICH Bank — resolved like compose (env, then `.env`, then defaults). It used to be a
# literal `jd-bank` default, so an install typed in a second checkout restored INTO the
# live project.
$Target = Resolve-BankTarget -Root $repoRoot
$typedProject = [bool]$ProjectName
if (-not $ProjectName) { $ProjectName = $Target.Project }

$ApiPort = $Target.ApiPort

# Every compose call in this script goes through here, so the offline flags cannot be
# forgotten on one of them. `--pull never` + `--no-build` is what makes "offline" a
# property of the run rather than a hope about the network.
$ComposeBase = @('--project-name', $ProjectName)
function Invoke-Compose {
    param([Parameter(ValueFromRemainingArguments)][string[]]$ComposeArgs)
    & docker compose @ComposeBase @ComposeArgs
    if ($LASTEXITCODE -ne 0) { throw "docker compose $($ComposeArgs -join ' ') failed (exit $LASTEXITCODE)" }
}

# ── Preflight ───────────────────────────────────────────────────────────────
Write-Step 'Preflight'

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'docker not found on PATH. Install Docker Desktop — this project has no host-Python fallback (ADR-006).'
}
& docker info *> $null
if ($LASTEXITCODE -ne 0) { throw 'Docker is installed but not running. Start Docker Desktop and re-run.' }
Write-Ok 'Docker daemon is up'

if (-not (Test-Path 'docker-compose.yml')) {
    throw "No docker-compose.yml beside $PSScriptRoot — copy the whole repo to this box, not just deploy/."
}
Write-Ok 'Repo present (api/worker bind-mount ./core, so the source must be here)'

Write-BankTarget -Target $Target -Project $ProjectName
Assert-ComposeAgrees -Target $Target -Project $(if ($typedProject -or $Isolated) { $ProjectName } else { '' })
Assert-BankAction -Target $Target -Project $ProjectName -Destructive:$Force `
    -AllowForeignProject:$AllowForeignProject

$BundleDir = (Resolve-Path -LiteralPath $BundleDir).Path
$imagesTar = Join-Path $BundleDir 'images.tar'
$pgDump = Join-Path $BundleDir 'postgres.dump'
$neoDump = Join-Path $BundleDir 'neo4j.dump'
$manifest = Join-Path $BundleDir 'MANIFEST.txt'

foreach ($required in @($pgDump, $neoDump)) {
    if (-not (Test-Path -LiteralPath $required)) { throw "Bundle is incomplete: missing $required" }
}
if (-not $SkipImages -and -not (Test-Path -LiteralPath $imagesTar)) {
    throw "Bundle is incomplete: missing $imagesTar (or pass -SkipImages)"
}
Write-Ok "Bundle looks complete: $BundleDir"
if (Test-Path -LiteralPath $manifest) {
    Write-Info ''
    Get-Content -LiteralPath $manifest | Select-Object -First 6 | ForEach-Object { Write-Info "  | $_" }
    Write-Info ''
}
else { Write-Warn 'No MANIFEST.txt — cannot cross-check what was cut.' }

# The bundle's image TAG must be the tag this install will run. `docker load` re-tags
# whatever images.tar holds, so loading a `:latest` bundle from a checkout whose `.env`
# says `JD_IMAGE_TAG=v9` would replace the LIVE `jd-bank-*:latest` — and then fail the
# image check below anyway, because compose wants `:v9`. Refuse BEFORE the load.
# A manifest older than `image_tag` was cut from `:latest` (the only tag there was).
if (-not $SkipImages -and (Test-Path -LiteralPath $manifest)) {
    $bundleTag = 'latest'
    $m = Get-Content -LiteralPath $manifest | Where-Object { $_ -match '^image_tag\s*:\s*\S+' } | Select-Object -First 1
    if ($m -and $m -match '^image_tag\s*:\s*(\S+)') { $bundleTag = $Matches[1] }
    if ($bundleTag -ne $Target.Tag) {
        throw ("This bundle's images are tagged '$bundleTag' but this install runs tag " +
            "'$($Target.Tag)' ($($Target.TagSource)). Loading it would re-tag " +
            "jd-bank-api:$bundleTag / jd-bank-worker:$bundleTag on this box (another Bank's " +
            "images, if one runs that tag) and still leave compose without its images. " +
            "Re-cut the bundle from the checkout that runs '$($Target.Tag)', or install it " +
            "where '$bundleTag' is that checkout's own tag.")
    }
}

if ($NoCas) {
    $env:CAS_ENABLED = 'false'
    Write-Ok 'CAS forced OFF for this run (dev-admin mode; .env not modified)'
}

# ── Images ──────────────────────────────────────────────────────────────────
if (-not $SkipImages) {
    Write-Step 'Loading images'
    Write-Info 'Reading images.tar (no network) ...'
    Invoke-Checked 'docker load' { & docker load -i $imagesTar }
    Write-Ok 'Images loaded'
}
else { Write-Info 'Image load skipped (-SkipImages)' }

# Prove every image compose needs is HERE, before starting anything. Without this the
# first `up` is what discovers a missing image, and on a connected box it would paper
# over the gap by pulling — exactly the failure this script exists to make impossible.
Write-Step 'Verifying images are present locally'
$needed = @(& docker compose @ComposeBase config --images 2>$null | Sort-Object -Unique | Where-Object { $_ })
if (-not $needed) { throw 'Could not read the image list from docker compose.' }
$missing = @()
foreach ($img in $needed) {
    & docker image inspect $img *> $null
    if ($LASTEXITCODE -ne 0) { $missing += $img; Write-Fail "missing: $img" }
    else { Write-Ok "present: $img" }
}
if ($missing) {
    throw ("These images are not on this box and this script will NOT pull them: " +
        ($missing -join ', ') + ". Re-cut the bundle with deploy\bundle.ps1.")
}

# ── Data tier ───────────────────────────────────────────────────────────────
Write-Step 'Starting the data tier'
Invoke-Compose up -d --wait --no-build --pull never postgres neo4j redis
Write-Ok 'postgres, neo4j, redis healthy'

# ── Postgres restore ────────────────────────────────────────────────────────
Write-Step 'Restoring Postgres'

$pgId = "$(& docker compose @ComposeBase ps -q postgres)".Trim()
if (-not $pgId) { throw 'postgres container not found after start.' }

# Is the target EMPTY? A count of user tables, not a guess. Restoring a full dump over a
# populated database is how the Bank gets silently destroyed.
$tableCount = & docker compose @ComposeBase exec -T postgres psql -U app -d harness -t -A -c `
    "SELECT count(*) FROM information_schema.tables WHERE table_schema='public';" 2>&1
if ($LASTEXITCODE -ne 0) {
    throw "Could not ask Postgres how many tables it has — refusing to restore blind. Output: $tableCount"
}
$tableCount = [int]("$($tableCount | Select-Object -First 1)".Trim())

if ($tableCount -gt 0 -and -not $Force) {
    throw ("Database 'harness' already has $tableCount tables. This script restores a FULL " +
        "dump into an EMPTY database — restoring over live data is the documented way to " +
        "destroy the Bank. Re-run with -Force to discard what is there, or use a different " +
        "-ProjectName to install beside it.")
}
if ($tableCount -gt 0) {
    Write-Warn "-Force: dropping and recreating 'harness' ($tableCount tables will be lost)"
    Invoke-Checked 'drop database' {
        & docker compose @ComposeBase exec -T postgres psql -U app -d postgres -c `
            "DROP DATABASE IF EXISTS harness WITH (FORCE);"
    }
    Invoke-Checked 'create database' {
        & docker compose @ComposeBase exec -T postgres psql -U app -d postgres -c "CREATE DATABASE harness OWNER app;"
    }
    Write-Ok 'harness recreated empty'
}
else { Write-Ok "Database 'harness' is empty — the only safe target for a full restore" }

Invoke-Checked 'docker cp (postgres dump)' { & docker cp $pgDump "${pgId}:/tmp/jdbank.dump" }
# NOT --data-only. A full custom-format dump into an empty database brings schema, data
# and alembic_version together, so the box lands at head without running a migration.
& docker compose @ComposeBase exec -T postgres pg_restore -U app -d harness --no-owner --no-acl /tmp/jdbank.dump
$restoreExit = $LASTEXITCODE
& docker compose @ComposeBase exec -T postgres rm -f /tmp/jdbank.dump 2>&1 | Out-Null
if ($restoreExit -ne 0) {
    # pg_restore warns about non-fatal things routinely; only a table count can say whether
    # it actually worked, so check rather than trust the exit code either way.
    Write-Warn "pg_restore exited $restoreExit — verifying by row count below rather than trusting it"
}
Write-Ok 'Postgres restore finished'

# ── Neo4j restore ───────────────────────────────────────────────────────────
Write-Step 'Restoring Neo4j'
# `neo4j-admin database load` needs the database STOPPED, so the container comes down and
# a one-off container of the same image loads into the volume.
$neo4jImage = $needed | Where-Object { $_ -like 'neo4j:*' } | Select-Object -First 1
$vol = "${ProjectName}_neo4jdata"

Write-Info 'Stopping neo4j (the load requires the database offline)...'
Invoke-Compose stop neo4j
try {
    Invoke-Checked 'neo4j-admin database load' {
        & docker run --rm -v "${vol}:/data" -v "${BundleDir}:/dumps" $neo4jImage `
            neo4j-admin database load neo4j --from-path=/dumps --overwrite-destination=true
    }
    Write-Ok 'neo4j.dump loaded into the volume'
}
finally {
    Invoke-Compose start neo4j
    Write-Info 'neo4j restarted'
}

# ── App tier ────────────────────────────────────────────────────────────────
Write-Step 'Starting the app'
Invoke-Compose up -d --wait --no-build --pull never
Write-Ok 'All services report healthy'

# A full dump carries its own alembic_version, so a bundle cut from an up-to-date Bank is
# already at head and this is a no-op. It is NOT a no-op when the images are newer than
# the dump (a schema migration such as 0007's search indexes shipped after the dump was
# taken): without it the app would run against a schema it does not expect, with no
# error until the first query that needs the missing piece. Idempotent either way.
Write-Step 'Bringing the restored schema to head'
Invoke-Compose exec -T api alembic upgrade head
Write-Ok 'Postgres schema at head (alembic)'

Write-Step 'Waiting for the API'
$apiUrl = "http://localhost:$ApiPort"
$ready = $false
foreach ($attempt in 1..30) {
    try {
        $resp = Invoke-WebRequest -Uri "$apiUrl/health" -TimeoutSec 3 -UseBasicParsing
        if ($resp.StatusCode -eq 200) { $ready = $true; break }
    }
    catch { Start-Sleep -Seconds 2 }
}
if ($ready) { Write-Ok "API answering on $apiUrl" }
else { Write-Warn "API did not answer /health within ~60s. Check: docker compose --project-name $ProjectName logs api" }

# ── Verify ──────────────────────────────────────────────────────────────────
# The install is not finished when the containers are up; it is finished when the DATA
# is provably there. A stack that boots against an empty database looks identical to a
# restored one until you ask.
Write-Step 'Verifying the restore'

function Get-Count {
    param([string]$Table)
    $out = & docker compose @ComposeBase exec -T postgres psql -U app -d harness -t -A -c "SELECT count(*) FROM $Table;" 2>&1
    if ($LASTEXITCODE -ne 0) { return $null }
    return [int]("$($out | Select-Object -First 1)".Trim())
}

$expected = @{}
if (Test-Path -LiteralPath $manifest) {
    foreach ($line in (Get-Content -LiteralPath $manifest)) {
        if ($line -match '^\s{2}(source_documents|parsed_jds|canonical_jds|clusters|dedup_edges)\s+(\d+)\s*$') {
            $expected[$Matches[1]] = [int]$Matches[2]
        }
    }
}

$problems = @()
foreach ($table in @('source_documents', 'parsed_jds', 'canonical_jds', 'clusters', 'dedup_edges')) {
    $actual = Get-Count $table
    if ($null -eq $actual) { Write-Fail ('{0,-18} QUERY FAILED' -f $table); $problems += $table; continue }
    if ($expected.ContainsKey($table)) {
        if ($actual -eq $expected[$table]) { Write-Ok ('{0,-18} {1,8:N0}  (matches the bundle)' -f $table, $actual) }
        else {
            Write-Fail ('{0,-18} {1,8:N0}  EXPECTED {2:N0} from the manifest' -f $table, $actual, $expected[$table])
            $problems += $table
        }
    }
    else {
        Write-Info ('  {0,-18} {1,8:N0}  (no manifest figure to compare)' -f $table, $actual)
        if ($actual -eq 0) { $problems += $table }
    }
}

# Neo4j is the vector store; an empty one means search and the authoring guard are dead
# even though every container is healthy.
$vecOut = & docker compose @ComposeBase exec -T neo4j cypher-shell -u neo4j -p harnesspass --format plain `
    "MATCH (d:JDDocument) RETURN count(d) AS n;" 2>&1
if ($LASTEXITCODE -eq 0) {
    $vecCount = ($vecOut | Select-Object -Last 1)
    Write-Ok "JDDocument vector nodes: $("$vecCount".Trim())"
}
else {
    Write-Fail 'Could not count Neo4j vector nodes'
    $problems += 'neo4j'
}

# ── Result ──────────────────────────────────────────────────────────────────
Write-Step 'Result'
if ($problems) {
    Write-Fail ("Install completed but verification FAILED for: " + ($problems -join ', '))
    Write-Info '  Do not treat this box as deployed. Check the logs above.'
    exit 1
}

Write-Ok 'Installed and verified — the Bank is present, not merely running.'
Write-Host "`n  Open:" -ForegroundColor Cyan
Write-Info "  App          $apiUrl"
Write-Info "  Funnel       $apiUrl/jd-bank/ui/funnel      🥇 LIVE — computed from the DB"
Write-Info "  Review queue $apiUrl/jd-bank/ui/queue"
if ($ProjectName -ne $Target.DefaultProject) {
    Write-Host "`n  This is a SEPARATE stack — the '$ProjectName' project, its own volumes." -ForegroundColor Cyan
    Write-Info '  Nothing belonging to the live stack was touched. Tear it down (and drop its'
    Write-Info '  data) with:'
    Write-Info ''
    Write-Info "    .\teardown.ps1 -ProjectName $ProjectName -Volumes"
}

Write-Host "`n  Note:" -ForegroundColor Cyan
Write-Info '  Ollama is NOT part of this bundle — it runs on aria-gb10.local over the internal'
Write-Info '  network. The app, the dashboards and the funnel do not need it; `make embed`'
Write-Info '  and the LLM jobs do.'
Write-Host ''
