$ErrorActionPreference = 'Stop'
$templateReport = Join-Path $PSScriptRoot '..\reports\paper\邳州气象分析报告_模板版.docx'
$templateReport = (Resolve-Path -LiteralPath $templateReport).Path
$renderDirectory = Join-Path $PSScriptRoot '..\outputs\template_report\render'
New-Item -ItemType Directory -Path $renderDirectory -Force | Out-Null
$renderPdf = [IO.Path]::GetFullPath((Join-Path $renderDirectory 'report.pdf'))
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($templateReport, $false, $true)
    $document.Fields.Update() | Out-Null
    foreach ($section in $document.Sections) {
        foreach ($footer in $section.Footers) { $footer.Range.Fields.Update() | Out-Null }
    }
    $document.Repaginate()
    Write-Output ('Pages: ' + $document.ComputeStatistics(2))
    $document.ExportAsFixedFormat($renderPdf, 17)
    Write-Output ('Rendered: ' + $renderPdf)
} finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($null -ne $word) { $word.Quit() }
}
