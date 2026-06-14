param(
  [string]$Owner = "nabaemon",
  [string]$Repo = "Swingby",
  [switch]$CreateRepo,
  [switch]$SkipPagesConfig
)

$ErrorActionPreference = "Stop"

function Invoke-Git {
  git @args
  if ($LASTEXITCODE -ne 0) {
    throw "git $($args -join ' ') failed with exit code $LASTEXITCODE"
  }
}

function Get-GitHubCredential {
  $accounts = git credential-manager github list
  if ($LASTEXITCODE -ne 0 -or -not $accounts) {
    throw "No GitHub account is registered in Git Credential Manager. Run: git credential-manager github login --no-ui"
  }

  $credentialRequest = "protocol=https`nhost=github.com`n`n"
  $credentialLines = $credentialRequest | git credential fill
  if ($LASTEXITCODE -ne 0) {
    throw "Failed to read GitHub credential from Git Credential Manager."
  }

  $credential = @{}
  foreach ($line in $credentialLines) {
    $parts = $line -split "=", 2
    if ($parts.Length -eq 2) {
      $credential[$parts[0]] = $parts[1]
    }
  }

  if (-not $credential.ContainsKey("password")) {
    throw "GitHub credential is missing a token/password."
  }
  return $credential
}

function Invoke-GitHubApi {
  param(
    [string]$Method,
    [string]$Path,
    [object]$Body = $null,
    [switch]$Allow404
  )

  $credential = Get-GitHubCredential
  $headers = @{
    "Accept"               = "application/vnd.github+json"
    "Authorization"        = "Bearer $($credential["password"])"
    "X-GitHub-Api-Version" = "2022-11-28"
    "User-Agent"           = "codex-github-pages-deploy"
  }
  $uri = "https://api.github.com$Path"
  $jsonBody = $null
  if ($null -ne $Body) {
    $jsonBody = $Body | ConvertTo-Json -Depth 8
  }

  try {
    if ($null -ne $jsonBody) {
      return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers -ContentType "application/json" -Body $jsonBody
    }
    return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers
  } catch {
    $statusCode = $null
    if ($_.Exception.Response) {
      $statusCode = [int]$_.Exception.Response.StatusCode
    }
    if ($Allow404 -and $statusCode -eq 404) {
      return $null
    }
    throw
  }
}

function Ensure-GitHubRepository {
  $repoInfo = Invoke-GitHubApi -Method "GET" -Path "/repos/$Owner/$Repo" -Allow404
  if ($repoInfo) {
    Write-Host "Repository exists: $($repoInfo.full_name)"
    return
  }

  if (-not $CreateRepo) {
    throw "Repository $Owner/$Repo was not found. Re-run with -CreateRepo after GitHub login is complete."
  }

  $body = @{
    name        = $Repo
    description = "Tour de Fukushima 2026 self-contained offline site"
    homepage    = "https://$Owner.github.io/$Repo/site.html#/main"
    private     = $false
    has_issues  = $false
    has_projects = $false
    has_wiki    = $false
    auto_init   = $false
  }
  $created = Invoke-GitHubApi -Method "POST" -Path "/user/repos" -Body $body
  Write-Host "Created repository: $($created.full_name)"
}

function Configure-GitHubPages {
  if ($SkipPagesConfig) {
    return
  }

  $body = @{
    build_type = "legacy"
    source = @{
      branch = "gh-pages"
      path = "/"
    }
  }
  $existing = Invoke-GitHubApi -Method "GET" -Path "/repos/$Owner/$Repo/pages" -Allow404
  if ($existing) {
    Invoke-GitHubApi -Method "PUT" -Path "/repos/$Owner/$Repo/pages" -Body $body | Out-Null
    Write-Host "Updated GitHub Pages source: gh-pages /"
  } else {
    Invoke-GitHubApi -Method "POST" -Path "/repos/$Owner/$Repo/pages" -Body $body | Out-Null
    Write-Host "Created GitHub Pages site: gh-pages /"
  }
}

$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$site = Join-Path $root "dist\site.html"
$publish = Join-Path $root "work\github-pages"
$workRoot = Join-Path $root "work"

if (-not (Test-Path -LiteralPath $site)) {
  throw "Missing dist/site.html. Run work/build_site_bundle.py first."
}

if (Test-Path -LiteralPath $publish) {
  $resolvedPublish = Resolve-Path -LiteralPath $publish
  $resolvedWorkRoot = Resolve-Path -LiteralPath $workRoot
  if (-not ($resolvedPublish.Path.StartsWith($resolvedWorkRoot.Path, [StringComparison]::OrdinalIgnoreCase))) {
    throw "Refusing to remove path outside work directory: $($resolvedPublish.Path)"
  }
  Remove-Item -LiteralPath $publish -Recurse -Force
}

New-Item -ItemType Directory -Path $publish | Out-Null
Copy-Item -LiteralPath $site -Destination (Join-Path $publish "site.html")

@'
<!doctype html>
<meta charset="utf-8">
<title>Tour de Fukushima 2026</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>
  const target = new URL("site.html#/main", location.href);
  location.replace(target.href);
</script>
<p><a href="site.html#/main">Tour de Fukushima 2026</a></p>
'@ | Set-Content -LiteralPath (Join-Path $publish "index.html") -Encoding UTF8

New-Item -ItemType File -Path (Join-Path $publish ".nojekyll") | Out-Null

@"
# Tour de Fukushima 2026 offline site

This branch is generated from `dist/site.html`.

Published entry:

- https://$Owner.github.io/$Repo/site.html#/main
"@ | Set-Content -LiteralPath (Join-Path $publish "README.md") -Encoding UTF8

Ensure-GitHubRepository

Push-Location $publish
try {
  Invoke-Git init
  Invoke-Git checkout -B gh-pages
  Invoke-Git config user.name "nabaemon"
  Invoke-Git config user.email "nabaemon@gmail.com"
  Invoke-Git add index.html site.html .nojekyll README.md
  Invoke-Git commit -m "Publish Tour de Fukushima 2026 site"
  Invoke-Git remote add origin "https://github.com/$Owner/$Repo.git"
  Invoke-Git push -u origin gh-pages --force
} finally {
  Pop-Location
}

Configure-GitHubPages

Write-Host "Published candidate: https://$Owner.github.io/$Repo/site.html#/main"
