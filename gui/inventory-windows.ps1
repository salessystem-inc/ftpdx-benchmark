# Read-only inspection of the temporary test applications' UI trees.
# No credentials or connections are entered in this stage.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$products = [ordered]@{
    'FTPDX' = (Resolve-Path 'upstream/bin/Release/net10.0-windows/FTPDX.exe').Path
    'FFFTP' = (Get-ChildItem ffftp -Filter 'ffftp.exe' -Recurse | Select-Object -First 1).FullName
    'WinSCP' = (Get-ChildItem "${env:ProgramFiles(x86)}\WinSCP", "$env:ProgramFiles\WinSCP" -Filter 'WinSCP.exe' -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
    'FileZilla' = (Get-ChildItem "$env:ProgramFiles\FileZilla FTP Client", "${env:ProgramFiles(x86)}\FileZilla FTP Client" -Filter 'filezilla.exe' -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
}
foreach ($item in $products.GetEnumerator()) {
    $p = $null
    $rows = @()
    try {
        if (-not $item.Value -or -not (Test-Path $item.Value)) { throw 'Executable missing' }
        $p = Start-Process -FilePath $item.Value -PassThru
        for ($i=0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 1
            $p.Refresh()
            if ($p.HasExited) { break }
            if ($p.MainWindowHandle -ne 0) { break }
        }
        if ($p.HasExited -or $p.MainWindowHandle -eq 0) { throw 'No desktop window' }
        $root = [System.Windows.Automation.AutomationElement]::FromHandle($p.MainWindowHandle)
        $all = $root.FindAll([System.Windows.Automation.TreeScope]::Descendants, [System.Windows.Automation.Condition]::TrueCondition)
        for ($j=0; $j -lt [Math]::Min($all.Count, 1000); $j++) {
            try {
                $a = $all.Item($j).Current
                $rows += [pscustomobject]@{name=$a.Name;class=$a.ClassName;automationId=$a.AutomationId;controlType=$a.ControlType.ProgrammaticName;enabled=$a.IsEnabled}
            } catch {}
        }
    } catch { $rows += [pscustomobject]@{error=$_.Exception.GetType().Name} }
    finally {
        if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    }
    ConvertTo-Json -InputObject @($rows) -Depth 4 | Out-File "evidence-gui/$($item.Key)-uia.json" -Encoding utf8
}
