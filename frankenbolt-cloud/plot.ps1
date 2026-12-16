Add-Type -AssemblyName System.Drawing
$data=Get-Content -Raw (Join-Path $PSScriptRoot 'box.json') | ConvertFrom-Json
$bmp=[Drawing.Bitmap]::new(1480,450)
$g=[Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode='AntiAlias'
$g.Clear([Drawing.Color]::FromArgb(249,247,239))
$ink=[Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(31,43,43))
$large=[Drawing.Font]::new('Georgia',22)
$small=[Drawing.Font]::new('Segoe UI',14)
$g.DrawString('Frankenbolt   /   25 seconds in a simulated box',$large,$ink,30,18)
$g.DrawString('Each path starts at the centre. Darker marks show later movement. The red dot marks the end.',$small,$ink,31,69)
$j=0
foreach($key in 'previous','soft','strong','pair'){
  $x=36+360*$j
  $r=$data.$key
  $g.DrawString(@('Previous brain','Soft cloud','Strong cloud','Paired cloud')[$j],$small,$ink,$x,121)
  $g.DrawRectangle([Drawing.Pens]::Gray,$x,173,312,182)
  $px=$x+156
  $py=264
  foreach($s in $r.trace){
    $xx=$x+156+1300*$s.pos[0]
    $yy=264-1300*$s.pos[1]
    $pen=[Drawing.Pen]::new([Drawing.Color]::FromArgb([int](45+8*$s.t),0,87,89),4)
    $g.DrawLine($pen,[float]$px,[float]$py,[float]$xx,[float]$yy)
    $pen.Dispose()
    $px=$xx
    $py=$yy
  }
  $g.FillEllipse([Drawing.Brushes]::Firebrick,[float]($px-6),[float]($py-6),12,12)
  $g.DrawString(('{0:N1} cm travelled' -f ($r.travel*100)),$small,$ink,$x,375)
  $j++
}
$bmp.Save((Join-Path $PSScriptRoot 'paths.png'),[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
