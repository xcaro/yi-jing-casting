# Quy tắc tính Lục Hào

## Lịch và ranh giới ngày, tháng, năm

Tháng Dần bắt đầu khi kinh độ biểu kiến địa tâm của Mặt Trời đạt 315°
(Lập Xuân). Các tháng tiếp theo cách nhau 30°. Năm Can Chi và tháng Dần
cùng đổi tại Lập Xuân. Báo cáo dùng 12 tiết mở đầu tháng.

Chương trình quy giờ địa phương về UTC rồi dùng `swe.utc_to_jd` để lấy UT1
cho `swe.calc_ut`. Trước 1972, thư viện coi thời gian đầu vào là UT1. Với
các năm tương lai, mô hình phụ thuộc vào ước tính ΔT và bảng giây nhuận.
Để kiểm tra ảnh hưởng của làm tròn, chương trình xét hai phía của ngày
Julius, mỗi phía cách hai bước số thực biểu diễn được. Nếu hai phía thuộc
hai tiết khác nhau, chương trình báo thời điểm chưa thể phân loại.

Ngày và giờ Can Chi dùng đồng hồ địa phương. Quy ước `zi` lấy Can ngày
kế tiếp từ 23 giờ cho cả trụ ngày lẫn trụ giờ. Quy ước `midnight` giữ
Can ngày hiện tại đến hết ngày. Can và Chi phải cùng tính âm hoặc dương.

## P1.3 — Hào động → hào biến

Chỉ các hào có giá trị `6` hoặc `9` được phân loại. Hào biến luôn được lấy ở
đúng vị trí tương ứng trong quẻ biến.

### Quan hệ ngũ hành

| Quan hệ | Điều kiện |
|---|---|
| Hồi đầu sinh | Hành biến sinh hành chủ |
| Hồi đầu khắc | Hành biến khắc hành chủ |
| Hóa đồng hành | Hai hành giống nhau |
| Sinh xuất (hóa tiết khí) | Hành chủ sinh hành biến |
| Khắc xuất | Hành chủ khắc hành biến |

### Tiến thần và thoái thần

Tiến thần:

```text
Hợi→Tý  Dần→Mão  Tỵ→Ngọ  Thân→Dậu
Sửu→Thìn  Thìn→Mùi  Mùi→Tuất  Tuất→Sửu
```

Thoái thần là tám cặp đảo chiều:

```text
Tý→Hợi  Mão→Dần  Ngọ→Tỵ  Dậu→Thân
Thìn→Sửu  Mùi→Thìn  Tuất→Mùi  Sửu→Tuất
```

### Quan hệ địa chi và thời lệnh

- Hóa hợp: chi chủ và chi biến thuộc một cặp Lục hợp.
- Hóa xung: chi chủ và chi biến thuộc một cặp Lục xung.
- Hóa không: chi biến thuộc Tuần không của ngày gieo.
- Hóa phá: chi biến xung Nguyệt kiến. Nhật xung không tự động được gọi là
  Nhật phá, nhất quán với policy P1.1.
- Phục ngâm ở cấp hào: chi chủ và chi biến giống nhau.
- Phản ngâm ở cấp hào: chi chủ và chi biến Lục xung. Vì vậy một trường hợp
  phản ngâm cũng mang nhãn Hóa xung.

### Hóa mộ và hóa tuyệt

| Hành hào chủ | Mộ | Tuyệt |
|---|---|---|
| Mộc | Mùi | Thân |
| Hỏa | Tuất | Hợi |
| Thổ | Thìn | Tỵ |
| Kim | Sửu | Dần |
| Thủy | Thìn | Tỵ |

Thổ dùng quy ước **Thủy–Thổ đồng cung** của hệ 《增删卜易》. Đây là lựa
chọn được ghi rõ vì vị trí Trường sinh của Thổ có dị thuyết.

### Nguồn đối chiếu

- [《增删卜易》— Sinh vượng mộ tuyệt](https://shuyuan.zhiming.life/read/%E5%A2%9E%E5%88%A0%E5%8D%9C%E6%98%93/28)
- [《补增卜筮正宗》— bảng tiến thần](https://www.xuanxuecenter.com/files/bu_shi_zheng_zong.pdf)
- [Tổng hợp quy tắc động hào, phục ngâm và phản ngâm](https://www.guoxuemi.com/a/22367fdtx/281910i.html)

## P2.1 — Quan hệ địa chi toàn quẻ

### Các quan hệ theo cặp

Mỗi cặp có thể mang nhiều nhãn cùng lúc; ví dụ Dần–Hợi vừa Lục hợp vừa
Tương phá, Dần–Tỵ vừa thuộc Tam hình vừa Tương hại.

| Quan hệ | Các cặp/bộ |
|---|---|
| Lục hợp | Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi |
| Lục xung | Tý–Ngọ, Sửu–Mùi, Dần–Thân, Mão–Dậu, Thìn–Tuất, Tỵ–Hợi |
| Tam hình | Dần–Tỵ–Thân; Sửu–Tuất–Mùi; Tý–Mão |
| Tự hình | hai hào khác vị trí cùng chi Thìn, Ngọ, Dậu hoặc Hợi |
| Tương hại | Tý–Mùi, Sửu–Ngọ, Dần–Tỵ, Mão–Thìn, Thân–Hợi, Dậu–Tuất |
| Tương phá | Tý–Dậu, Sửu–Thìn, Dần–Hợi, Mão–Ngọ, Tỵ–Thân, Mùi–Tuất |

Rule engine luôn xét mọi cặp trong quẻ chủ và hào chủ→hào biến cùng vị trí
đối với hào thực sự động. Thuộc tính `moving_pairs` cho đúng tập con có hào
động. Việc xét mọi cặp giữa sáu hào biến mặc định tắt; bật tường minh bằng
`BranchRelationPolicy(include_changed_pairs=True)` vì không phải phép luận nào
cũng dùng các hào biến như một quẻ độc lập.

Quẻ Lục hợp/Lục xung được nhận diện khi cả ba cặp vị trí tương ứng `1–4`,
`2–5`, `3–6` lần lượt Lục hợp/Lục xung. Bảng mẫu kiểm thử:

- Lục hợp: số 11, 12, 16, 22, 24, 47, 56, 60.
- Lục xung: số 1, 2, 25, 29, 30, 34, 51, 52, 57, 58.

### Tam hợp cục

Các bộ là Thân–Tý–Thìn hóa Thủy, Tỵ–Dậu–Sửu hóa Kim, Dần–Ngọ–Tuất hóa
Hỏa và Hợi–Mão–Mùi hóa Mộc.

Chương trình tách **ứng viên** khỏi **thành cục**:

- Có đúng hai chi: ghi ứng viên và chi còn thiếu, chưa thành cục.
- Khi đủ bộ trên quẻ chủ, cần ít nhất hai **chi khác nhau** được kích hoạt
  để thành cục. Hai chi và ba chi được kích hoạt có mã quy tắc riêng.
- Nhiều hào động cùng một chi chỉ kích hoạt một chi. Chẳng hạn, nếu Hợi và
  Mão đều tĩnh, hai hào Mùi động vẫn chưa đủ để thành Mộc cục.
- Hào 1 và 3 cùng động, các chi chủ/biến tại hai vị trí hợp đủ bộ: thành nội
  quái Tam hợp.
- Hào 4 và 6 cùng động, các chi chủ/biến tại hai vị trí hợp đủ bộ: thành ngoại
  quái Tam hợp.

Mặc định hào động và Ám động đều kích hoạt chi trên quẻ chủ.
`BranchRelationPolicy(count_hidden_moving=False)` chỉ tính hào thực sự động
khi xét thành cục. JSON giữ trạng thái `hidden_moving` của từng hào và ghi
lựa chọn tại `rule_inferences.branch_relations.count_hidden_moving`.
Nhật thần và Nguyệt kiến không tự bổ sung chi còn thiếu.

### Nguồn đối chiếu

- [《增刪卜易》— Tam hợp chương](https://www.quanxue.cn/qt_mingxiang/zengshanpy/zengshanpy22.html)
- [《增刪卜易》— Lục xung chương](https://zh.wikisource.org/zh-hant/%E5%A2%9E%E5%88%AA%E5%8D%9C%E6%98%93/20)
- [《卜筮正宗》— mục lục bảng Tam hợp và Tam hình/Lục hại](https://ctext.org/wiki.pl?chapter=889452&if=gb)

## P2.2 — Phục thần và Phi thần

Năm Lục thân được xét theo cung quẻ chủ. Nếu một Lục thân không xuất hiện:

1. Lấy đúng hào có Lục thân đó trong quẻ Bản cung (quẻ thuần đứng đầu cung).
2. Giữ Nạp Giáp, địa chi và ngũ hành của hào Bản cung làm Phục thần.
3. Hào quẻ chủ ở cùng vị trí là Phi thần.

Quan hệ Phi–Phục lấy ngũ hành của Phi làm nguồn:

| Mã | Nhãn |
|---|---|
| `flying_generates_hidden` | Phi sinh Phục |
| `hidden_generates_flying` | Phục sinh Phi |
| `flying_controls_hidden` | Phi khắc Phục |
| `hidden_controls_flying` | Phục khắc Phi |

Báo cáo ghi trạng thái Nhật–Nguyệt, Tuần không của cả Phi và Phục, đồng thời
ghi Phi đang động, ám động hay tĩnh. Phục thần là hào ẩn/tĩnh; Nhật xung trên
Phục chỉ là dữ kiện, không tự suy Phục thành Ám động/Nhật phá.

Nguồn đối chiếu:

- [《卜筮正宗》— Phi thần chính luận và Phục thần chính truyện](https://ctext.org/wiki.pl?chapter=801184&if=en)
- [《卜筮全書》— ca quyết sinh khắc Phi–Phục](https://ctext.org/wiki.pl?chapter=695113&if=gb)
