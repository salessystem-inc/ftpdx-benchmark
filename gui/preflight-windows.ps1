$ErrorActionPreference = 'Stop'
$products = [ordered]@{
    'FTPDX' = (Resolve-Path 'upstream/bin/Release/net10.0-windows/FTPDX.exe').Path
    'FFFTP' = (Get-ChildItem ffftp -Filter 'ffftp.exe' -Recurse | Select-Object -First 1).FullName
    'WinSCP' = (Get-ChildItem "${env:ProgramFiles(x86)}\WinSCP", "$env:ProgramFiles\WinSCP" -Filter 'WinSCP.exe' -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
    'FileZilla' = (Get-ChildItem "$env:ProgramFiles\FileZilla FTP Client", "${env:ProgramFiles(x86)}\FileZilla FTP Client" -Filter 'filezilla.exe' -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
}
$rows = @()
foreach ($item in $products.GetEnumerator()) {
    $p = $null
    $status = 'not_observed'
    $sha = ''
    $version = ''
    $title = ''
    try {
        if (-not $item.Value -or -not (Test-Path $item.Value)) { throw 'Executable missing' }
        $sha = (Get-FileHash $item.Value -Algorithm SHA256).Hash
        $version = (Get-Item $item.Value).VersionInfo.ProductVersion
        $p = Start-Process -FilePath $item.Value -PassThru
        for ($i=0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 1
            $p.Refresh()
            if ($p.HasExited) { break }
            if ($p.MainWindowHandle -ne 0) { $status='observed'; $title=$p.MainWindowTitle; break }
        }
    } catch { $status = 'error' }
    finally {
        if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    }
    $rows += [pscustomobject]@{client=$item.Key;version=$version;sha256=$sha;window=$status;title=$title}
}
$rows | Export-Csv evidence-gui/launch.csv -NoTypeInformation
$rows | Format-Table
if ($rows.Where({$_.window -ne 'observed'}).Count -ne 0) { throw 'One or more desktop windows not observed' }
