# One request per process. Speech data is never parsed as PowerShell.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$job = [Console]::ReadLine() | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$rec = $null
$synth = $null
$buffer = $null
try {
    if ($job.mode -eq 'fixtures') {
        $synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(16000,16,1)
        $rows = foreach ($sample in $job.samples) {
            $synth.SelectVoice($sample.voice)
            $synth.Rate = $sample.rate
            $buffer = [IO.MemoryStream]::new()
            $synth.SetOutputToAudioStream($buffer,$format)
            $synth.Speak($sample.text)
            $synth.SetOutputToNull()
            [Convert]::ToBase64String($buffer.ToArray())
            $buffer.Dispose()
        }
        ConvertTo-Json -InputObject @($rows) -Compress
        return
    }
    if ($job.mode -eq 'devices') {
        $synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        $voices = @($synth.GetInstalledVoices() | Where-Object Enabled | ForEach-Object { $_.VoiceInfo.Name })
        $languages = @([System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | ForEach-Object { $_.Culture.Name })
        @{voices=$voices; languages=$languages} | ConvertTo-Json -Compress
        return
    }
    if ($job.mode -in 'speak','render','probe','wave') {
        $synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        if ($job.voice) { $synth.SelectVoice($job.voice) }
        if ($job.mode -eq 'speak') {
            $synth.SetOutputToDefaultAudioDevice()
        } else {
            $buffer = [IO.MemoryStream]::new()
            $synth.SetOutputToWaveStream($buffer)
        }
        $synth.Speak($job.text)
        $synth.SetOutputToNull()
        if ($job.mode -eq 'wave') {
            @{wave=[Convert]::ToBase64String($buffer.ToArray())} | ConvertTo-Json -Compress
            return
        }
        if ($job.mode -ne 'probe') {
            @{bytes=$buffer.Length} | ConvertTo-Json -Compress
            return
        }
        if ($job.silent) {
            # Zero only the PCM payload of our synthetic wave.
            $bytes = $buffer.ToArray()
            $at = 12
            while ([Text.Encoding]::ASCII.GetString($bytes,$at,4) -ne 'data') {
                $at += 8 + [BitConverter]::ToInt32($bytes,$at+4)
            }
            $buffer.Position = $at+8
            $buffer.Write([byte[]]::new($bytes.Length-$at-8),0,$bytes.Length-$at-8)
        }
        $buffer.Position = 0
    }
    $rec = [System.Speech.Recognition.SpeechRecognitionEngine]::new([Globalization.CultureInfo]::GetCultureInfo('en-US'))
    if ($job.phrases) {
        $choices = [System.Speech.Recognition.Choices]::new([string[]]$job.phrases)
        $builder = [System.Speech.Recognition.GrammarBuilder]::new($choices)
        $builder.Culture = $rec.RecognizerInfo.Culture
        $rec.LoadGrammar([System.Speech.Recognition.Grammar]::new($builder))
    } else {
        $rec.LoadGrammar([System.Speech.Recognition.DictationGrammar]::new())
    }
    if ($job.mode -eq 'pcm') {
        $format = [System.Speech.AudioFormat.SpeechAudioFormatInfo]::new(16000,16,1)
        $buffer = [IO.MemoryStream]::new([Convert]::FromBase64String($job.pcm))
        $rec.SetInputToAudioStream($buffer,$format)
    } elseif ($job.mode -eq 'listen') {
        $rec.SetInputToDefaultAudioDevice()
        [Console]::Error.WriteLine('Listening now. Speak one question.')
    } elseif ($job.mode -eq 'probe') {
        $rec.SetInputToWaveStream($buffer)
    } else { throw 'Unknown speech mode' }
    $answer = $rec.Recognize([TimeSpan]::FromSeconds(7))
    @{text=[string]$answer.Text; confidence=[double]$answer.Confidence} | ConvertTo-Json -Compress
} finally {
    if ($rec) { $rec.Dispose() }
    if ($synth) { $synth.Dispose() }
    if ($buffer) { $buffer.Dispose() }
}
