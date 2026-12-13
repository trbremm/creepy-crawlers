# Windows PowerShell or pwsh on Windows. Plot measured body coordinates.
param([ValidateRange(0,79)][int]$Tick=32, [string]$OutFile="buds-$Tick.png")
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$lines=(Get-Content -Raw (Join-Path $PSScriptRoot 'results/genome_buds.json') | ConvertFrom-Json).lines
$bmp=[Drawing.Bitmap]::new(1260,800)
$canvas=[Drawing.Graphics]::FromImage($bmp)
$canvas.SmoothingMode='AntiAlias'
$canvas.TextRenderingHint='AntiAliasGridFit'
$ink='#492e1e'; $paper='#fcf1da'; $faint='#946d49'; $green='#21635e'; $rust='#a64c27'
function Get-PlotColor($hex) { [Drawing.ColorTranslator]::FromHtml($hex) }
function Write-PlotText($x,$y,$s,$size=18,$color=$ink,$align='Center',$face='Segoe UI'){
    $font=[Drawing.Font]::new($face,[single]$size,[Drawing.GraphicsUnit]::Pixel)
    $brush=[Drawing.SolidBrush]::new((Get-PlotColor $color))
    $format=[Drawing.StringFormat]::new()
    $format.Alignment=$align
    $canvas.DrawString([string]$s,$font,$brush,[single]$x,[single]$y,$format)
    $format.Dispose(); $font.Dispose(); $brush.Dispose()
}
function Add-PlotLine($x,$y,$u,$v,$w,$color){
    $pen=[Drawing.Pen]::new((Get-PlotColor $color),[single]$w)
    $canvas.DrawLine($pen,[single]$x,[single]$y,[single]$u,[single]$v)
    $pen.Dispose()
}
function Add-PlotDot($x,$y,$r,$color){
    $brush=[Drawing.SolidBrush]::new((Get-PlotColor $color))
    $canvas.FillEllipse($brush,[single]($x-$r),[single]($y-$r),[single](2*$r),[single](2*$r))
    $brush.Dispose()
}
$canvas.Clear((Get-PlotColor $paper))
Write-PlotText 42 21 'One cell, three ways to grow' 39 $ink Near Georgia
Write-PlotText 1214 34 "FIRST TEST WORLD     /     TICK $Tick" 17 $faint Far
Write-PlotText 42 76 'Each body faces right. Lines join cells that communicate. A double line means signals travel both ways.' 20 $ink Near
Add-PlotLine 42 118 1218 118 1 $faint
for($i=0;$i -lt 3;$i++){
    $line=$lines[$i]; $cx=225+405*$i; $cells=$line.trace[$Tick].cells
    $links=0
    foreach($a in $cells){
        $links+=$a.inputs.Count
        foreach($b in $cells){
            if($a.id -ge $b.id){continue}
            $count=[int]($a.inputs -contains $b.id)+[int]($b.inputs -contains $a.id)
            if(!$count){continue}
            $x=$cx+40*$a.x; $y=322-40*$a.y; $u=$cx+40*$b.x; $v=322-40*$b.y
            Add-PlotLine $x $y $u $v (2*$count) $ink
            if($count -eq 2){Add-PlotLine $x $y $u $v 1.6 $paper}
        }
    }
    foreach($c in $cells){
        $x=$cx+40*$c.x; $y=322-40*$c.y
        if($c.id -eq 0){
            Add-PlotDot $x $y 14 $rust
            Add-PlotDot $x $y 12 $paper
            Add-PlotDot $x $y 9 $rust
        }else{Add-PlotDot $x $y 9 $green}
        Add-PlotDot $x $y 3 $paper
    }
    Write-PlotText $cx 133 "Lineage $($line.seed)" 23 $ink Center Georgia
    Write-PlotText $cx 161 "$($cells.Count) cells   /   $links directed links" 17 $faint
}
Add-PlotDot 55 469 9 $rust
Write-PlotText 73 456 'Motor seed' 18 $ink Near
Add-PlotDot 233 469 9 $green
Write-PlotText 250 456 'Descendant' 18 $ink Near
Add-PlotLine 1000 469 1080 469 2 $ink
Write-PlotText 1091 456 '2 units' 18 $ink Near
Add-PlotLine 42 500 1218 500 1 $faint
Write-PlotText 42 516 'Living cells through time' 26 $ink Near Georgia
Write-PlotText 1210 522 'Mean across 256 episodes per lineage' 18 $faint Far
for($i=0;$i -lt 3;$i++){
    $left=79+405*$i; $m=$lines[$i].tests.live
    foreach($n in 0,4,8){
        $y=705-15*$n
        Add-PlotLine $left $y ($left+310) $y 1 '#d7c09d'
        Write-PlotText ($left-12) ($y-11) $n 16 $faint Far
    }
    $mark=$left+310*$Tick/80
    Add-PlotLine $mark 571 $mark 705 1.5 $rust
    $end=($m.runs | Measure-Object -Property end -Average).Average
    $series=@($m.age | ForEach-Object {$_/256})+@($end)
    for($t=0;$t -lt 80;$t++){
        $x=$left+310*$t/80
        Add-PlotLine $x (705-15*$series[$t]) ($x+310/80) (705-15*$series[$t+1]) 3 $green
    }
    foreach($t in 0,40,80){Write-PlotText ($left+310*$t/80) 711 $t 16 $faint}
    Write-PlotText ($left+155) 748 ('{0:F2} cells left at tick 80' -f $end)
}
$stream=[IO.File]::Open([IO.Path]::GetFullPath($OutFile),'CreateNew')
try {$bmp.Save($stream,[Drawing.Imaging.ImageFormat]::Png)}
finally {$stream.Dispose();$canvas.Dispose();$bmp.Dispose()}
