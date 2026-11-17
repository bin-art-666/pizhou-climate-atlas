$ErrorActionPreference = 'Stop'
$reportInput = Join-Path $PSScriptRoot '..\reports\paper\邳州气象分析报告.docx'
$reportInput = (Resolve-Path -LiteralPath $reportInput).Path
$renderDirectory = Join-Path $PSScriptRoot '..\outputs\report_build\render'
New-Item -ItemType Directory -Path $renderDirectory -Force | Out-Null
$renderPdf = [IO.Path]::GetFullPath((Join-Path $renderDirectory 'report.pdf'))
$reportWord = $null
$reportDocument = $null
try {
    $reportWord = New-Object -ComObject Word.Application
    $reportWord.Visible = $false
    $reportWord.DisplayAlerts = 0
    $reportDocument = $reportWord.Documents.Open($reportInput, $false, $true)
    $reportDocument.Repaginate()
    Write-Output ('Pages: ' + $reportDocument.ComputeStatistics(2))
    $reportDocument.ExportAsFixedFormat($renderPdf, 17)
    Write-Output ('Rendered PDF: ' + $renderPdf)
} finally {
    if ($null -ne $reportDocument) { $reportDocument.Close(0) }
    if ($null -ne $reportWord) { $reportWord.Quit() }
}
