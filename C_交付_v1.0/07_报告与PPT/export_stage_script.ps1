$ErrorActionPreference = "Stop"
$base = "C:\Users\anier\Desktop\计算机\ict大赛\深度学习大作业\C_交付_v1.0\07_报告与PPT"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$doc = $word.Documents.Open("$base\C_上台讲稿与演示流程.docx", $false, $true)
$doc.ExportAsFixedFormat("$base\C_上台讲稿与演示流程.pdf", 17)
$doc.Close($false)
$word.Quit()
Write-Output "pdf ok"
