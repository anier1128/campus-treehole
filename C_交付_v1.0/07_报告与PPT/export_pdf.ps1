$ErrorActionPreference = "Stop"
$base = "C:\Users\anier\Desktop\计算机\ict大赛\C_交付_v1.0\07_报告与PPT"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("$base\C_提示策略评测报告.docx", $false, $true)
$doc.ExportAsFixedFormat("$base\C_提示策略评测报告.pdf", 17)
$doc.Close($false)
$word.Quit()

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open("$base\C_三页PPT.pptx", $true, $false, $false)
$pres.SaveAs("$base\C_三页PPT.pdf", 32)
$pres.Close()
$ppt.Quit()

Write-Output "pdf ok"
