# export_pptx_with_video.ps1
# Xuat bo 14 slide PNG 2K thanh FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.pptx (16:9)
# va nhung truc tiep video FPOLY_UAV_Demo_Ban_Ket_1080p.mp4 vao Slide 10 (SaveWithDocument = True).

param(
    [string]$SlidesDir = (Join-Path $PSScriptRoot ".tmp_slides_png"),
    [string]$VideoPath = (Join-Path $PSScriptRoot "FPOLY_UAV_Demo_Ban_Ket_1080p.mp4"),
    [string]$OutPptx   = (Join-Path $PSScriptRoot "FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.pptx"),
    [string]$PreviewSlide10 = (Join-Path $PSScriptRoot ".tmp_slides_png\pptx_slide10_verify.png")
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $SlidesDir)) { throw "SlidesDir not found: $SlidesDir" }
if (-not (Test-Path $VideoPath)) { throw "VideoPath not found: $VideoPath" }

$slideImages = Get-ChildItem $SlidesDir -Filter "slide_*.png" | Sort-Object Name
if ($slideImages.Count -eq 0) { throw "No slide_*.png found in $SlidesDir" }

$ppt = $null
$pres = $null
try {
    $ppt = New-Object -ComObject PowerPoint.Application
    # ppWindowMinimized or hidden-safe: PowerPoint requires Visible = msoTrue (-1) on some Office builds
    $ppt.Visible = [Microsoft.Office.Core.MsoTriState]::msoTrue
    $pres = $ppt.Presentations.Add([Microsoft.Office.Core.MsoTriState]::msoFalse)

    # 16:9 Widescreen (960 x 540 pt)
    $pres.PageSetup.SlideSize = 16  # ppSlideSizeOnScreen16x9 (13.333 x 7.5 in = 960 x 540 pt)
    $pres.PageSetup.SlideWidth = 960
    $pres.PageSetup.SlideHeight = 540

    $ppLayoutBlank = 12
    $idx = 0
    foreach ($img in $slideImages) {
        $idx++
        $slide = $pres.Slides.Add($idx, $ppLayoutBlank)
        # msoFalse=0, msoTrue=-1
        $null = $slide.Shapes.AddPicture($img.FullName, 0, -1, 0, 0, 960, 540)

        if ($idx -eq 10) {
            # Embed video directly inside Slide 10 (LinkToFile=0=msoFalse, SaveWithDocument=-1=msoTrue)
            $vidShape = $slide.Shapes.AddMediaObject2($VideoPath, 0, -1, 144.0, 70.5, 672.0, 378.0)
            $vidShape.AnimationSettings.PlaySettings.HideWhileNotPlaying = 0
            $vidShape.AnimationSettings.PlaySettings.PlayOnEntry = 0
        }
    }

    if (Test-Path $OutPptx) { Remove-Item $OutPptx -Force }
    # 24 = ppSaveAsOpenXMLPresentation (.pptx)
    $pres.SaveAs($OutPptx, 24)
    Write-Host "Saved PPTX -> $OutPptx"

    # Export Slide 10 back to PNG to verify embedded media layout visually
    if ($PreviewSlide10) {
        $pres.Slides.Item(10).Export($PreviewSlide10, "PNG", 1920, 1080)
        Write-Host "Exported verification preview -> $PreviewSlide10"
    }
}
finally {
    if ($pres -ne $null) {
        try { $pres.Close() } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pres) | Out-Null
    }
    if ($ppt -ne $null) {
        try { $ppt.Quit() } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}

# Verify embedded media inside .pptx ZIP
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($OutPptx)
$media = $zip.Entries | Where-Object { $_.FullName -like "ppt/media/*" }
$slides = $zip.Entries | Where-Object { $_.FullName -match "^ppt/slides/slide\d+\.xml$" }
Write-Host ("PPTX verified: {0} slides, {1} media files" -f $slides.Count, $media.Count)
$media | Select-Object FullName, @{N='MB';E={[math]::Round($_.Length/1MB,2)}} | Format-Table -AutoSize
$zip.Dispose()
Write-Host ("Final PPTX size: {0:N2} MB" -f ((Get-Item $OutPptx).Length / 1MB))

# Kiem tra video nhung co am thanh that (stream aac) bang ffprobe neu co
$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
if ($ffprobe) {
    $streams = & $ffprobe.Source -v error -show_entries stream=codec_type,codec_name -of csv=p=0 $VideoPath
    Write-Host ("Video streams: {0}" -f ($streams -join "; "))
    if (-not ($streams -match "aac")) { Write-Warning "Video khong co stream AAC!" }
}
