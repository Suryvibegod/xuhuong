param([string]$OutputDir, [string]$PreviewDir)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
if (-not $OutputDir) { $OutputDir=Join-Path $root 'tmp/slide-exports' }
if (-not $PreviewDir) { $PreviewDir=Join-Path $root 'tmp/slides-qa' }
New-Item -ItemType Directory -Force -Path $OutputDir,$PreviewDir | Out-Null
$ppt=$null
$hadPresentations=$true
try {
    $ppt=New-Object -ComObject PowerPoint.Application
    $hadPresentations=$ppt.Presentations.Count -gt 0
    foreach($relative in @('deliverables/seminar/CO5179-seminar-text-to-sql.pptx','deliverables/miniproject-slides/CO5179-miniproject-slides.pptx')) {
        $source=Join-Path $root $relative
        $name=[IO.Path]::GetFileNameWithoutExtension($source)
        $deck=$ppt.Presentations.Open($source,-1,0,0)
        try {
            $deck.SaveAs((Join-Path $OutputDir ($name+'.pdf')),32)
            Copy-Item -LiteralPath (Join-Path $OutputDir ($name+'.pdf')) -Destination ([IO.Path]::ChangeExtension($source,'.pdf')) -Force
            $pngDir=Join-Path $PreviewDir $name
            New-Item -ItemType Directory -Force -Path $pngDir | Out-Null
            $deck.Export($pngDir,'PNG',1600,900)
            Copy-Item -LiteralPath $source -Destination (Join-Path $OutputDir ($name+'.pptx')) -Force
            Write-Output "$name : $($deck.Slides.Count) slides exported"
        } finally { $deck.Close() }
    }
} finally {
    if ($ppt -ne $null -and -not $hadPresentations) { $ppt.Quit() }
}
