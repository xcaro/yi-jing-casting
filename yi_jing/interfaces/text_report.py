from __future__ import annotations

from io import StringIO

from yi_jing.domain.config import coerce_report_sections
from yi_jing.domain.reference_data import TRIGRAM_HAN
from yi_jing.domain.models import (
    BranchLineRef,
    Hexagram,
    HexagramMetadata,
    LineValue,
    Reading,
    ReadingReport,
    SixLineRow,
)
from yi_jing.domain.probability import casting_statistics
from yi_jing.domain.rules import void_branches


REPORT_WIDTH = 76


class TextReportRenderer:
    """Stateless facade that creates an isolated rendering session per call."""

    def render(self, report: Reading | ReadingReport, sections=None) -> str:
        if isinstance(report, Reading):
            report = ReadingReport(report, (), casting_statistics())
        return _TextReportSession().render(report, sections)


class _TextReportSession:
    """Mutable state scoped to exactly one report render."""

    def render(self, report: ReadingReport, sections=None) -> str:
        self._stream = StringIO()
        enabled = coerce_report_sections(sections)
        reading = report.reading

        if enabled.header:
            self._print()
            self._print("=" * REPORT_WIDTH)
            self._print("KINH DỊCH — TAM TIỀN LỤC HÀO".center(REPORT_WIDTH))
            self._print("=" * REPORT_WIDTH)

        fact_sections = (
            enabled.casting,
            enabled.casting_statistics,
            enabled.ganzhi,
            enabled.primary_hexagram,
            enabled.changed_hexagram,
            enabled.derived_hexagrams,
            enabled.moving_lines,
            enabled.primary_lines,
            enabled.changed_lines,
            enabled.line_comparison,
            enabled.time_influences,
            enabled.legend,
        )
        if any(fact_sections):
            self._category("DỮ KIỆN TÍNH ĐƯỢC")

        if enabled.casting and report.casting:
            self._casting(report.casting)

        if enabled.ganzhi:
            self._section("CAN CHI")
            calendar = reading.calendar
            self._print(f"  Thời điểm      : {calendar.input_text}")
            self._print(f"  Đang trong tiết: {calendar.current_term}")
            self._print(f"  Năm Can Chi    : {calendar.year}")
            self._print(f"  Tháng Can Chi  : {calendar.month}")
            self._print(f"  Ngày Can Chi   : {calendar.day}")
            self._print(f"  Giờ Can Chi    : {calendar.hour}")
            boundary = "23:00 (đầu giờ Tý)" if calendar.day_boundary == "zi" else "00:00"
            self._print(f"  Đổi ngày lúc   : {boundary}")

        if enabled.primary_hexagram:
            metadata = reading.primary_metadata
            self._section(f"QUẺ CHỦ — {metadata.name_vi} ({metadata.name_han})")
            self._hexagram_metadata(metadata)
            self._hexagram_ascii(reading.primary)

        if enabled.changed_hexagram:
            metadata = reading.changed_metadata
            self._section(f"QUẺ BIẾN — {metadata.name_vi} ({metadata.name_han})")
            self._hexagram_metadata(metadata)
            self._hexagram_ascii(reading.changed)

        if enabled.derived_hexagrams:
            self._derived_hexagrams(reading)

        if enabled.moving_lines:
            self._section("HÀO ĐỘNG")
            moving = reading.primary.moving_positions
            text = ", ".join(f"Hào {position}" for position in moving) if moving else "Không có hào động"
            self._print("  " + text)

        if enabled.primary_lines:
            self._six_line_table(
                "LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG",
                tuple(line.row for line in reading.primary_rows),
                show_moving=True,
            )
        if enabled.changed_lines:
            self._six_line_table(
                "LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG",
                reading.changed_rows,
            )
            self._print(
                "  Lục thân quẻ biến được tính theo ngũ hành cung quẻ chủ: "
                f"{reading.primary_metadata.palace_element}."
            )
        if enabled.line_comparison:
            self._line_comparison(reading)

        if enabled.time_influences:
            self._section("THỜI LỆNH / NHẬT NGUYỆT")
            calendar = reading.calendar
            self._print(f"  Nhật thần      : {calendar.day}")
            self._print(f"  Nguyệt kiến    : {calendar.month.branch} ({calendar.month})")
            self._print(
                "  Tuần không     : "
                + ", ".join(void_branches(calendar.day.stem, calendar.day.branch))
            )
            policy_text = {
                "strength": "vượng/tướng hoặc được Nhật trợ",
                "seasonal-only": "chỉ xét vượng/tướng theo tháng",
                "clash-only": "chỉ ghi Nhật xung, không suy nhãn",
            }.get(reading.day_clash_policy, "quy tắc tùy chỉnh qua DayClashPolicy")
            self._print(f"  Nhật xung      : {policy_text}")
            self._print("  Vượng suy      : đồng hành=Vượng · tháng sinh=Tướng · sinh tháng=Hưu")
            self._print("                    khắc tháng=Tù · tháng khắc=Tử")

        if enabled.casting_statistics:
            self._casting_statistics(report.statistics)

        if enabled.legend:
            self._print()
            self._print("  Ký hiệu: ○ Lão dương (9, biến âm) · × Lão âm (6, biến dương).")

        inference_sections = (
            enabled.primary_line_time_statuses,
            enabled.moving_line_relations,
            enabled.branch_relations,
            enabled.hidden_spirits,
        )
        if any(inference_sections):
            self._category("NHÃN SUY RA THEO QUY TẮC")
        if enabled.primary_line_time_statuses:
            self._line_time_statuses(reading)
        if enabled.moving_line_relations:
            self._moving_line_relations(reading)
        if enabled.branch_relations:
            self._branch_relations(reading)
        if enabled.hidden_spirits:
            self._hidden_spirits(reading)

        return self._stream.getvalue()

    def _print(self, text: str = "") -> None:
        print(text, file=self._stream)

    def _section(self, title: str) -> None:
        self._print()
        self._print(title)
        self._print("-" * REPORT_WIDTH)

    def _category(self, title: str) -> None:
        self._print()
        self._print(f"[{title}]")

    def _casting(self, results) -> None:
        self._section("GIEO HÀO — SƠ → THƯỢNG")
        names = {6: "Lão âm", 7: "Thiếu dương", 8: "Thiếu âm", 9: "Lão dương"}
        for number, result in enumerate(results, 1):
            value = int(result.value)
            faces = " ".join("ngửa" if coin else "sấp" for coin in result.coins)
            moving = "  ● động" if result.value.is_moving else ""
            self._print(
                f"  Hào {number}  {faces:<18} → {value} · {names[value]}{moving}"
            )

    def _hexagram_ascii(self, hexagram: Hexagram) -> None:
        self._print("  Tượng quẻ (Thượng → Sơ):")
        for line in reversed(hexagram.lines):
            symbol = "━━━━━━" if line.is_yang else "━━  ━━"
            moving = (
                "  ○ động"
                if line.value is LineValue.OLD_YANG
                else "  × động"
                if line.value is LineValue.OLD_YIN
                else ""
            )
            self._print(f"    Hào {line.position}  {symbol}  {int(line.value)}{moving}")

    def _hexagram_metadata(self, metadata: HexagramMetadata) -> None:
        self._print(f"  Quẻ số         : {metadata.king_wen}")
        self._print(f"  Thượng quái    : {metadata.upper} {TRIGRAM_HAN[metadata.upper]}")
        self._print(f"  Hạ quái        : {metadata.lower} {TRIGRAM_HAN[metadata.lower]}")
        self._print(
            f"  Cung           : {metadata.palace} ({metadata.palace_element}) — "
            f"{metadata.rank_name}"
        )
        self._print(f"  Thế / Ứng      : Hào {metadata.shi} / Hào {metadata.ying}")

    def _derived_hexagrams(self, reading: Reading) -> None:
        self._section("QUẺ DẪN XUẤT CẤU TRÚC")
        analysis = reading.structural_analysis
        entries = (
            ("Quẻ chủ", analysis.primary),
            ("Quẻ hỗ", analysis.mutual),
            ("Quẻ tổng", analysis.reversed),
            ("Quẻ thác/sai", analysis.opposite),
        )
        for title, item in entries:
            metadata = item.metadata
            self._print(
                f"  {title}: {metadata.name_vi} ({metadata.name_han}) — "
                f"số {metadata.king_wen}"
            )
            self._print(
                f"    Hạ→Thượng: {item.lower_to_upper.label} · "
                f"Thượng→Hạ: {item.upper_to_lower.label}"
            )
            self._hexagram_ascii(item.hexagram)
        self._print("  Quẻ đổi riêng từng hào động:")
        if not analysis.single_line_changes:
            self._print("    Không có hào động.")
        for item in analysis.single_line_changes:
            metadata = item.metadata
            self._print(
                f"    Hào {item.changed_position}: {metadata.name_vi} "
                f"({metadata.name_han}) — số {metadata.king_wen}"
            )
            self._print(
                f"      Hạ→Thượng: {item.lower_to_upper.label} · "
                f"Thượng→Hạ: {item.upper_to_lower.label}"
            )

    def _six_line_table(
        self,
        title: str,
        rows: tuple[SixLineRow, ...],
        *,
        show_moving: bool = False,
    ) -> None:
        self._section(title)
        moving_header = f"{'Động':<7}" if show_moving else ""
        self._print(
            f"{'Hào':<5}{'Giá trị':<9}{moving_header}{'Nạp Giáp':<12}"
            f"{'Ngũ hành':<10}{'Lục thân':<13}{'Thế/Ứng':<9}{'Lục thần'}"
        )
        self._print("-" * REPORT_WIDTH)
        for row in rows:
            moving_value = f"{('Có' if row.is_moving else ''):<7}" if show_moving else ""
            nap_giap = f"{row.stem} {row.branch}"
            self._print(
                f"{row.position:<5}{int(row.value):<9}{moving_value}"
                f"{nap_giap:<12}{row.element:<10}{row.six_relation:<13}"
                f"{row.role:<9}{row.god}"
            )
        self._print("-" * REPORT_WIDTH)

    def _line_time_statuses(self, reading: Reading) -> None:
        self._section("NHÃN NHẬT–NGUYỆT TRÊN TỪNG HÀO")
        for analyzed in reading.primary_rows:
            self._print(
                f"  Hào {analyzed.row.position} — Nhật–Nguyệt: "
                f"{' · '.join(analyzed.status.labels)}"
            )

    @staticmethod
    def _probability_text(probability) -> str:
        return (
            f"{probability.numerator}/{probability.denominator} "
            f"({probability.decimal * 100:.3f}%)"
        )

    def _casting_statistics(self, statistics) -> None:
        self._section("THỐNG KÊ PHÉP GIEO BA ĐỒNG XU")
        names = {6: "Lão âm", 7: "Thiếu dương", 8: "Thiếu âm", 9: "Lão dương"}
        for item in statistics.line_values:
            self._print(
                f"  P({int(item.value)} — {names[int(item.value)]}) = "
                f"{self._probability_text(item.probability)}"
            )
        self._print(
            "  P(một hào động) = "
            + self._probability_text(statistics.moving_line)
        )
        distribution = " · ".join(
            f"P(K={item.count})={item.probability.numerator}/{item.probability.denominator}"
            for item in statistics.moving_line_counts
        )
        self._print(f"  K ~ Binomial(6, 1/4): {distribution}")
        self._print(
            "  P(K=0) = " + self._probability_text(statistics.no_moving_lines)
        )
        self._print(
            "  P(K≥1) = "
            + self._probability_text(statistics.at_least_one_moving_line)
        )
        self._print(
            "  P(mỗi quẻ chủ) = "
            + self._probability_text(statistics.primary_hexagram)
        )
        self._print(
            "  Ba mặt đồng xu chỉ phục vụ kiểm tra/audit; khi đã có tổng "
            "6/7/8/9, thứ tự đồng xu không thêm thông tin Lục Hào."
        )

    def _line_comparison(self, reading: Reading) -> None:
        self._section("ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN")
        for primary_line, changed in zip(reading.primary_rows, reading.changed_rows):
            primary = primary_line.row
            marker = "★ ĐỘNG" if primary.is_moving else "· tĩnh"
            primary_text = f"{primary.stem} {primary.branch} · {primary.element} · {primary.six_relation}"
            changed_text = f"{changed.stem} {changed.branch} · {changed.element} · {changed.six_relation}"
            self._print(
                f"  Hào {primary.position} [{marker}]: {primary_text} → {changed_text}"
            )
        self._print("  ★ chỉ hào Lão âm (6) hoặc Lão dương (9) thực sự phát động.")

    def _moving_line_relations(self, reading: Reading) -> None:
        self._section("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN")
        if not reading.moving_relations:
            self._print("  Không có hào động để phân loại.")
            return
        for relation in reading.moving_relations:
            self._print(
                f"  Hào {relation.position} [{int(relation.value)}]: "
                f"{relation.from_branch} ({relation.from_element}) → "
                f"{relation.to_branch} ({relation.to_element})"
            )
            self._print(f"    {' · '.join(relation.labels)}")

    @staticmethod
    def _branch_ref_text(ref: BranchLineRef) -> str:
        source = "chủ" if ref.source == "primary" else "biến"
        return f"{source} Hào {ref.position} {ref.branch}"

    def _print_branch_pairs(self, title, relations) -> None:
        self._print(f"  {title}:")
        if not relations:
            self._print("    Không phát hiện quan hệ.")
            return
        for relation in relations:
            marker = "★ " if relation.involves_moving_line else "  "
            self._print(
                f"    {marker}{self._branch_ref_text(relation.first)} ↔ "
                f"{self._branch_ref_text(relation.second)}: "
                f"{' · '.join(relation.labels)}"
            )

    def _branch_relations(self, reading: Reading) -> None:
        self._section("QUAN HỆ ĐỊA CHI TOÀN QUẺ")
        relations = reading.branch_relations
        hexagram_labels = []
        if relations.six_combine_hexagram:
            hexagram_labels.append("Quẻ Lục hợp")
        if relations.six_clash_hexagram:
            hexagram_labels.append("Quẻ Lục xung")
        self._print(
            "  Cấu trúc quẻ  : "
            + (
                " · ".join(hexagram_labels)
                if hexagram_labels
                else "Không phải quẻ Lục hợp/Lục xung"
            )
        )
        self._print_branch_pairs("Các hào quẻ chủ", relations.primary_pairs)
        self._print_branch_pairs(
            "Hào chủ → hào biến cùng vị trí", relations.primary_changed_pairs
        )
        if relations.changed_pairs_evaluated:
            self._print_branch_pairs("Các hào quẻ biến", relations.changed_pairs)
        else:
            self._print(
                "  Các hào quẻ biến: không quét toàn cục theo policy mặc định."
            )

        self._print("  Tam hợp cục:")
        if not relations.three_harmonies:
            self._print("    Không có bộ đủ hai chi để lập ứng viên.")
        scope_names = {
            "primary": "quẻ chủ",
            "inner-transformation": "nội quái chủ/biến",
            "outer-transformation": "ngoại quái chủ/biến",
        }
        rule_names = {
            "three-primary-moving": "đủ bộ; ba hào động/ám động",
            "two-primary-moving-one-static": "đủ bộ; hai hào động/ám động",
            "inner-transformation": "hào 1 và 3 động, biến ra đủ bộ",
            "outer-transformation": "hào 4 và 6 động, biến ra đủ bộ",
            "insufficient-active-lines": (
                "đủ bộ nhưng chưa đủ hai hào động/ám động"
            ),
            "missing-one-branch": "thiếu một chi",
        }
        for result in relations.three_harmonies:
            members = ", ".join(self._branch_ref_text(ref) for ref in result.members)
            state = "THÀNH CỤC" if result.formed else "chưa thành cục"
            missing = (
                f"; thiếu {', '.join(result.missing_branches)}"
                if result.missing_branches
                else ""
            )
            self._print(
                f"    {result.element} [{scope_names[result.scope]}]: {members}"
            )
            self._print(
                f"      {state} — {rule_names[result.formation_rule]}{missing}."
            )
        self._print("  ★ cặp có ít nhất một hào thực sự động.")

    def _hidden_spirits(self, reading: Reading) -> None:
        self._section("PHỤC THẦN / PHI THẦN")
        if not reading.hidden_spirits:
            self._print(
                "  Quẻ chủ hiện đủ năm Lục thân; không đặt Phục thần."
            )
            return
        self._print(f"  Lục thân vắng : {', '.join(reading.missing_relations)}")
        for spirit in reading.hidden_spirits:
            hidden = spirit.hidden_row
            flying = spirit.flying_line.row
            flying_state = (
                "động"
                if flying.is_moving
                else "ám động"
                if spirit.flying_line.status.hidden_moving
                else "tĩnh"
            )
            self._print(
                f"  Hào {spirit.position}: Phục {hidden.six_relation} "
                f"{hidden.stem} {hidden.branch} ({hidden.element}, ẩn/tĩnh)"
            )
            self._print(
                f"    Phi {flying.six_relation} {flying.stem} {flying.branch} "
                f"({flying.element}, {flying_state}) — {spirit.relation_label}"
            )
            self._print(
                f"    Trạng thái Phục: {' · '.join(spirit.hidden_status.labels)}"
            )
            self._print(
                f"    Trạng thái Phi : {' · '.join(spirit.flying_line.status.labels)}"
            )
