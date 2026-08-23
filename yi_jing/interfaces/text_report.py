from __future__ import annotations

from io import StringIO

from yi_jing.domain.config import coerce_report_sections
from yi_jing.domain.reference_data import TRIGRAM_HAN
from yi_jing.domain.models import (
    Hexagram,
    HexagramMetadata,
    LineTimeStatus,
    LineValue,
    Reading,
    SixLineRow,
)
from yi_jing.domain.rules import void_branches


REPORT_WIDTH = 76


class TextReportRenderer:
    """Stateless facade that creates an isolated rendering session per call."""

    def render(self, reading: Reading, sections=None) -> str:
        return _TextReportSession().render(reading, sections)


class _TextReportSession:
    """Mutable state scoped to exactly one report render."""

    def render(self, reading: Reading, sections=None) -> str:
        self._stream = StringIO()
        enabled = coerce_report_sections(sections)

        if enabled.header:
            self._print()
            self._print("=" * REPORT_WIDTH)
            self._print("KINH DỊCH — TAM TIỀN LỤC HÀO".center(REPORT_WIDTH))
            self._print("=" * REPORT_WIDTH)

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

        if enabled.moving_lines:
            self._section("HÀO ĐỘNG")
            moving = reading.primary.moving_positions
            text = ", ".join(f"Hào {position}" for position in moving) if moving else "Không có hào động"
            self._print("  " + text)

        if enabled.primary_lines:
            self._six_line_table(
                "LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG",
                tuple(line.row for line in reading.primary_rows),
                statuses=(
                    tuple(line.status for line in reading.primary_rows)
                    if enabled.primary_line_time_statuses
                    else None
                ),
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
        if enabled.moving_line_relations:
            self._moving_line_relations(reading)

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

        if enabled.legend:
            self._print()
            self._print("  Ký hiệu: ○ Lão dương (9, biến âm) · × Lão âm (6, biến dương).")

        return self._stream.getvalue()

    def _print(self, text: str = "") -> None:
        print(text, file=self._stream)

    def _section(self, title: str) -> None:
        self._print()
        self._print(title)
        self._print("-" * REPORT_WIDTH)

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

    def _six_line_table(
        self,
        title: str,
        rows: tuple[SixLineRow, ...],
        *,
        statuses: tuple[LineTimeStatus, ...] | None = None,
        show_moving: bool = False,
    ) -> None:
        self._section(title)
        moving_header = f"{'Động':<7}" if show_moving else ""
        self._print(
            f"{'Hào':<5}{'Giá trị':<9}{moving_header}{'Nạp Giáp':<12}"
            f"{'Ngũ hành':<10}{'Lục thân':<13}{'Thế/Ứng':<9}{'Lục thần'}"
        )
        self._print("-" * REPORT_WIDTH)
        for index, row in enumerate(rows):
            moving_value = f"{('Có' if row.is_moving else ''):<7}" if show_moving else ""
            nap_giap = f"{row.stem} {row.branch}"
            self._print(
                f"{row.position:<5}{int(row.value):<9}{moving_value}"
                f"{nap_giap:<12}{row.element:<10}{row.six_relation:<13}"
                f"{row.role:<9}{row.god}"
            )
            if statuses is not None:
                self._print(
                    f"      Nhật–Nguyệt: {' · '.join(statuses[index].labels)}"
                )
        self._print("-" * REPORT_WIDTH)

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
