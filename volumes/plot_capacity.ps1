# Plot all four timings in the first test scene and the complete endpoint distributions.
param([ValidateSet(11,29,47)][int]$Seed=47, [string]$OutFile="choices-$Seed.png")
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$data=Get-Content -Raw (Join-Path $PSScriptRoot "results/capacity_transfer.json") | ConvertFrom-Json
$bmp=[Drawing.Bitmap]::new(1320,720)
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
$colors=@('#a33c23','#236460','#354b92','#986409')
$cap=($data.results | Where-Object {$_.seed -eq $Seed -and $_.job -eq 'capacity'}).tests[0]
$food=($data.results | Where-Object {$_.seed -eq $Seed -and $_.job -eq 'food'}).tests[0]
Write-PlotText 42 21 'One pulse, four possible journeys' 39 $ink Near Georgia
Write-PlotText 1276 34 "SEED $Seed     /     FIRST 40 TICKS" 17 $faint Far
Write-PlotText 42 78 'The creature starts at the cross facing right. Only the pulse timing changes within each world.' 21 $ink Near
Add-PlotLine 42 127 1278 127 1 $faint
$heads=@('Four paths in one world','Selected for distinct outcomes','Selected for meals')
for($i=0;$i -lt 3;$i++){
  $cx=230+430*$i; $cy=378; $scale=11.2
  Write-PlotText $cx 148 $heads[$i] 23 $ink Center Georgia
  if($i -eq 0){$scale=13.2}
  foreach($q in $data.goals){
    $x=$cx+$scale*$q[0];$y=$cy-$scale*$q[1]
    Add-PlotDot $x $y 4.5 '#b69e7b'
    Add-PlotDot $x $y 3 $paper
  }
  if($i -eq 0){
    for($k=3;$k -ge 0;$k--){
      $path=$cap.example[$k].path
      for($t=0;$t -lt 40;$t++){
        $x=$cx+$scale*$path[$t][0];$y=$cy-$scale*$path[$t][1]
        $u=$cx+$scale*$path[$t+1][0];$v=$cy-$scale*$path[$t+1][1]
        $col=if($t -le 5*($k+1)){$ink}else{$colors[$k]}
        Add-PlotLine $x $y $u $v 3.8 $col
        Add-PlotDot $u $v 1.9 $col
      }
      Add-PlotDot $u $v 6 $colors[$k]
    }
  }else{
    $r=if($i -eq 1){$cap}else{$food}
    foreach($row in $r.raw){
      for($k=0;$k -lt 4;$k++){
        Add-PlotDot ($cx+$scale*$row[$k][0]) ($cy-$scale*$row[$k][1]) 1.9 $colors[$k]
      }
    }
  }
  Add-PlotLine ($cx-7) $cy ($cx+7) $cy 2.8 $ink
  Add-PlotLine $cx ($cy-7) $cx ($cy+7) 2.8 $ink
  if($i -eq 0){$caption='Distinct outcomes, first test world'}
  else{$caption='Mean target miss  '+$r.choices.miss.ToString('F2',[Globalization.CultureInfo]::InvariantCulture)+' units'}
  Write-PlotText $cx 579 $caption 18
}
Add-PlotLine 42 620 1278 620 1 $faint
for($k=0;$k -lt 4;$k++){
  $x=53+155*$k
  Add-PlotDot $x 651 7 $colors[$k]
  Write-PlotText ($x+18) 638 "Tick $(5*($k+1))" 19 $ink Near
}
Write-PlotText 1277 638 'Open circles mark the 16 destinations assigned after training.' 18 $ink Far
Write-PlotText 42 676 'Each dot plot shows all 1,024 endpoints across 256 new worlds. The two plots use the same scale.' 18 $faint Near
$stream=[IO.File]::Open([IO.Path]::GetFullPath($OutFile),'CreateNew')
try {$bmp.Save($stream,[Drawing.Imaging.ImageFormat]::Png)}
finally {$stream.Dispose();$canvas.Dispose();$bmp.Dispose()}
