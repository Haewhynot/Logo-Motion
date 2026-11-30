# Glossary / Bảng thuật ngữ

For people who have never made an animation or touched code. Each row: what it means, and **what to learn first** about it.
Dành cho người chưa từng làm animation hay viết code. Mỗi dòng: nghĩa của thuật ngữ và **mục chính cần học trước**.

## Table of contents
- [The files and languages](#the-files-and-languages)
- [Motion](#motion)
- [Sound](#sound)
- [Video and export](#video-and-export)
- [AI skills and tools](#ai-skills-and-tools)

## The files and languages

| Term | Meaning (EN) | Nghĩa (VI) | Learn first |
|---|---|---|---|
| **HTML** (HyperText Markup Language) | The file format of web pages | Định dạng file của trang web | Tags, elements, attributes |
| **CSS** (Cascading Style Sheets) | Rules for colours, sizes and layout | Quy tắc về màu, kích thước, bố cục | Selectors, colour values, flexbox |
| **JS** (JavaScript) | The language that makes a page do things | Ngôn ngữ giúp trang web "hành động" | Variables, functions, arrays, math |
| **DOM** (Document Object Model) | The page as a tree of objects that JS can change | Trang web dưới dạng cây đối tượng mà JS sửa được | `querySelector`, `setAttribute` |
| **SVG** (Scalable Vector Graphics) | Pictures described by shapes and curves, sharp at any size | Hình vẽ bằng hình khối và đường cong, nét luôn sắc ở mọi kích thước | `<path>`, `viewBox`, `fill`, `stroke`, `transform` |
| **viewBox** | The invisible coordinate grid of an SVG (here 1254 x 1254) | Hệ toạ độ của SVG (ở đây 1254 x 1254) | Width, height, origin at the top-left |
| **Path / Bezier curve** | A line defined by commands (`M` move, `L` line, `C` / `Q` curves, `A` arc) | Đường vẽ bằng lệnh (`M` di chuyển, `L` đường thẳng, `C`/`Q` cong, `A` cung tròn) | Anchor points and handles |
| **Raster vs vector** | Pixels (PNG, JPG) vs shapes (SVG). Only vector can be animated cleanly | Ảnh điểm (PNG, JPG) và ảnh vector (SVG); chỉ vector mới animate gọn | Why zooming blurs a PNG but not an SVG |
| **Python** | A language used here for helper scripts | Ngôn ngữ dùng cho các script phụ trợ | Running `python file.py`, `pip install` |
| **JSON** (JavaScript Object Notation) | A plain-text format for structured data | Định dạng văn bản cho dữ liệu có cấu trúc | Keys, values, brackets |

## Motion

| Term | Meaning (EN) | Nghĩa (VI) | Learn first |
|---|---|---|---|
| **Animation / frame** | A series of still pictures (frames) shown quickly | Chuỗi ảnh tĩnh (khung hình) phát nhanh | Time between frames |
| **FPS** (frames per second) | How many frames per second; 30, 60, 90 | Số khung hình mỗi giây | Why 60 looks smoother than 30 |
| **Timeline** | Everything placed on a time axis (ms) | Mọi sự kiện đặt trên trục thời gian (ms) | Start, end, duration |
| **ms** (millisecond) | 1/1000 of a second | 1/1000 giây | 1000 ms = 1 s |
| **Pure function** | Same input always gives the same output | Cùng đầu vào luôn cho cùng đầu ra | `render(t)` draws time `t` and nothing else |
| **Deterministic** | Reproducible: no randomness, no real-time clock | Lặp lại y hệt: không ngẫu nhiên, không phụ thuộc đồng hồ thật | Seeded random numbers |
| **Easing** | A curve that makes motion start/stop naturally | Đường cong làm chuyển động mở đầu/kết thúc tự nhiên | Ease-in, ease-out, "back" overshoot |
| **Spring (damped oscillator)** | Motion that overshoots and wobbles before settling | Chuyển động vượt quá rồi lắc lư trước khi ổn định | Stiffness vs damping |
| **Physics step / 240 Hz table** | Simulating motion in tiny equal time steps, then looking it up | Mô phỏng vật lý theo từng bước thời gian nhỏ rồi tra bảng | Why history-dependent motion needs a table |
| **Gravity / restitution** | Falling acceleration / how much speed a bounce keeps | Gia tốc rơi / phần tốc độ còn lại sau mỗi lần nảy | Bounce height shrinks every time |
| **Squash and stretch** | Soft objects flatten on impact and elongate in flight | Vật mềm bị dẹt khi va chạm, kéo dài khi bay | Keep volume constant |
| **Metaball / goo effect** | Blobs that melt into one another like ink | Các giọt dính vào nhau như mực | Blur then threshold the alpha |
| **Mask / clip path** | Show only part of something | Chỉ hiện một phần của đối tượng | Difference between mask (soft) and clip (hard) |
| **Stagger** | Elements start one after another, not together | Các phần tử bắt đầu lần lượt thay vì cùng lúc | Delay per item |
| **Sting / reveal / intro / outro** | A short branded animation at the start / end of a video | Đoạn animation thương hiệu ngắn ở đầu / cuối video | Typical length 3-12 s |

## Sound

| Term | Meaning (EN) | Nghĩa (VI) | Learn first |
|---|---|---|---|
| **Web Audio API** | The browser's built-in sound synthesiser | Bộ tổng hợp âm thanh có sẵn trong trình duyệt | Nodes connected into a graph |
| **AudioContext / OfflineAudioContext** | Real-time sound engine / one that renders to a buffer faster than real time | Bộ âm thanh chạy thời gian thực / bộ render ra bộ đệm nhanh hơn thời gian thực | Only the offline one can be exported |
| **Oscillator** | A generator of a tone (sine, triangle...) | Bộ tạo âm (sin, tam giác...) | Frequency in Hz = pitch |
| **Hz** (hertz) | Cycles per second; pitch of a note | Số chu kỳ mỗi giây; cao độ nốt | 440 Hz = concert A |
| **Envelope (attack, decay)** | How loudness rises and falls over time | Cách âm lượng tăng giảm theo thời gian | Fast attack = percussive |
| **Noise (white / pink)** | Random hiss; pink is softer | Tiếng xì ngẫu nhiên; "hồng" êm hơn | Filtered noise = whoosh |
| **Filter (low-pass, band-pass)** | Keeps some frequencies, removes others | Giữ một số tần số, loại bỏ phần còn lại | Cutoff frequency, Q |
| **Reverb / convolver** | The echo of a room | Tiếng vang của căn phòng | Dry vs wet signal |
| **Compressor** | Turns loud parts down so everything sits together | Hạ phần quá to để âm thanh đồng đều | Threshold, ratio |
| **Pan** | Left-right position of a sound | Vị trí trái-phải của âm thanh | -1 left, 0 centre, +1 right |
| **Pentatonic scale** | A 5-note scale whose notes never clash | Thang 5 âm, các nốt luôn hợp nhau | D major pentatonic: D E F# A B |
| **Foley / SFX** (sound effects) | Everyday-style sounds matched to actions | Hiệu ứng âm thanh khớp với hành động | One material per kind of thing |
| **dBFS** (decibels relative to full scale) | Digital level; 0 dBFS is the maximum before clipping | Mức tín hiệu số; 0 dBFS là mức tối đa trước khi méo | Why you keep peaks under -1 dBFS |
| **True peak** | The real maximum level after conversion (can exceed sample peaks) | Đỉnh thực của tín hiệu sau chuyển đổi | Clipping after AAC |
| **LUFS** (Loudness Units relative to Full Scale) | Perceived average loudness | Độ to trung bình cảm nhận được | Platforms normalise around a target |
| **Clipping** | Distortion from exceeding the maximum level | Méo tiếng do vượt mức tối đa | Gain staging |
| **A/V sync** (audio-video synchronisation) | Picture and sound line up in time | Hình và tiếng khớp thời gian | Same time origin, offline render |

## Video and export

| Term | Meaning (EN) | Nghĩa (VI) | Learn first |
|---|---|---|---|
| **MP4** | The common video container file | Định dạng file video phổ biến | Container vs codec |
| **Codec** | The method used to compress video / audio | Phương pháp nén video / âm thanh | H.264 for video, AAC for audio |
| **H.264** | The most widely supported video codec | Chuẩn nén video phổ biến nhất | Quality vs file size |
| **AAC** (Advanced Audio Coding) | The usual audio codec inside MP4 | Chuẩn nén âm thanh thường dùng trong MP4 | Bitrate 192-256 kbps |
| **CRF** (Constant Rate Factor) | x264 quality knob: lower = better and larger | Núm chất lượng của x264: thấp = đẹp hơn, nặng hơn | 14-18 is high quality |
| **yuv420p** | The pixel format almost every player accepts | Định dạng điểm ảnh mà hầu hết trình phát hỗ trợ | Needs even width and height |
| **BT.709** | The colour standard for HD video | Chuẩn màu cho video HD | Wrong matrix shifts browns and creams |
| **ffmpeg** | A free command-line tool for converting audio and video | Công cụ dòng lệnh miễn phí để chuyển đổi âm thanh/video | `ffmpeg -i in.mp4 out.gif` |
| **Headless browser** | A browser that runs with no window | Trình duyệt chạy không có cửa sổ | Why it can draw pages for a script |
| **Playwright** | A tool that controls a headless browser from Python | Công cụ điều khiển trình duyệt ẩn bằng Python | `page.screenshot()` |
| **Screenshot rendering** | Drawing frame `i`, photographing it, repeating | Vẽ khung hình thứ `i`, chụp lại, lặp lại | Why this beats screen recording |
| **Mux** | Combining separate video and audio into one file | Ghép video và âm thanh thành một file | Streams and containers |
| **Static range** | A stretch where nothing changes, drawn once | Đoạn không có thay đổi, chỉ vẽ một lần | Speeds up export |
| **Aspect ratio (1:1, 9:16)** | Width to height; square for feeds, 9:16 for Reels / Shorts / TikTok | Tỉ lệ rộng/cao; vuông cho feed, 9:16 cho video dọc | 1080 x 1080, 1080 x 1920 |

## AI skills and tools

| Term | Meaning (EN) | Nghĩa (VI) | Learn first |
|---|---|---|---|
| **Skill / `SKILL.md`** | A folder of instructions an AI assistant loads when the task matches | Thư mục hướng dẫn mà trợ lý AI nạp khi tác vụ phù hợp | Frontmatter `name` + `description` |
| **Frontmatter** | The `---` block at the top of `SKILL.md` | Khối `---` ở đầu `SKILL.md` | The description decides when the skill triggers |
| **Plugin / marketplace** | A packaged set of skills and a catalogue to install them from | Gói skill và danh mục để cài đặt | Claude Code `/plugin` commands |
| **Reference video** | A clip whose motion you study, not copy | Video mẫu để học chuyển động, không sao chép | Contact sheet, motion-energy curve |
| **Contact sheet** | Many frames tiled in one image | Nhiều khung hình ghép trong một ảnh | See a whole animation at once |
| **Picture lock** | The moment the visuals are final and sound work may start | Thời điểm hình ảnh chốt, bắt đầu làm âm thanh | Avoids re-doing sound |
