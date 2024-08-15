import logging
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

logger = logging.getLogger(__name__)


def generate_excel_report(results: list[dict], report_dir: Path) -> Path:
    """Create a styled two-sheet Excel report from the current run results."""
    report_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    report_path = report_dir / f"pricepulse_report_{today}.xlsx"

    wb = Workbook()

    # Sheet 1: Summary
    summary_ws = wb.active
    summary_ws.title = "Summary"
    alerts_count = sum(1 for r in results if r["status"] == "ALERT")

    summary_rows = [
        ("PricePulse Run Summary", ""),
        ("Generated At", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Total Pairs Checked", len(results)),
        ("Alerts Triggered", alerts_count),
    ]
    for row in summary_rows:
        summary_ws.append(row)

    summary_ws["A1"].font = Font(bold=True, size=13)
    summary_ws.column_dimensions["A"].width = 24
    summary_ws.column_dimensions["B"].width = 22

    # Sheet 2: Rate Checks
    details_ws = wb.create_sheet(title="Rate Checks")
    headers = [
        "Pair", "Live Rate", "Previous Rate", "Change",
        "Target Rate", "Condition", "Status", "Checked At",
    ]
    details_ws.append(headers)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    alert_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    ok_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")

    for col_idx in range(1, len(headers) + 1):
        cell = details_ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for r in results:
        prev_display = round(r["previous_rate"], 4) if r["previous_rate"] is not None else "N/A"
        change_display = round(r["change"], 4) if r["change"] is not None else "N/A"

        details_ws.append([
            f"{r['base']}->{r['target']}",
            round(r["live_rate"], 4),
            prev_display,
            change_display,
            round(r["target_rate"], 4),
            r["alert_when"],
            r["status"],
            r["checked_at"],
        ])

        status_cell = details_ws.cell(row=details_ws.max_row, column=7)
        status_cell.fill = alert_fill if r["status"] == "ALERT" else ok_fill
        status_cell.alignment = Alignment(horizontal="center")

    # Auto-fit column widths
    for column_cells in details_ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in column_cells)
        col_letter = column_cells[0].column_letter
        details_ws.column_dimensions[col_letter].width = max_len + 4

    wb.save(report_path)
    logger.info("Excel report saved to %s", report_path)
    return report_path