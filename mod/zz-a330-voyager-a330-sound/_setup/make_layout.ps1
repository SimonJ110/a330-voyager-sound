# Rebuilds layout.json for this package from the files actually in it
# (the same job as MSFSLayoutGenerator). Skips the _setup folder.
$root = Split-Path -Parent $PSScriptRoot
$skip = @('layout.json', 'manifest.json')
$entries = Get-ChildItem -Path $root -Recurse -File | Where-Object {
    $rel = $_.FullName.Substring($root.Length + 1)
    -not $rel.StartsWith('_setup') -and ($skip -notcontains $rel)
} | Sort-Object FullName | ForEach-Object {
    $rel = $_.FullName.Substring($root.Length + 1).Replace('\', '/')
    [ordered]@{ path = $rel; size = $_.Length; date = $_.LastWriteTimeUtc.ToFileTimeUtc() }
}
$json = [ordered]@{ content = @($entries) } | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText((Join-Path $root 'layout.json'), $json)
Write-Host "layout.json written with $(@($entries).Count) file(s)."
