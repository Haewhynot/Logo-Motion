# Prompt library

Copy, paste, replace the `<angle brackets>`. Attach your files in the same message. English first, Vietnamese for the most-used ones.

## Table of contents
1. [Start a project](#1-start-a-project)
2. [Analyse a reference](#2-analyse-a-reference)
3. [Adjust the picture](#3-adjust-the-picture)
4. [Add sound (after picture lock)](#4-add-sound-after-picture-lock)
5. [Fix timing, volume or mismatch](#5-fix-timing-volume-or-mismatch)
6. [Export](#6-export)
7. [Second-opinion pass with another AI](#7-second-opinion-pass-with-another-ai)
8. [Vietnamese versions](#8-vietnamese-versions)

## 1. Start a project

```
Use the logo-reveal skill.
Attached: my logo (<logo.png>), a reference video for the logo's motion (<logo_ref.mp4>),
a reference video for the text appearing (<text_ref.mp4>) and, optionally, a style image (<style.png>) whose look I want on my logo.
Brand text: "<NAME>", tagline: "<TAGLINE>". Colours: <hex, hex>.
Deliver: one HTML file, then square 1080x1080 and vertical 1080x1920 MP4s at 60 fps. End on the logo.
I have no animation experience; explain any technical word briefly.
```

## 2. Analyse a reference

```
Run analyze_reference.py on <logo_ref.mp4>. Show me the contact sheet and describe the motion in your own words:
what enters first, how it moves, how it settles, and the rhythm. List 3 bursts we should imitate and what each one should look like on my logo.
```

## 3. Adjust the picture

```
Export snapshots at 0, 1000, 2000, 3000, 4000, 5000, 6500, 8000, 9800 ms and show me the contact sheet.
Then change only <one thing: e.g. "the dots should fill the left page faster">. Do not touch any other timing.
```

## 4. Add sound (after picture lock)

```
The picture is locked. Read sound-design.md first.
Write the sound map as a table (event, time from the code, material, pitch, pan, loudness rule), wait for my OK, then implement it
with Web Audio so every time is derived from the picture constants. One musical key. Normalise to about -1 dBFS peak.
```

## 5. Fix timing, volume or mismatch

```
Timing: the <event> sound arrives <early/late> in the exported MP4. Find where its time is typed by hand and derive it from the picture constants instead.

Volume: export a draft, run verify_mp4.py and show me the loudness and true peak. If the peak is above -1 dBFS or the integrated loudness is below -20 LUFS, fix the gain staging.

Mismatch: the <event> sound does not feel like the motion. Describe the motion's speed profile, then reshape the sound's envelope so it peaks where the motion is fastest.
```

## 6. Export

```
Export with html-to-video: square 1080x1080 at 60 fps, then vertical 1080x1920 at 60 fps. Run verify_mp4.py on both and paste the reports.
```

## 7. Second-opinion pass with another AI

Useful when one assistant has been iterating for a long time: a fresh one catches what the first stopped seeing.

```
Here is an HTML animation with Web Audio sound and the skill instructions for sound design (sound-design.md).
Review ONLY the sound: for each visual event, is there a cue? Are times derived from the picture? Is the mix balanced (gain, pan, reverb, loudness)?
Return a list of concrete code changes, ordered by impact. Do not change the picture.
```

## 8. Vietnamese versions

**Bắt đầu dự án**
```
Dùng skill logo-reveal.
Đính kèm: logo của tôi (<logo.png>), video mẫu cho chuyển động của logo (<logo_ref.mp4>),
video mẫu cho chữ xuất hiện (<text_ref.mp4>) và (tuỳ chọn) ảnh phong cách (<style.png>) để áp dụng cho logo.
Tên thương hiệu: "<TÊN>", khẩu hiệu: "<KHẨU HIỆU>". Màu: <hex, hex>.
Kết quả: một file HTML, sau đó là MP4 vuông 1080x1080 và dọc 1080x1920 ở 60 fps, kết thúc dừng ở logo.
Tôi chưa có kinh nghiệm animation: hãy giải thích ngắn gọn các thuật ngữ kỹ thuật.
```

**Thêm âm thanh (sau khi chốt hình)**
```
Hình ảnh đã chốt. Hãy đọc sound-design.md trước.
Lập bảng sound map (sự kiện, thời điểm lấy từ code, chất liệu âm, cao độ, pan, quy tắc âm lượng), chờ tôi duyệt rồi mới viết code Web Audio,
mọi thời điểm phải suy ra từ hằng số của hình ảnh. Dùng một giọng nhạc duy nhất. Chuẩn hoá đỉnh khoảng -1 dBFS.
```

**Sửa lỗi âm thanh**
```
Âm thanh <sự kiện> bị <sớm/trễ/quá to/không hợp chuyển động> trong file MP4 xuất ra.
Hãy tìm chỗ thời điểm đang được gõ tay và đổi thành giá trị suy ra từ hằng số hình ảnh, rồi chạy verify_mp4.py và gửi báo cáo.
```
