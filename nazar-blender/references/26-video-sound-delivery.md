# 26 Video, sound, delivery
[Sn] = the list at the end. 4.5 LTS. Scripts not run. Platform figures read 26 Dec 2026: re-read before a job. Timing and loop mechanics: ch. 23. Frame queues: ch. 22.

## 1 What it is for
Turn finished frames into files a platform accepts without spoiling colour or sharpness. Cutting long films, mixing and grading belong in a dedicated editor; the Sequencer covers joins, titles, one sound track and encoding.

## 2 How it works
A container (MP4, MOV, MKV, WebM) holds a video stream (codec) and an audio stream [S25]. H.264 4:2:0 stores brightness at full size and colour at quarter size, through a matrix (BT.709 for HD SDR) that the file should declare [S31]. An MP4 has an index box, `moov`; players on the web want it before the data [S31][S33].

## 3 Steps
1. **Frames.** PNG (or EXR master), numbered, never straight to video [S23][S24]. Name `shot_####.png`; settings file beside them.
2. **Check frames.** Count = end - start + 1; every file opens; no zero bytes (R07).
3. **Master per shape.** Render or crop each aspect (16:9, 9:16, 1:1, 4:5) on purpose; do not let a platform crop a label.
4. **Cut.** New scene, Sequencer, add the image sequence; output size = frame size (mismatch auto-scales and can clip) [S30]. The Sequencer does not read multilayer EXR [S24].
5. **Colour.** That scene: view transform Standard, sequencer space sRGB (R08) [S21].
6. **Sound.** Add a sound strip; export AAC, 48 kHz.
7. **Encode.** MPEG-4 container, H.264, quality High or Perceptually Lossless, speed Good or Best.
8. **Move the moov box** (E1) and **verify** (script below). 9. Watch it on a phone.

```python
# not run. https://docs.blender.org/api/4.5/bpy.types.FFmpegSettings.html
import bpy, pathlib
def encode(frames_dir, out, fps=30, audio=None):
    files = sorted(pathlib.Path(frames_dir).glob('*.png'))
    assert files and all(f.stat().st_size for f in files)
    img = bpy.data.images.load(str(files[0])); w, h = img.size
    assert w % 2 == 0 and h % 2 == 0
    sc = bpy.data.scenes.new('encode')
    sc.view_settings.view_transform = 'Standard'
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, 100, fps
    se = sc.sequence_editor_create()
    s = se.strips.new_image('frames', str(files[0]), channel=1, frame_start=1)
    for f in files[1:]:
        s.elements.append(f.name)
    s.frame_final_duration = len(files)          # 5.1+: s.duration
    if audio:
        se.strips.new_sound('sound', audio, channel=2, frame_start=1)
    sc.frame_start, sc.frame_end = 1, len(files)
    r.image_settings.file_format = 'FFMPEG'      # 5.0+: set media_type = 'VIDEO' first
    f = r.ffmpeg
    f.format, f.codec = 'MPEG4', 'H264'
    f.constant_rate_factor, f.ffmpeg_preset = 'HIGH', 'GOOD'
    f.gopsize = max(1, fps // 2)
    f.audio_codec, f.audio_mixrate, f.audio_bitrate = ('AAC' if audio else 'NONE'), 48000, 384
    r.filepath = out
    bpy.ops.render.render(animation=True, scene=sc.name)
```
```python
# not run, plain Python: is moov before mdat? (ISO box = 4 bytes size, 4 bytes name)
def boxes(path):
    out = []
    with open(path, 'rb') as f:
        while len(h := f.read(8)) == 8:
            size, name, head = int.from_bytes(h[:4], 'big'), h[4:], 8
            if size == 1: size, head = int.from_bytes(f.read(8), 'big'), 16
            out.append(name.decode('latin1'))
            if size == 0: break
            if size < head: raise ValueError('bad box')
            f.seek(size - head, 1)
    return out
# assert b.index('moov') < b.index('mdat')
```
Outside Blender (numpy frames to ffmpeg), convert and declare the matrix:
`-vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart` (R02, R03); with imageio-ffmpeg add `macro_block_size=1` (R04).

## 4 Settings
### Blender encode
| Setting | Value | Why | Limit |
|---|---|---|---|
| Quality (CRF) | High = 20, Perceptually Lossless = 17, Medium = 23 (default) | source values [S27] | 10-bit is remapped |
| Speed | Good (x264 medium); Best (slower) | [S27] | time |
| GOP | half the frame rate | YouTube [S31] | larger = smaller file |
| Profile | x264 picks it | some ad slots ask Main or Baseline [S37]: encode those with ffmpeg | |
| Pixel format | 4:2:0, BT.709, set by Blender 4.4+ [S27][S28] | | thin saturated lines soften |
| 10 bit | masters, smooth gradients | H.264, H.265, AV1 [S23] | some players fail |
| Master | ProRes 422 HQ or FFV1; 4444 or FFV1 keeps alpha [S23][S25] | | large |

### Delivery (platform pages)
| Slot | Shape and size | Rate, codec | Limits |
|---|---|---|---|
| YouTube | 16:9 1920x1080 or 3840x2160 | H.264 High; 8 / 12 Mbps at 1080p; 35-45 Mbps 4K [S31] | keep recorded fps |
| YouTube Shorts | vertical or square | as above | up to 3 min [S32] |
| Instagram Reel (API) | 9:16, max 1920 wide | H.264 or HEVC, 23-60 fps, max 25 Mbps, AAC 128k [S33] | 3 s-15 min, 300 MB |
| TikTok ad | 9:16 min 540x960 (send 1080x1920) | min 516 kbps [S34] | 500 MB, 10 min |
| LinkedIn ad | 4:5 1080x1350; 16:9; 1:1 | H.264, "less than 30 FPS" [S35] | 500 MB, 3 s-30 min |
| Amazon Sponsored Brands | 16:9 only | Main/Baseline, max 30 fps, 4 Mbps+ [S37] | 6-45 s, 500 MB |
| Behance upload | max 1280 wide | [S36] | under 1 GB; embed for full width |
24 fps fits every row read; 30 fps meets all but LinkedIn's "less than 30" wording (29.97 or 25 is safe there).

### Sound
AAC-LC or Opus, 48 kHz; stereo 384 kbps for YouTube [S31], 128 kbps Instagram [S33]. Broadcast: -23 LUFS, peak -1 dBTP [S40] (R16). No platform loudness number confirmed for social. Use only licensed or own sound, and keep the licence with the job [unsourced]. `-b` starts with no audio device [S51].

### Loops
Frame N+1 equals frame 1; render 1..N (ch. 23 R18). Encode exactly N frames; an audio tail longer than the picture breaks the loop (trim to N/fps). For footage or a simulation that does not repeat, find the cut with E2. A loop can still hitch in a given player; watch it three rounds.

## 5 Rules
Examples: a bottle turntable (24 fps, 192 frames, 9:16 and 1:1 rendered separately); a chair assembly film (16:9, sound, eased keys, holds at both ends); a phone screen reveal (watch for banding in dark gradients: 10-bit master, check the 8-bit delivery; no flashing over R15).

## 6 Lessons
- Our pack-film engine writes faststart and High profile, but feeds RGB to ffmpeg with no matrix conversion or colour tags, so by ffmpeg's default it encodes BT.601 untagged (read from its code, not yet measured: T4) [S52][S41].
- Frames exist that a resume will trust: our queues already stop at the first missing output of a new run (ch. 22).

## 7 Faults
| You see | Cause | Fix |
|---|---|---|
| Film darker or flatter than the frames | view transform applied again | Standard (R08) |
| Reds or greens shift after encode | 601/709 mix | R03 |
| Slow start on a web page | moov at end | R02 |
| 1088 px high, soft type | macro block resize | R04 |
| Encode fails on odd size | H.264 needs even width and height [S25] | render even sizes |
| Resumed film has a black or cut frame | skipped bad file | R07 |
| Banding in a dark sweep | 8 bit, heavy compression | 10-bit master, fine grain (ch. 21), higher bitrate |
| Video file unplayable after a crash | rendered straight to video [S23] | frames first |
| Old script: no attribute `frame_final_duration` | renamed 5.1 | `duration` (speed_film S20) |

## 8 Engines, sources, versions
Engines: E1 moov mover (public domain), E2 loop finder, E6 loudness meter, E7 imageio-ffmpeg as library.
| Version | Change |
|---|---|
| 4.4 | H.265 output, 10/12-bit video, BT.709 declared; `Sequence` types became `Strip` [S28] |
| 4.5 | FFV1 10/12/16 bit; HDR preview [S28] |
| 5.0 | Sequencer uses its own "Sequencer Scene" (check which scene owns output settings); HDR PQ/HLG video (H.265 or AV1) [S28][S29] |
| 5.1 | custom CRF value; audio above 384 kbps; strip timing properties renamed [S29] |
| 5.2-5.3 | streams and editing tools; optional hardware decoding 5.3 [S28] |
5.3.1 and main still set no faststart [S27].

## Sources
- [S21] colour management, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/color_management.rst
- [S23] output properties, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/output/properties/output.rst
- [S24] rendering animations, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/render/output/animation.rst
- [S25] video formats, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/files/media/video_formats.rst
- [S27] movie_write.cc 4.5, v5.3.1, main; DNA_scene_types.h, https://raw.githubusercontent.com/blender/blender/blender-v4.5-release/source/blender/imbuf/movie/intern/movie_write.cc
- [S28] Sequencer notes 4.3-5.3, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/<version>/sequencer.md
- [S29] 5.0, 5.1 pipeline notes, https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.0/pipeline_io.md ; https://projects.blender.org/blender/blender-developer-docs/raw/branch/main/docs/release_notes/5.1/pipeline_io.md
- [S30] image strips, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/video_editing/edit/montage/strips/image.rst
- [S31] YouTube upload settings, Google (undated), https://support.google.com/youtube/answer/1722171
- [S32] YouTube 3-minute Shorts, https://support.google.com/youtube/answer/15424877
- [S33] Meta, IG User Media, Reel specifications, https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media
- [S34] TikTok in-feed ad specs, updated June 2026, https://ads.tiktok.com/help/article/video-ads-specifications
- [S35] LinkedIn video ad specs ("5 months ago"), https://www.linkedin.com/help/linkedin/answer/a424737
- [S36] Behance guide, updated 2020-10-27, https://help.behance.net/hc/en-us/articles/204484624
- [S37] Amazon Ads, Sponsored Brands video, https://advertising.amazon.com/resources/ad-specs/sponsored-brands-video
- [S40] EBU R 128, v Nov 2023, https://tech.ebu.ch/docs/r/r128.pdf
- [S41] FFmpeg libswscale (LGPL-2.1+, read only), https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libswscale/swscale.h (and utils.c)
- [S51] command line, https://projects.blender.org/blender/blender-manual/raw/branch/blender-v4.5-release/manual/advanced/command_line/arguments.rst
- [S52] Own notes or measurement, no public link

