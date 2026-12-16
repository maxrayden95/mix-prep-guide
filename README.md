# How to prepare your tracks for mixing

A checklist, export settings for seven DAWs, and a small script that checks your WAV files before you send them to a mixing engineer.

Maintained by [Major Mixing](https://majormixing.com/), an online mixing and mastering studio. It works for any engineer, not only for us.

## The short version

- One WAV file per track, 24-bit, at the sample rate of your session. No MP3.
- Every file starts at the same point and has the same length, even if the part plays for four bars.
- Nothing on the master bus: no limiter, no compressor, no EQ.
- Peaks around -6 dBFS, no clipping, normalize off.
- Names that say what the track is: `Kick`, `Bass_DI`, `Lead_Verse`.
- A rough mix, the tempo and one or two reference songs in the same folder.

## Stems or multitracks?

People say "stems" for both. Multitracks are the single tracks: kick, snare, bass, lead vocal. Stems are groups: all drums in one file, all vocals in another. For a mix, send multitracks. If someone asks you for stems, ask which of the two they mean.

## Before you export

1. Save a copy of the project with "for mixing" in the name.
2. Delete muted takes and tracks that aren't in the song.
3. Finish comping, tuning and timing, or tell the engineer you want that done.
4. Cut noise between phrases and put short fades on every edit.
5. Switch off EQ, compression and reverb that you only added for the rough mix.
6. If an effect is part of the sound, such as an amp or a special delay, export the track twice: `Gtr_1_Dry` and `Gtr_1_Wet`.
7. Play the loudest part of the song and look at the meters.

## Export settings by DAW

| DAW | Where | Watch out for | Full guide |
|---|---|---|---|
| Ableton Live | Export Audio/Video, Rendered Track: All Individual Tracks | Turn off Normalize, Render as Loop, and Include Return and Main Effects | [Ableton](https://majormixing.com/how-to-export-multitrack-in-ableton/) |
| Cubase Pro | File > Export > Audio Mixdown, Channel Selection: Multiple | Artist and Elements export one channel at a time | [Cubase](https://majormixing.com/how-to-export-multitrack-in-cubase/) |
| FL Studio | WAV export with Split mixer tracks | A sound routed straight to the Master gets no file of its own | [FL Studio](https://majormixing.com/how-to-export-multitrack-in-fl-studio/) |
| GarageBand (Mac) | Solo a track, Share > Export Song to Disk, repeat | Turn off "Export projects at full volume" and set a cycle area over the whole song | [GarageBand](https://majormixing.com/how-to-export-multitrack-in-garageband/) |
| Logic Pro | File > Export > All Tracks as Audio Files | Normalize can change the gain of each file | [Logic Pro](https://majormixing.com/how-to-export-multitrack-in-logic-x/) |
| Pro Tools | Track Bounce with a timeline selection | Without a selection, each file ends at its own last sample | [Pro Tools](https://majormixing.com/how-to-export-multitrack-in-pro-tools/) |
| REAPER | File > Render, Source: Selected tracks (stems) | Leave normalizing off | [REAPER](https://majormixing.com/how-to-export-multitrack-in-reaper/) |

## Check the files in your browser

If you don't use Python, drop the folder into the [free stem check](https://majormixing.com/check-stems/) on our site. It also listens for noise, hum, phase problems and hard cuts, which the script below doesn't do. The files are read on your computer and aren't uploaded.

## Check the files with a script

`check_stems.py` reads a folder of WAV files and lists what an engineer would write back to you about. It needs Python 3.8 or newer and nothing else. Files stay on your computer.

```bash
python3 check_stems.py "My Song/Stems"
```

Output from a test folder:

```text
CHECK Audio 07.wav    48000 Hz  16-bit       1 ch      4.00 s  peak   -6.0 dBFS
        - 16-bit, export 24-bit if you can
        - name does not say what it is
ok    Bass_DI.wav     48000 Hz  24-bit       1 ch      4.00 s  peak   -6.0 dBFS
CHECK FX.wav          48000 Hz  24-bit       1 ch      4.00 s  peak   -inf dBFS
        - silent or almost silent
CHECK Gtr_1_Dry.wav   44100 Hz  24-bit       1 ch      4.00 s  peak   -6.0 dBFS
        - 44100 Hz, most files are 48000 Hz
ok    Kick.wav        48000 Hz  24-bit       1 ch      4.00 s  peak   -6.0 dBFS
CHECK Kick_copy.wav   48000 Hz  24-bit       1 ch      4.00 s  peak   -6.0 dBFS
        - same audio as Kick.wav
CHECK Lead_Verse.wav  48000 Hz  24-bit       1 ch      3.20 s  peak   -6.0 dBFS
        - 0.80 s shorter than the longest file
CHECK Pad.wav         48000 Hz  24-bit       2 ch      4.00 s  peak   -6.0 dBFS
        - stereo file with identical sides, could be mono
CHECK Snare_Top.wav   48000 Hz  24-bit       1 ch      4.00 s  peak    0.0 dBFS
        - reaches 0 dBFS, listen for clipping
ok    Synth.wav       48000 Hz  32-bit float 2 ch      4.00 s  peak   -3.1 dBFS
CHECK Broken.wav
        - not a standard WAV file
CHECK Choir.mp3
        - lossy format, export WAV instead

12 files, 9 to look at.
```

It finds:

- mixed sample rates
- files shorter than the rest
- files that reach 0 dBFS
- silent files
- two files with the same audio
- stereo files with identical left and right sides
- 16-bit exports, MP3 files and names like `Audio 07`

Add `--csv report.csv` to save the report. The script can't hear a bad edit or an out-of-tune take, so listen to the files once too. A file that reaches 0 dBFS isn't always clipped, and a short file isn't always wrong. It only tells you where to look.

## What to put in the folder

```text
Artist - Song/
  Stems/
    Kick.wav
    Snare_Top.wav
    Bass_DI.wav
    Lead_Verse.wav
  Rough_Mix.wav
  Notes.txt
```

A template for `Notes.txt` is in [NOTES-TEMPLATE.txt](NOTES-TEMPLATE.txt).

## Common questions

**Should I leave my vocal effects on?**
Leave on what makes the part sound the way it does. Switch off what you added to make the rough mix easier to listen to. If you're not sure, send a dry and a wet version.

**44.1 or 48 kHz?**
Whatever the session is. Converting to a higher rate adds nothing.

**Do I need dither?**
Not at this stage. Dither belongs at the last step, when the master goes down to 16-bit.

**How loud should the files be?**
Peaks around -6 dBFS are fine. Loudness gets decided in mixing and mastering.

## Corrections

DAW menus change. If a setting here is out of date, open an issue with your DAW version.

## License

Text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Script: MIT, see [LICENSE](LICENSE).
