"""Serialisasi materi, komentar, dan pengumuman."""
from .common import iso
from .users import user_to_dict


def comment_to_dict(comment):
    author = comment.author or (
        comment.member_id.user_id if comment.member_id else None
    )
    return {
        'id': comment.id,
        'author': user_to_dict(author, public=True) if author else None,
        'body': comment.comment,
        'created_at': iso(comment.created_at),
    }


def content_to_dict(content, include_comments=False):
    data = {
        'id': content.id,
        'name': content.name,
        'description': content.description,
        'video_url': content.video_url,
        'file_url': content.file_attachment.url if content.file_attachment else None,
        'order': content.order,
        'parent_id': content.parent_id_id,
        'comment_count': content.comments.count(),
        'created_at': iso(content.created_at),
    }
    if include_comments:
        data['comments'] = [comment_to_dict(c) for c in content.comments.select_related('member_id__user_id', 'author')]
    return data


def announcement_to_dict(announcement):
    return {
        'id': announcement.id,
        'title': announcement.title,
        'body': announcement.body,
        'author': user_to_dict(announcement.author),
        'created_at': iso(announcement.created_at),
    }
