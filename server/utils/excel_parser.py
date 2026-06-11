"""
Excel import/export helpers.
"""
import io
import openpyxl
from datetime import datetime


def parse_students_excel(file_stream) -> list[dict]:
    wb = openpyxl.load_workbook(file_stream, read_only=True, data_only=True)
    ws = wb.active
    students = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        student_no = str(row[0]).strip()
        name = str(row[1]).strip() if row[1] else ''
        class_name = str(row[2]).strip() if len(row) > 2 and row[2] else ''
        if student_no:
            students.append({'student_no': student_no, 'name': name, 'class_name': class_name})
    return students


def parse_paper_excel(file_stream) -> dict:
    wb = openpyxl.load_workbook(file_stream, read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))

    title = str(rows[0][0]).strip() if rows[0][0] else 'Untitled Paper'
    duration = 90
    if len(rows) > 1 and rows[1] and len(rows[1]) > 1 and rows[1][1]:
        try:
            duration = int(rows[1][1])
        except (ValueError, TypeError):
            pass

    questions = []
    for row in rows[4:]:  # data starts at row 5 (index 4)
        if not row or not row[0]:
            continue
        try:
            int(str(row[0]).strip())
        except (ValueError, TypeError):
            continue  # skip non-numeric first column

        q_type = str(row[1]).strip().lower() if row[1] else ''
        content = str(row[2]).strip() if row[2] else ''
        opt_a = str(row[3]).strip() if len(row) > 3 and row[3] else ''
        opt_b = str(row[4]).strip() if len(row) > 4 and row[4] else ''
        opt_c = str(row[5]).strip() if len(row) > 5 and row[5] else ''
        opt_d = str(row[6]).strip() if len(row) > 6 and row[6] else ''
        answer = str(row[7]).strip() if len(row) > 7 and row[7] else ''
        try:
            score = float(row[8]) if len(row) > 8 and row[8] else 0
        except (ValueError, TypeError):
            score = 0
        keywords_raw = str(row[9]).strip() if len(row) > 9 and row[9] else ''
        keywords = [k.strip() for k in keywords_raw.split(',') if k.strip()] if keywords_raw else []

        options = []
        for key, val in [('A', opt_a), ('B', opt_b), ('C', opt_c), ('D', opt_d)]:
            if val:
                options.append({'key': key, 'value': val})

        if content:
            questions.append({
                'type': q_type,
                'content': content,
                'options': options,
                'answer': answer,
                'score': score,
                'keywords': keywords,
            })

    return {'title': title, 'duration_minutes': duration, 'questions': questions}


def export_results_excel(exam_name: str, records: list[dict]) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Results'

    headers = ['Student ID', 'Name', 'Class', 'Objective Score', 'Subjective Score', 'Total Score', 'Status', 'Submit Time']
    ws.append(headers)

    # Style header row
    from openpyxl.styles import Font, PatternFill, Alignment
    header_fill = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')

    for r in records:
        ws.append([
            r.get('student_no', ''),
            r.get('student_name', ''),
            r.get('class_name', ''),
            r.get('objective_score', 0),
            r.get('subjective_score', 0),
            r.get('total_score', 0),
            r.get('status', ''),
            r.get('submit_time', ''),
        ])

    # Auto-size columns
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 30)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()
