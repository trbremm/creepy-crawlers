# Plot the first two-pulse win pair saved by hunger_pair.cjs.
param([string]$OutFile="hunger-pair.png")
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$data=Get-Content -Raw (Join-Path $PSScriptRoot "results/hunger_pair.json") | ConvertFrom-Json
$bmp=[Drawing.Bitmap]::new(1200,690)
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
Write-PlotText 42 21 'Three ticks change the exit' 39 $ink Near Georgia
Write-PlotText 1156 35 'CONTROLLER 47    /    WORLDS 374 AND 375' 16 $faint Far
Write-PlotText 42 80 'Each creature starts at the cross facing right. Food is the same distance away on opposite sides.' 20 $ink Near
Add-PlotLine 42 119 1158 119 1 $faint
$scale=36
for($i=0;$i -lt 2;$i++){
  $r=$data.pair[$i]; $cx=386+552*$i; $cy=373
  Write-PlotText ($cx-63) 135 "Pulse at tick $($r.chosen.t)" 23 $ink Center Georgia
  $fx=$cx+$scale*$r.target[0];$fy=$cy-$scale*$r.target[1]
  Add-PlotDot $fx $fy ($scale*0.8) '#efcf97'
  Add-PlotDot $fx $fy 7 $rust
  Write-PlotText ($fx-37) ($fy-13) 'Food' 18 $rust Far
  foreach($which in 'swapped','path'){
    $points=$r.$which
    $col=if($which -eq 'path'){$green}else{'#bd916d'}
    $width=if($which -eq 'path'){5}else{3}
    for($t=0;$t -lt 26;$t++){
      $x=$cx+$scale*$points[$t][0];$y=$cy-$scale*$points[$t][1]
      $u=$cx+$scale*$points[$t+1][0];$v=$cy-$scale*$points[$t+1][1]
      Add-PlotLine $x $y $u $v $width $col
      Add-PlotDot $u $v ($width/2) $col
    }
    Add-PlotDot $u $v 5 $col
  }
  $p=$r.path[$r.chosen.t];$x=$cx+$scale*$p[0];$y=$cy-$scale*$p[1]
  Add-PlotDot $x $y 8 $ink
  Add-PlotDot $x $y 5 $paper
  Add-PlotLine ($cx-8) $cy ($cx+8) $cy 3 $ink
  Add-PlotLine $cx ($cy-8) $cx ($cy+8) 3 $ink
  Write-PlotText ($cx-63) 586 "Ate by tick $($r.firstFull)    /    Tick $($r.other) missed" 18
}
Add-PlotLine 42 627 1158 627 1 $faint
Add-PlotLine 48 656 90 656 5 $green
Write-PlotText 103 642 'Learned timing' 18 $ink Near
Add-PlotLine 296 656 338 656 3 '#bd916d'
Write-PlotText 350 642 'Swapped timing' 18 $ink Near
Add-PlotDot 568 656 8 $ink
Add-PlotDot 568 656 5 $paper
Write-PlotText 588 642 'Pulse starts' 18 $ink Near
Write-PlotText 1156 642 'Paths shown through tick 26' 18 $faint Far
$stream=[IO.File]::Open([IO.Path]::GetFullPath($OutFile),'CreateNew')
try {$bmp.Save($stream,[Drawing.Imaging.ImageFormat]::Png)}
finally {$stream.Dispose();$canvas.Dispose();$bmp.Dispose()}
