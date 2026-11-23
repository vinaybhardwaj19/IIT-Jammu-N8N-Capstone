$docx = "C:\Users\HP\Downloads\IIT PROJECT 1\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.docx"
$pdf = "C:\Users\HP\Downloads\IIT PROJECT 1\Vinay_Bhardwaj_IIT_Jammu_2026_Training_Report.pdf"

Write-Host "Converting DOCX to PDF..."
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = [Microsoft.Office.Interop.Word.WdAlertLevel]::wdAlertsNone

try {
    $doc = $word.Documents.Open($docx, $false, $true)
    # wdExportFormatPDF = 17
    $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 0, $true, $true, $false)
    $doc.Close($false)
    Write-Host "PDF created successfully at: $pdf"
} catch {
    Write-Host "Error: $_"
} finally {
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
