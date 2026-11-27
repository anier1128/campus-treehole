$ErrorActionPreference = "Stop"
$base = "C:\Users\anier\Desktop\计算机\ict大赛\深度学习大作业\C_交付_v1.0\07_报告与PPT"

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open("$base\校园心理树洞_汇报_C_13-15_17-18_童雅茹.pptx", $true, $false, $false)
$pres.SaveAs("$base\校园心理树洞_汇报_C_13-15_17-18_童雅茹.pdf", 32)
$pres.Close()
$ppt.Quit()
Write-Output "pdf ok"
