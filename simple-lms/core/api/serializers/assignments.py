"""Serialisasi tugas dan pengumpulan."""
from django.utils import timezone

from ...models import Submission
from .common import iso
from .users import user_to_dict
from ..services.permissions import member_of


def submission_to_dict(submission, include_member=True):
    data = {
        'id': submission.id,
        'text': submission.text,
        'file_url': submission.file.url if submission.file else None,
        'submitted_at': iso(submission.submitted_at),
        'is_late': submission.is_late,
        'score': submission.score,
        'feedback': submission.feedback,
        'graded_at': iso(submission.graded_at),
        'graded_by': user_to_dict(submission.graded_by) if submission.graded_by else None,
    }
    if include_member:
        data['member'] = {
            'id': submission.member.id,
            'user': user_to_dict(submission.member.user_id),
            'roles': submission.member.roles,
        }
    return data


def assignment_to_dict(assignment, user, access, detail=False):
    data = {
        'id': assignment.id,
        'title': assignment.title,
        'description': assignment.description,
        'due_date': iso(assignment.due_date),
        'max_score': assignment.max_score,
        'created_at': iso(assignment.created_at),
        'is_overdue': bool(assignment.due_date and assignment.due_date < timezone.now()),
    }

    if access in ('admin', 'dosen'):
        data['submission_count'] = assignment.submissions.count()
        data['graded_count'] = assignment.submissions.filter(score__isnull=False).count()
        data['member_count'] = assignment.course.coursemember.count()
        if detail:
            data['submissions'] = [
                submission_to_dict(s)
                for s in assignment.submissions.select_related(
                    'member__user_id', 'graded_by'
                ).order_by('member__user_id__username')
            ]
    else:
        member = member_of(user, assignment.course)
        submission = None
        if member:
            submission = Submission.objects.filter(assignment=assignment, member=member).first()
        data['my_submission'] = submission_to_dict(submission, include_member=False) if submission else None
    return data
