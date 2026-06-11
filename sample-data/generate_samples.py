"""
Generates sample Excel templates for student import and paper import.
Run: python generate_samples.py
"""
import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER_FILL = PatternFill(start_color='6366F1', end_color='6366F1', fill_type='solid')
HEADER_FONT = Font(bold=True, color='FFFFFF')


def style_header(ws, row):
    for cell in ws[row]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center')


def make_students():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Students'
    ws.append(['Student ID', 'Name', 'Class'])
    style_header(ws, 1)
    rows = [
        ['2024100101', 'Alice Johnson', '24 Computer Science 3-1'],
        ['2024100102', 'Bob Smith', '24 Computer Science 3-1'],
        ['2024100103', 'Charlie Brown', '24 Computer Science 3-1'],
        ['2024100104', 'Diana Prince', '24 Computer Science 3-2'],
        ['2024100105', 'Ethan Hunt', '24 Computer Science 3-2'],
    ]
    for r in rows:
        ws.append(r)
    for col in ['A', 'B', 'C']:
        ws.column_dimensions[col].width = 24
    wb.save(os.path.join(HERE, 'students_template.xlsx'))
    print('Created students_template.xlsx')


def make_paper():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Paper'
    # Row 1: title
    ws.append(['Web Development Final Exam'])
    ws['A1'].font = Font(bold=True, size=14)
    # Row 2: duration
    ws.append(['Duration (minutes)', 90])
    # Row 3: headers
    headers = ['No.', 'Type', 'Content', 'Option A', 'Option B', 'Option C', 'Option D', 'Answer', 'Score', 'Keywords']
    ws.append(headers)
    style_header(ws, 3)
    # Row 4: instruction (skipped by parser)
    ws.append(['Data starts below. Types: single_choice / multiple_choice / true_false / fill_blank / short_answer / programming'])
    # Row 5+: questions
    questions = [
        [1, 'single_choice', 'What does HTML stand for?', 'HyperText Markup Language', 'HyperText Machine Language', 'HighText Markup Language', 'HyperTool Markup Language', 'A', 5, ''],
        [2, 'multiple_choice', 'Which are JavaScript data types?', 'String', 'Boolean', 'Integer', 'Object', 'ABD', 5, ''],
        [3, 'true_false', 'CSS stands for Cascading Style Sheets.', '', '', '', '', 'T', 5, ''],
        [4, 'fill_blank', 'The HTML tag for the largest heading is ____.', '', '', '', '', 'h1', 5, 'h1,heading'],
        [5, 'short_answer', 'Explain the difference between let and var in JavaScript.', '', '', '', '', 'let is block-scoped while var is function-scoped', 10, 'block scope,function scope,hoisting'],
        [6, 'programming', 'Write a JavaScript function that returns the factorial of n.', '', '', '', '', 'function factorial(n){return n<=1?1:n*factorial(n-1)}', 15, 'recursion,factorial'],
    ]
    for q in questions:
        ws.append(q)

    widths = [6, 16, 45, 22, 22, 22, 22, 12, 8, 24]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    wb.save(os.path.join(HERE, 'paper_template.xlsx'))
    print('Created paper_template.xlsx')


if __name__ == '__main__':
    make_students()
    make_paper()
    print('Done.')
