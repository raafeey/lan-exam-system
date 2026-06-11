"""
Auto-grading logic for all objective question types.
Returns (score_obtained, is_correct).
"""


def grade_answer(question, student_answer: str) -> tuple[float, bool | None]:
    q_type = question.type
    correct = (question.answer or '').strip()
    student = (student_answer or '').strip()
    max_score = float(question.score)

    if q_type == 'single_choice':
        is_correct = student.upper() == correct.upper()
        return (max_score if is_correct else 0.0, is_correct)

    elif q_type == 'true_false':
        s = student.upper()
        c = correct.upper()
        # Normalize variations: True/False, T/F, 1/0
        def normalize(v):
            v = v.strip().upper()
            if v in ('T', 'TRUE', '1', 'YES'): return 'T'
            if v in ('F', 'FALSE', '0', 'NO'): return 'F'
            return v
        is_correct = normalize(s) == normalize(c)
        return (max_score if is_correct else 0.0, is_correct)

    elif q_type == 'multiple_choice':
        # Both should be sets of uppercase letters
        correct_set = set(c.upper() for c in correct if c.isalpha())
        student_set = set(c.upper() for c in student if c.isalpha())
        is_correct = correct_set == student_set
        return (max_score if is_correct else 0.0, is_correct)

    elif q_type == 'fill_blank':
        keywords = question.keywords
        # Exact match against reference answer (case-insensitive) = full credit
        if correct and student.lower() == correct.lower():
            return (max_score, True)
        if not keywords:
            # No keywords and no exact match: manual grading required
            return (0.0, None) if not correct else (0.0, False)
        # Keywords are acceptable alternative answers: any match = full credit
        student_lower = student.lower()
        if any(kw.lower() in student_lower for kw in keywords):
            return (max_score, True)
        return (0.0, False)

    # short_answer and programming require manual grading
    return (0.0, None)


def is_auto_gradable(q_type: str) -> bool:
    return q_type in ('single_choice', 'multiple_choice', 'true_false', 'fill_blank')


def run_auto_grading(exam_record, questions, answers_map):
    """
    Grade all auto-gradable answers for an exam_record.
    answers_map: {question_id: Answer}
    Returns updated answers list.
    """
    updated = []
    for question in questions:
        if not is_auto_gradable(question.type):
            continue
        answer = answers_map.get(question.id)
        if not answer:
            continue
        score, is_correct = grade_answer(question, answer.student_answer or '')
        answer.score_obtained = score
        answer.is_correct = is_correct
        answer.graded_by = 'auto'
        updated.append(answer)
    return updated
