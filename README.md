# Yi Jing Casting

Chạy chương trình:

```bash
python iching.py
```

## Cấu hình các section của report

Mặc định CLI đọc file [`report_config.json`](report_config.json). Đổi giá trị
section sang `false` để ẩn hoặc `true` để hiện:

```json
{
  "report_sections": {
    "casting": true,
    "header": true,
    "ganzhi": true,
    "primary_hexagram": true,
    "changed_hexagram": true,
    "moving_lines": true,
    "primary_lines": true,
    "primary_line_time_statuses": true,
    "changed_lines": true,
    "line_comparison": true,
    "moving_line_relations": true,
    "time_influences": true,
    "legend": true
  }
}
```

Ý nghĩa:

- `casting`: kết quả ba đồng xu khi gieo từng hào.
- `header`: tiêu đề báo cáo.
- `ganzhi`: thời điểm, tiết khí và Can Chi.
- `primary_hexagram`, `changed_hexagram`: thông tin và hình quẻ chủ/quẻ biến.
- `moving_lines`: danh sách hào động.
- `primary_lines`, `changed_lines`: hai bảng Lục Hào.
- `primary_line_time_statuses`: các dòng trạng thái Nhật–Nguyệt nằm dưới
  từng hào của bảng quẻ chủ; công tắc này không ẩn bản thân bảng quẻ chủ.
- `line_comparison`: đối chiếu hào chủ → hào biến.
- `moving_line_relations`: các nhãn quan hệ P1.3 của hào động → hào biến.
- `time_influences`: Nhật thần, Nguyệt kiến, Tuần không và quy tắc vượng suy.
- `legend`: chú giải ký hiệu hào.

Có thể dùng một file khác; các section bị bỏ qua trong file riêng sẽ mặc định
được bật:

```bash
python iching.py --config my-report-config.json
```

Các bảng và định nghĩa dùng để phân loại hào động → hào biến được ghi trong
[`RULES.md`](RULES.md).
