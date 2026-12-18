# Yi Jing Casting

Cài [uv](https://docs.astral.sh/uv/getting-started/installation/), rồi chạy
từ thư mục gốc của dự án.

```bash
./run.sh
./run.sh --help
```

`run.sh` dùng `uv run --locked --no-dev` để tạo hoặc cập nhật `.venv`
theo [uv.lock](uv.lock). Lần đầu có thể cần mạng để tải Python và thư viện.
Dự án mặc định dùng Python 3.11 vì `pyswisseph` có gói dựng sẵn cho phiên bản
này trên macOS. Không cần kích hoạt môi trường ảo trước khi chạy.

## Thời điểm gieo và tiết khí

```bash
./run.sh --time "2026-02-04 03:02:07.929000+07:00" --day-boundary zi
uv run --locked --no-dev -m yi_jing.interfaces.ganzhi_cli 2026-02-04 03:02:08 --tz 7
```

`--time` nhận ngày và giờ, có thể thêm giây và tối đa sáu chữ số thập phân
của giây. Nếu thiếu múi giờ, chương trình dùng múi giờ máy. CLI Can Chi
riêng dùng UTC+7 nếu bỏ qua `--tz`. Mốc đổi ngày mặc định là 23 giờ địa
phương. Dùng `--day-boundary midnight` để đổi ngày lúc 0 giờ.

Hai tệp [Swiss Ephemeris](https://github.com/aloistr/swisseph/tree/master/ephe)
`sepl_18.se1` và `semo_18.se1` trong [thư mục ephe](yi_jing/infrastructure/ephe/)
dựa trên JPL DE441 và bao phủ các mốc chuyển tháng từ năm 1800 đến 2399.
Xem [giấy phép dữ liệu](yi_jing/infrastructure/ephe/LICENSE) trước khi phân phối.
Biến môi trường `SE_EPHE_PATH` có thể chỉ đến bộ tệp khác. Nếu thiếu tệp,
hai tệp khác phiên bản hoặc độ phân giải số không phân biệt được hai phía
của mốc chuyển tiết, CLI báo lỗi trước khi gieo.

Các kiểm thử đối chiếu với mô hình thiên văn này. Độ chính xác của thời điểm
thực còn phụ thuộc vào dữ liệu quỹ đạo và quy đổi thang thời gian của thư viện.

## Cấu hình các section của report

Mặc định CLI đọc file
[`yi_jing/infrastructure/report_config.json`](yi_jing/infrastructure/report_config.json).
Đổi giá trị section sang `false` để ẩn hoặc `true` để hiện:

```json
{
  "report_sections": {
    "casting": true,
    "casting_statistics": false,
    "header": true,
    "ganzhi": true,
    "primary_hexagram": true,
    "changed_hexagram": true,
    "derived_hexagrams": false,
    "moving_lines": true,
    "primary_lines": true,
    "primary_line_time_statuses": true,
    "changed_lines": true,
    "line_comparison": true,
    "moving_line_relations": true,
    "branch_relations": true,
    "hidden_spirits": true,
    "time_influences": true,
    "legend": true
  }
}
```

Ý nghĩa:

- `casting`: kết quả ba đồng xu khi gieo từng hào.
- `casting_statistics`: xác suất chính xác của các giá trị `6/7/8/9`, xác
  suất hào động và phân phối số hào động; mặc định tắt.
- `header`: tiêu đề báo cáo.
- `ganzhi`: thời điểm, tiết khí và Can Chi.
- `primary_hexagram`, `changed_hexagram`: thông tin và hình quẻ chủ/quẻ biến.
- `derived_hexagrams`: quẻ hỗ, tổng, thác/sai và quẻ đổi riêng từng hào động;
  mặc định tắt.
- `moving_lines`: danh sách hào động.
- `primary_lines`, `changed_lines`: hai bảng Lục Hào.
- `primary_line_time_statuses` hiển thị trạng thái Nhật–Nguyệt trong phần
  nhãn suy ra theo quy tắc, độc lập với bảng quẻ chủ.
- `line_comparison`: đối chiếu hào chủ → hào biến.
- `moving_line_relations`: các nhãn quan hệ P1.3 của hào động → hào biến.
- `branch_relations`: Lục hợp/xung, Tam hợp/hình, tự hình, hại, phá và nhận
  diện quẻ Lục hợp/Lục xung.
- `hidden_spirits`: Lục thân vắng mặt, Phục thần lấy từ quẻ Bản cung, Phi thần
  cùng vị trí và trạng thái Phi–Phục.
- `time_influences`: Nhật thần, Nguyệt kiến, Tuần không và quy tắc vượng suy.
- `legend`: chú giải ký hiệu hào.

Có thể dùng một file khác. Section bị bỏ qua sẽ nhận giá trị mặc định trong
cấu hình trên: đa số được bật, riêng `casting_statistics` và
`derived_hexagrams` được tắt:

```bash
./run.sh --config my-report-config.json
```

Ba mặt đồng xu của từng hào được giữ để kiểm tra/audit. Sau khi đã có tổng
`6/7/8/9`, thứ tự ba đồng xu không tạo thêm thông tin Lục Hào.

## Báo cáo JSON

Dùng tùy chọn sau để vừa in báo cáo văn bản, vừa xuất JSON có tên theo thời
điểm gieo vào thư mục hiện tại:

```bash
./run.sh --export json
```

Khi gọi `run.sh` từ thư mục khác, đường dẫn tương đối của `--config` và
thư mục xuất JSON đều tính từ nơi gọi lệnh.

Tên tệp giữ cả phần lẻ của giây nếu có. Gieo lại với cùng thời điểm và cùng
độ lệch UTC sẽ ghi đè tệp cũ.

JSON schema version 1 tách dữ liệu tính được trực tiếp trong `facts` khỏi các
nhãn phụ thuộc bộ quy tắc trong `rule_inferences`. Chương trình chưa tạo phần
luận đoán cần câu hỏi hoặc bối cảnh người hỏi.

Các bảng và định nghĩa dùng để phân loại hào động → hào biến được ghi trong
[`RULES.md`](RULES.md).

## Cấu trúc và luồng dữ liệu

1. `run.sh` gọi [CLI](yi_jing/interfaces/cli.py). Mỗi lần chạy, CLI đọc
   cấu hình, lấy thời điểm và tính lịch trước khi gieo. Lỗi ở các bước này
   kết thúc lệnh với mã 2. Các [mô-đun hạ tầng](yi_jing/infrastructure/) phụ trách
   đọc JSON, gọi Swiss Ephemeris và cung cấp nguồn tung xu.
2. [ReadingBuilder](yi_jing/application/reading.py) nhận `Hexagram` và
   `CalendarContext`, áp dụng chính sách rồi trả về `Reading`. Tầng ứng dụng
   chỉ phụ thuộc vào tầng nghiệp vụ. Có thể lập lại lá quẻ với dữ liệu
   cố định mà không cần đọc đồng hồ hay tung xu.
3. [Tầng nghiệp vụ](yi_jing/domain/) giữ mô hình, bảng tra và quy tắc tính.
   [rules.py](yi_jing/domain/rules.py) vẫn cung cấp các hàm và chính sách
   hiện có. [branch_relations.py](yi_jing/domain/branch_relations.py) xét
   từng cặp địa chi và các bộ Tam hợp. Chỉ thông tin quẻ và quẻ tĩnh 7/8
   được lưu đệm theo 64 mẫu âm dương. Từng lần gieo có lịch, trạng thái
   hào và quan hệ biến riêng.
4. CLI ghép `Reading`, lịch sử tung xu và xác suất thành `ReadingReport`.
   [Văn bản](yi_jing/interfaces/text_report.py) và
   [JSON](yi_jing/interfaces/json_report.py) dùng chung báo cáo và cấu hình.
   Nếu chọn xuất JSON, CLI ghi tệp xong mới in văn bản.

Khi thêm mục báo cáo, khai báo trường và mặc định trong
[`ReportSections`](yi_jing/domain/config.py), đồng bộ `report_config.json`,
rồi thêm phần hiển thị vào nhóm dữ kiện hoặc nhãn suy luận ở cả hai định dạng.
`REPORT_SECTION_KEYS` được lấy tự động từ các trường. Kiểm tra cả khi chỉ bật
mục mới và khi tắt mục đó.

Khi thay đổi quy tắc, cập nhật [RULES.md](RULES.md), kiểm thử trong
`tests/domain` và phép đối chiếu trong `yi_jing/selfcheck.py`. Giữ dữ liệu
đối chiếu trong `selfcheck_reference.py` độc lập với bảng tra của ứng dụng.

## Kiểm thử

Các bài kiểm thử trong `tests/` được chia theo `domain`, `application`,
`infrastructure`, `interfaces` và `selfcheck`. Chạy từ thư mục gốc của dự án.

```bash
uv sync --locked
uv run --locked -m pytest -q
uv run --locked -m yi_jing.selfcheck
```
