"""Endpoint buku nilai dan ekspor CSV."""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..helpers import csv_response, forbidden, get_course_or_404
from ..services.grading import gradebook
from ..services.permissions import course_access


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_grades(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()
    return Response({'grades': gradebook(course, request.user, access)})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def course_grades_export(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if access not in ('admin', 'dosen'):
        return forbidden('Hanya dosen pengampu yang bisa mengekspor nilai.')
    data = gradebook(course, request.user, access)
    headers = ['NIM/NIP', 'Username', 'Nama']
    headers += [f'Tugas: {a["title"]}' for a in data['assignments']]
    headers += [f'Kuis: {q["title"]} (%)' for q in data['quizzes']]
    headers += ['Rata-rata (%)']
    rows = []
    for student in data['students']:
        user = student['user']
        row = [user.get('nim_nip', ''), user['username'], user['fullname']]
        row += [
            student['assignment_scores'].get(str(a['id']), '')
            for a in data['assignments']
        ]
        row += [
            student['quiz_scores'].get(str(q['id']), '')
            for q in data['quizzes']
        ]
        row.append(student['average'] if student['average'] is not None else '')
        rows.append(row)
    filename = f'nilai-{course.code or course.id}.csv'
    return csv_response(filename, headers, rows)
