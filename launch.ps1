<#
.SYNOPSIS
    Boot the whole JD Bank stack from a cold machine and report what you woke up to.

.DESCRIPTION
    One command to get from "just opened the repo" to "the app is up and the data is
    there". Builds the images, starts the long-running services, waits for them to be
    genuinely healthy (not merely started), applies the Postgres + Neo4j migrations,
    and prints a status block: ports, parser version, row counts, CAS mode, and whether
    the external Ollama host is reachable.

    DOCKER-ONLY (ADR-006). This script runs `docker compose` and nothing else — there is
    no host Python, venv, or pip anywhere in this project, and this script must never add
    one. Everything it invokes runs inside a container.

    WHAT IT STARTS: postgres, neo4j, redis, api, worker. That is "all containers" for
    normal use. It deliberately does NOT start gates/baseline/ingest/embed/cluster/etc —
    those are `profiles: ["tools"]` one-shot runners that exist to run a job and exit
    (`make gates`, `make ingest`, ...). Starting them would be wrong, not thorough.

    WHAT IT WILL NEVER START: Ollama. Inference runs on metal on `aria-gb10.local`, a trusted
    internal host (ADR-003, non-negotiable #5) — not on this box and not in Docker. The
    script only reports whether it is reachable, so an embed/LLM job fails fast and
    honestly rather than looking mysteriously broken.

.PARAMETER Rebuild
    Force `docker compose build` to re-run without cache. Use after changing
    core/requirements*.txt or the Dockerfile. This matters: `make gates` does NOT rebuild
    (it reuses a stale image), which once let a missing `jinja2` dependency pass locally
    and break CI. If dependencies moved, rebuild.

.PARAMETER SkipMigrate
    Skip the Postgres (alembic) + Neo4j (cypher) migrations. They are idempotent, so the
    only reason to skip is speed on a stack you know is current.

.PARAMETER NoCas
    Start the API with CAS SSO forced OFF for this run, regardless of .env. Gives you the
    frictionless dev-admin mode instead of an SFU login redirect. Does not edit .env.

.PARAMETER AllowForeignProject
    Override the bank-target guard (deploy\BankTarget.ps1), which refuses to launch a
    project whose containers another checkout created — e.g. the LIVE `jd-bank` from a
    second checkout, which would recreate the live api/worker on THIS checkout's code.

.PARAMETER ArchivePath
    Path to the read-only SFU JD archive. Only the `tools` services bind it, so this is
    just exported for the follow-up commands the summary suggests (`make ingest`,
    `make baseline`). Never written to.

.EXAMPLE
    .\launch.ps1
    Cold boot: build, start, migrate, report.

.EXAMPLE
    .\launch.ps1 -NoCas
    Same, but skip the SFU CAS login so you land straight in the UI as a dev admin.

.EXAMPLE
    .\launch.ps1 -Rebuild -ArchivePath C:\repos\hris\fixtures\SFU_JDs
    Rebuild images after a dependency change and set the archive path for later jobs.

#>
[CmdletBinding()]
param(
    [switch]$Rebuild,
    [switch]$SkipMigrate,
    [switch]$NoCas,
    [switch]$AllowForeignProject,
    [string]$ArchivePath = $env:JD_ARCHIVE_PATH
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

# Run from the repo root no matter where the caller invoked us from.
Set-Location -LiteralPath $PSScriptRoot

# WHICH Bank, and on which ports — resolved exactly as compose resolves them (shell env,
# then this checkout's `.env`, then the defaults), so a second checkout with its own
# `.env` (deploy\parallel-bank.env.example) reports and polls ITS ports, not 25xxx.
# The ports are NOT the service defaults: this dev box runs several Docker projects at
# once. See the docker-compose.yml header.
. (Join-Path $PSScriptRoot 'deploy/BankTarget.ps1')
$Target    = Resolve-BankTarget -Root $PSScriptRoot
$ApiPort   = $Target.ApiPort
$PgPort    = $Target.PgPort
$Neo4jPort = $Target.Neo4jHttpPort
$RedisPort = $Target.RedisPort

$Services = @('postgres', 'neo4j', 'redis', 'api', 'worker')

function Write-Step { param([string]$Text) Write-Host "`n=== $Text ===" -ForegroundColor Cyan }
function Write-Ok   { param([string]$Text) Write-Host "  [ok]   $Text" -ForegroundColor Green }
function Write-Warn { param([string]$Text) Write-Host "  [warn] $Text" -ForegroundColor Yellow }
function Write-Info { param([string]$Text) Write-Host "  $Text" }

function Invoke-Compose {
    <#  Run `docker compose` and throw on a non-zero exit.

        $LASTEXITCODE is the only honest signal here: native executables do not trip
        PowerShell's ErrorActionPreference, so without this check a failed build or a
        port collision scrolls past and the script cheerfully reports success. #>
    param([Parameter(ValueFromRemainingArguments)][string[]]$ComposeArgs)
    & docker compose @ComposeArgs
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose $($ComposeArgs -join ' ') failed (exit $LASTEXITCODE)"
    }
}

# ── Preflight ───────────────────────────────────────────────────────────────
Write-Step 'Preflight'

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'docker not found on PATH. Install Docker Desktop — this project has no host-Python fallback (ADR-006).'
}
& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    throw 'Docker is installed but not running. Start Docker Desktop and re-run.'
}
Write-Ok 'Docker daemon is up'

if (-not (Test-Path 'docker-compose.yml')) {
    throw "No docker-compose.yml in $PSScriptRoot — run this from the JD-Assistant repo root."
}

Write-BankTarget -Target $Target
Assert-ComposeAgrees -Target $Target
Assert-BankAction -Target $Target -Builds -AllowForeignProject:$AllowForeignProject

if ($ArchivePath) {
    if (Test-Path -LiteralPath $ArchivePath) {
        $env:JD_ARCHIVE_PATH = $ArchivePath
        Write-Ok "Archive path set for tool jobs: $ArchivePath (read-only)"
    }
    else {
        Write-Warn "Archive path not found, ignoring: $ArchivePath"
    }
}

# CAS is read from the gitignored .env. Overriding it here is a per-run env var, so the
# file is left alone — the next plain `docker compose up` goes back to whatever .env says.
if ($NoCas) {
    $env:CAS_ENABLED = 'false'
    Write-Ok 'CAS forced OFF for this run (dev-admin mode; .env not modified)'
}

# ── Build ───────────────────────────────────────────────────────────────────
Write-Step 'Building images'
if ($Rebuild) {
    Write-Info 'Rebuilding without cache (dependency or Dockerfile change)...'
    Invoke-Compose build --no-cache
}
else {
    # Quiet: a fully-cached build has nothing to say, and its layer chatter buries the
    # status block below. Failures still print — quiet suppresses progress, not errors.
    # `--progress` is a GLOBAL compose flag, so it goes before the subcommand.
    Invoke-Compose --progress quiet build
}
Write-Ok 'Images built'

# ── Start ───────────────────────────────────────────────────────────────────
Write-Step 'Starting services'
Write-Info "Starting: $($Services -join ', ')"
# --wait blocks until every service with a healthcheck reports healthy, so the migration
# step below cannot race a Postgres that is still starting up.
Invoke-Compose up --detach --wait
# The api/worker containers bind-mount ./core and run uvicorn --reload, but a Windows
# bind mount delivers NO file-change events into the container: on 2026-10-28 the API
# served two-hour-old code after a build + launch, because compose saw an unchanged
# image and kept the container, and WatchFiles never fired. A launch must deliver the
# code on disk, so the two code-bearing services are always recreated (the data stores
# are not touched). Cheap: a few seconds, no data involved.
# EXCEPT a worker that is mid-job: recreating it SIGTERMs the job (arq run_pipeline
# has a 1 h timeout). arq marks a running job with an `arq:in-progress:<id>` key in
# Redis, so a launch that finds one leaves the worker alone and says so.
$recreate = @('api', 'worker')
$inProgress = @()
try {
    $inProgress = @(Invoke-Compose exec -T redis redis-cli --scan --pattern 'arq:in-progress:*' 2>$null |
        Where-Object { $_ -match '\S' })
}
catch {
    $inProgress = @()
}
if ($inProgress.Count -gt 0) {
    $recreate = @('api')
    Write-Warn "worker is running $($inProgress.Count) job(s); NOT recreated, so it may serve older code. Re-run launch when it is idle."
}
Invoke-Compose up --detach --no-deps --force-recreate --wait @recreate
Write-Ok 'All services report healthy'

# ── API readiness ───────────────────────────────────────────────────────────
# The API has no healthcheck in compose (it is a --reload uvicorn), so poll it here
# rather than assume "container running" means "app serving".
Write-Step 'Waiting for the API'
$apiUrl = "http://localhost:$ApiPort"
$ready = $false
foreach ($attempt in 1..30) {
    try {
        $resp = Invoke-WebRequest -Uri "$apiUrl/health" -TimeoutSec 3 -UseBasicParsing
        if ($resp.StatusCode -eq 200) { $ready = $true; break }
    }
    catch {
        Start-Sleep -Seconds 2
    }
}
if ($ready) {
    Write-Ok "API answering on $apiUrl"
}
else {
    Write-Warn "API did not answer /health within ~60s. Check: docker compose logs api"
}

# ── Migrations ──────────────────────────────────────────────────────────────
if (-not $SkipMigrate) {
    Write-Step 'Applying migrations'

    Invoke-Compose exec -T api alembic upgrade head
    Write-Ok 'Postgres schema at head (alembic)'

    # Neo4j holds the JD vector index (768-dim cosine) + graph memory. Both cypher files
    # are idempotent, so re-running on a live stack is safe.
    $cyphers = @('001_init.cypher', '002_jd_vectors.cypher', '003_jd_role_vectors.cypher')
    foreach ($cypher in $cyphers) {
        $path = Join-Path 'core/db/migrations' $cypher
        if (-not (Test-Path $path)) { Write-Warn "missing $path — skipped"; continue }
        Get-Content -LiteralPath $path -Raw |
            & docker compose exec -T neo4j cypher-shell -u neo4j -p harnesspass
        if ($LASTEXITCODE -ne 0) { throw "Neo4j migration $cypher failed (exit $LASTEXITCODE)" }
        Write-Ok "Neo4j $cypher applied"
    }
}
else {
    Write-Info 'Migrations skipped (-SkipMigrate)'
}

# ── Status ──────────────────────────────────────────────────────────────────
Write-Step 'Status'

& docker compose ps --format 'table {{.Service}}\t{{.Status}}'

# ── Is every service actually RUNNING? ──────────────────────────────────────
# `up --wait` returns when the services it STARTED are healthy. It says nothing about a
# service that started fine and died later — and `docker compose ps` printing "Exited
# (1)" in a table nobody reads is not a check.
#
# 🔴 This is why it exists: editing docker-compose.yml makes the next `docker compose
# run` recreate dependencies, which drops the worker's Redis connection and arq exits.
# On 2026-08-28 `jd-bank-worker-1` sat "Exited (1)" for NINE HOURS with the stack
# otherwise green and nobody noticed. A launch that reports success over a dead service
# is worse than one that fails.
# `ps -a`, not `ps`: without it a stopped service simply vanishes from the listing and
# reads as "no container", which is exactly the wrong description of the case this check
# was written for — a container that ran and then EXITED.
$notRunning = @()
foreach ($svc in $Services) {
    $state = (& docker compose ps -a --format '{{.Service}} {{.State}}' |
        Where-Object { $_ -match "^$svc " }) -replace "^$svc ", ''
    if (-not $state) { $notRunning += "$svc (no container)"; continue }
    if ("$state".Trim() -ne 'running') { $notRunning += "$svc ($($state.Trim()))" }
}
if ($notRunning) {
    Write-Warn "NOT RUNNING: $($notRunning -join ', ')"
    Write-Info "  Logs:  docker compose logs $($notRunning[0].Split(' ')[0])"
    Write-Info '  This stack is NOT fully up, whatever the rows above say.'
}
else {
    Write-Ok "All $($Services.Count) services are running"
}

# What data is actually in there? A stack that boots against an empty database looks
# identical to one with the full archive until you ask.
function Get-Scalar {
    <#  Run one query and return its rows, or $null if the query FAILED.

        Distinguishing "the query failed" from "the query returned nothing" is the whole
        point: the first cut of this swallowed stderr and reported a confident
        "parsed_jds is EMPTY" over a table holding 43,566 rows, because the SQL had a
        GROUP BY error. An empty result and a broken query must not look alike. #>
    param([string]$Query)
    $out = & docker compose exec -T postgres psql -U app -d harness -t -A -c $Query 2>&1
    if ($LASTEXITCODE -ne 0) { return $null }
    # The leading comma keeps this an ARRAY through `return`. Without it PowerShell
    # unwraps a one-row result to a bare string, and indexing [0] then yields its first
    # CHARACTER — which is how a count of 1802 first rendered here as "1".
    return ,@($out | Where-Object { $_ -and "$_".Trim() })
}

Write-Host "`n  Data:" -ForegroundColor Cyan
$parsed = Get-Scalar 'SELECT parser_version || '' = '' || count(*) FROM parsed_jds GROUP BY parser_version ORDER BY parser_version;'
if ($null -eq $parsed) {
    Write-Warn '  Could not query parsed_jds (is the schema migrated?)'
}
elseif ($parsed.Count -eq 0) {
    Write-Warn '  parsed_jds is EMPTY — run: make ingest JD_ARCHIVE_PATH=<archive>'
}
else {
    foreach ($line in $parsed) { Write-Info "  parsed_jds  $("$line".Trim())" }
}

$canonical = Get-Scalar 'SELECT count(*) FROM canonical_jds;'
$canonicalCount = $canonical | Select-Object -First 1
if ($canonicalCount) {
    Write-Info "  canonical_jds (harmonized roles) = $("$canonicalCount".Trim())"
}

# Ollama lives outside this stack, on metal, on a trusted internal host. Report only.
Write-Host "`n  Inference host:" -ForegroundColor Cyan
# Ask the RUNNING api container which host it uses (as the CAS check below does), so
# this report cannot drift from compose/settings again: it probed the retired Tailscale
# name `aria-gb10-2` for a day after the defaults moved to `aria-gb10.local` (ADR-003
# amendment 2026-12-11) and warned "NOT reachable" while the app was fine.
$ollama = (& docker compose exec -T api printenv OLLAMA_BASE_URL 2>$null | Select-Object -First 1)
if (-not $ollama) { $ollama = 'http://aria-gb10.local:11434/v1' }
$ollama = "$ollama".Trim()
try {
    $tags = $ollama -replace '/v1/?$', '/api/tags'
    $null = Invoke-WebRequest -Uri $tags -TimeoutSec 4 -UseBasicParsing
    Write-Ok "Ollama reachable at $ollama"
}
catch {
    Write-Warn "Ollama NOT reachable at $ollama"
    Write-Info '  Fine for the app, the dashboards and `make gates`. Embedding and LLM'
    Write-Info '  jobs (make embed / canonical-drafts) will fail until it is back.'
}

# Ask the RUNNING container, rather than inferring from .env plus the shell environment
# plus compose's precedence rules. Inference got this backwards on the first cut: -NoCas
# sets CAS_ENABLED=false (which compose honours over .env), but the check still found
# `CAS_ENABLED=true` in .env and reported SSO as ON while the app had it OFF.
$casEnv = (& docker compose exec -T api printenv CAS_ENABLED 2>$null | Select-Object -First 1)
$casOn = "$casEnv".Trim() -eq 'true'

Write-Host "`n  Open:" -ForegroundColor Cyan
Write-Info "  App          $apiUrl                        (lands in the JD Bank library)"
# The LIVE funnel first. This block used to name ONLY the baseline dashboard, which
# renders a COMMITTED ARTIFACT — so following it after the funnel shipped (2026-08-27)
# showed stale numbers that looked current, and the new page appeared never to have
# landed. Lead with the page that reads the database.
Write-Info "  Funnel       $apiUrl/jd-bank/ui/funnel      🥇 LIVE — computed from the DB"
Write-Info "  Review queue $apiUrl/jd-bank/ui/queue"
Write-Info "  Dashboards   $apiUrl/jd-bank/ui/dashboard   (snapshots of committed artifacts)"
Write-Info "  Neo4j        http://localhost:$Neo4jPort  (neo4j / harnesspass)"
Write-Info "  Postgres     localhost:$PgPort  ·  Redis localhost:$RedisPort"
if ($casOn) {
    Write-Warn '  CAS SSO is ON — you will be redirected to cas.sfu.ca to sign in.'
    Write-Info '  For frictionless dev access instead: .\launch.ps1 -NoCas'
}
else {
    Write-Ok 'CAS is OFF — the UI is open in dev-admin mode.'
}

Write-Host "`n  Next:" -ForegroundColor Cyan
Write-Info '  make gates                                   full CI-identical suite'
Write-Info '  make ingest JD_ARCHIVE_PATH=<archive>        (re)parse the archive'
Write-Info "  (all of the above act on project '$($Target.Project)' — this checkout's Bank)"
Write-Info '  .\teardown.ps1                               stop, keep the data'
Write-Info '  .\teardown.ps1 -Volumes                      ...and DISCARD the Bank'
Write-Host ''
