<div align="center">

# MAKE-A-MOTION-COPY

**Làm animation cho logo, có âm thanh, chỉ từ một ảnh phẳng. Không cần kinh nghiệm.**

Đưa cho trợ lý AI logo của bạn và một video mẫu. Nhận lại một file HTML chỉnh sửa được và video MP4 60 fps (vuông và dọc) với hiệu ứng âm thanh tổng hợp khớp từng chuyển động.

![demo](docs/demo-brand.gif)

[Bản demo có tiếng (MP4, 1,1 MB)](docs/demo-brand-60fps.mp4) · [English](README.md) · [Bảng thuật ngữ](docs/GLOSSARY.md) · [Bộ prompt](docs/PROMPTS.md)

</div>

---

## Đây là gì?

Hai **skill** (thư mục hướng dẫn mà trợ lý AI tự nạp khi yêu cầu của bạn phù hợp) kèm một ví dụ chạy được:

| Skill | Làm gì |
|---|---|
| [`logo-reveal`](skills/logo-reveal/SKILL.md) | Dựng animation thành **một file HTML + SVG + JavaScript**: phân tích video mẫu, vector hoá logo, viết chuyển động bằng vật lý thật, tổng hợp nhạc nền/hiệu ứng bằng Web Audio API. |
| [`html-to-video`](skills/html-to-video/SKILL.md) | Xuất trang đó thành **MP4 chính xác từng khung hình** (60 / 90 fps, 1080x1080 hoặc 1080x1920) kèm âm thanh, cùng công cụ kiểm tra độ to, đồng bộ và khung hình trống. |

## Điểm khác biệt

- **Chuyển động dựa trên số liệu, không đoán.** `analyze_reference.py` biến video mẫu thành ảnh tổng hợp khung hình và đường cong "mức chuyển động" để "làm giống cái này" trở thành các mốc thời gian dùng được.
- **Âm thanh suy ra từ chuyển động.** Thời điểm va chạm, vị trí trái/phải và độ to được tính từ cùng một vật lý với hình ảnh, nên tiếng không bao giờ lệch. Giải quyết các lỗi kinh điển: tiếng trễ, âm lượng không đều, tiếng không hợp động tác.
- **Xuất video xác định (deterministic).** Không quay màn hình. Trình duyệt ẩn vẽ khung hình thứ `i` tại thời điểm `t = i / fps`, trang tự render âm thanh offline, ffmpeg ghép lại. Lần nào cũng cho kết quả giống hệt.
- **Dành cho người mới.** Bảng thuật ngữ song ngữ, prompt sao chép dùng ngay, bảng xử lý lỗi từ các lỗi có thật.

## Cách hoạt động

```mermaid
flowchart LR
  A["Ảnh logo<br/>+ video mẫu<br/>+ ảnh phong cách (tuỳ chọn)"] --> B["skill logo-reveal"]
  B --> C["Một file HTML<br/>chuyển động SVG + Web Audio"]
  C --> D["skill html-to-video"]
  D --> E["MP4 60/90 fps<br/>vuông + dọc, có tiếng"]
  D --> F["verify_mp4.py<br/>độ to, đỉnh, đồng bộ"]
```

## Cần chuẩn bị

| Bạn cung cấp | Bắt buộc | Ghi chú |
|---|---|---|
| Logo (PNG / SVG) | có | Hình phẳng 1-2 màu cho kết quả tốt nhất |
| Video mẫu cho chuyển động của logo | có, ít nhất 1 | Clip ngắn, liền mạch, bạn thích; chỉ dùng để học, không phát hành lại |
| Video mẫu cho chữ xuất hiện | có, ít nhất 1 | Có thể dùng cùng clip |
| Ảnh phong cách | tuỳ chọn | Bảng màu / độ bo góc / độ dày nét của ảnh này được áp lên logo |
| Tên thương hiệu, khẩu hiệu | nếu có | Viết đúng chính tả |

## Bắt đầu nhanh

### A. Claude Code (plugin)

```text
/plugin marketplace add Haewhynot/Logo-Motion
/plugin install logo-motion@logo-motion-marketplace
```

Sau đó nhắn, kèm file đính kèm:

> Dùng skill logo-reveal: làm animation cho logo của tôi giống video mẫu đính kèm, có âm thanh. Xuất MP4 vuông và dọc 60 fps.

### B. Trợ lý AI khác hoặc dùng thủ công

Mỗi skill là một thư mục thường: `SKILL.md` (hướng dẫn) + `references/` + `scripts/`. Tải repo về rồi đưa thư mục cho trợ lý, hoặc dán `SKILL.md` vào phần hướng dẫn của nó. Với Claude.ai có thể tải thư mục skill lên như skill tuỳ chỉnh (tên menu hay đổi, xem tài liệu hiện hành của Anthropic). Công cụ không hiểu skill vẫn đọc được các file Markdown như một cuốn cẩm nang.

### C. Chỉ dùng bộ xuất video (không cần AI)

```bash
git clone https://github.com/Haewhynot/Logo-Motion && cd Logo-Motion
pip install -r skills/html-to-video/scripts/requirements.txt
python -m playwright install chromium          # tải trình duyệt một lần (khoảng 150 MB)

# 1. ví dụ nhỏ nhất: quả bóng nảy có tiếng
python skills/html-to-video/scripts/export_mp4.py examples/minimal-contract/index.html -o ball.mp4

# 2. bản demo đầy đủ, 60 fps, 1080x1080
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo.mp4 --fps 60

# 3. dọc 1080x1920 cho Reels / Shorts / TikTok
python skills/html-to-video/scripts/export_mp4.py skills/logo-reveal/assets/reference-reveal.html -o demo-reel.mp4 --preset vertical
```

Cần có ffmpeg; nếu chưa có, chỉ cần `pip install imageio-ffmpeg` (script tự tìm thấy).

## Thuật ngữ cơ bản (xem đầy đủ ở [GLOSSARY](docs/GLOSSARY.md))

| Thuật ngữ | Viết tắt của | Nghĩa ngắn | Nên học trước |
|---|---|---|---|
| HTML | HyperText Markup Language | Định dạng trang web | Thẻ (tag), thuộc tính |
| SVG | Scalable Vector Graphics | Hình vẽ bằng đường cong, nét luôn sắc | `<path>`, `viewBox`, `transform` |
| JS | JavaScript | Ngôn ngữ làm trang web chuyển động | Biến, hàm, mảng |
| FPS | Frames Per Second | Số khung hình mỗi giây | 30 so với 60 fps |
| MP4 / H.264 / AAC | (định dạng / chuẩn nén video / chuẩn nén tiếng) | File video phổ biến nhất | Container và codec |
| CRF | Constant Rate Factor | Núm chất lượng video, thấp = đẹp hơn | 14-18 là rất tốt |
| LUFS | Loudness Units relative to Full Scale | Độ to trung bình cảm nhận | Đỉnh dưới -1 dBFS |
| dBFS | decibels relative to Full Scale | Mức tín hiệu số, 0 là tối đa | Tránh méo tiếng (clipping) |
| ffmpeg | (tên công cụ) | Công cụ dòng lệnh xử lý video/âm thanh | `ffmpeg -i vào ra` |

## Đã kiểm thử

Bộ xuất video, bộ kiểm tra và bộ phân tích video mẫu đã chạy từ đầu đến cuối trên **Linux (Ubuntu 24), Python 3.12, Playwright 1.63, Chromium 157, ffmpeg**: xuất 30 và 60 fps bản demo, preset dọc, chế độ tối, tuỳ chọn `--outro` và ví dụ tối giản. Windows và macOS dự kiến chạy được (mọi đường dẫn và công cụ đều đa nền tảng) nhưng **chưa** kiểm thử; hãy mở issue báo kết quả của bạn. Workflow CI trong `.github/workflows` dùng đúng các lệnh này nhưng chưa chạy trên GitHub.

## Cấu trúc repo

```text
logo-motion/
├── .claude-plugin/            plugin.json, marketplace.json
├── skills/
│   ├── logo-reveal/           SKILL.md, references/, scripts/, assets/reference-reveal.html
│   └── html-to-video/         SKILL.md, references/, scripts/export_mp4.py, verify_mp4.py
├── examples/                  demo-brand/ (ghi chú + số liệu phân tích), minimal-contract/ (ví dụ 60 dòng)
├── docs/                      GLOSSARY, PROMPTS, HOW-IT-WAS-MADE, demo
└── tools/validate_repo.py     kiểm tra cấu trúc + frontmatter + cú pháp
```

## Câu hỏi thường gặp

**Tôi có cần biết lập trình không?** Không. Bạn trò chuyện với trợ lý; skill mang sẵn kiến thức. Bảng thuật ngữ giải thích từng khái niệm.

**Vì sao phải có video mẫu?** Không có video mẫu, chuyển động do AI tạo sẽ trôi về kiểu ease-in/ease-out chung chung. Video mẫu cho thời gian và "tính cách" chuyển động đo được. Chỉ dùng để học; không phát hành lại.

**Âm thanh là thật hay thu sẵn?** Được tổng hợp ngay trong trang bằng Web Audio (bộ tạo âm, nhiễu lọc, một "căn phòng" tổng hợp). Không dùng mẫu thu sẵn nên không vướng bản quyền âm thanh.

**Dùng trang animation của tôi thay cho bản mẫu được không?** Được, nếu trang có `window.__motion` ([hợp đồng](skills/html-to-video/references/contract.md)). Ví dụ tối giản chỉ 60 dòng.

## Đóng góp, giấy phép

Xem [CONTRIBUTING.md](CONTRIBUTING.md). Không bao giờ đưa video của người khác vào repo; hãy đưa số liệu phân tích. Giấy phép MIT, xem [LICENSE](LICENSE).
