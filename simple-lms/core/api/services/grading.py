"""Perhitungan buku nilai mata kuliah."""
from ...models import QuizAttempt, Submission
from ..serializers.users import user_to_dict


def gradebook(course, user, access):
    assignments = list(course.assignments.all())
    quizzes = list(course.quizzes.filter(is_published=True))
    members = list(
        course.coursemember.select_related('user_id', 'user_id__profile')
        .order_by('user_id__username')
    )

    # Ambil semua nilai dalam 2 query, bukan N x M query.
    submission_map = {
        (s['assignment_id'], s['member_id']): s['score']
        for s in Submission.objects.filter(
            assignment__course=course
        ).values('assignment_id', 'member_id', 'score')
    }
    attempt_map = {
        (a['quiz_id'], a['member_id']): a['score']
        for a in QuizAttempt.objects.filter(
            quiz__course=course, submitted_at__isnull=False
        ).values('quiz_id', 'member_id', 'score')
    }
    quiz_totals = {
        quiz.id: sum(q.points for q in quiz.questions.all()) for quiz in quizzes
    }

    def average(items):
        values = [v for v in items if v is not None]
        return round(sum(values) / len(values), 2) if values else None

    rows = []
    for member in members:
        assignment_scores = {
            str(a.id): submission_map.get((a.id, member.id)) for a in assignments
        }
        assignment_percents = {}
        for assignment in assignments:
            raw = assignment_scores[str(assignment.id)]
            assignment_percents[str(assignment.id)] = (
                round((raw / assignment.max_score) * 100, 2)
                if raw is not None and assignment.max_score
                else None
            )

        quiz_scores = {}
        for quiz in quizzes:
            total = quiz_totals.get(quiz.id) or 0
            raw = attempt_map.get((quiz.id, member.id))
            quiz_scores[str(quiz.id)] = (
                round((raw / total) * 100, 2) if raw is not None and total else None
            )

        # Semua komponen dinormalisasi ke persen agar adil saat max_score beda.
        all_percents = list(assignment_percents.values()) + list(quiz_scores.values())
        rows.append({
            'member_id': member.id,
            'user': user_to_dict(member.user_id),
            'assignment_scores': assignment_scores,
            'assignment_percents': assignment_percents,
            'quiz_scores': quiz_scores,
            'average': average(all_percents),
        })

    data = {
        'assignments': [
            {'id': a.id, 'title': a.title, 'max_score': a.max_score} for a in assignments
        ],
        'quizzes': [
            {'id': q.id, 'title': q.title} for q in quizzes
        ],
        'students': rows,
    }
    if access == 'mahasiswa':
        me = next((r for r in rows if r['user']['id'] == user.id), None)
        data['me'] = me
        data['students'] = []
    return data
