# One request per process. Speech data is never parsed as PowerShell.
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$job = [Console]::ReadLine() | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$rec = $null
$synth = $null
$buffer = $null
try {
    if ($job.mode -eq 'devices') {
        $synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
        $voices = @($synth.GetInstalledVoices() | Where-Object Enabled | ForEach-Object { $_.VoiceInfo.Name })
        $languages = @([System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | ForEach-Object { $_.Culture.Name })
        @{voices=$voices; languages=$languages} | ConvertTo-Json -Compress
        return
    }
    if ($job.mode -in 'speak','render','probe') {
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
    if ($job.mode -eq 'listen') {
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
