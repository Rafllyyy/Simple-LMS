"""Serialisasi topik dan balasan forum."""
from .common import iso
from .users import user_to_dict


def forum_topic_to_dict(topic, detail=False):
    data = {
        'id': topic.id,
        'title': topic.title,
        'body': topic.body,
        'author': user_to_dict(topic.author, public=True),
        'reply_count': topic.posts.count(),
        'created_at': iso(topic.created_at),
    }
    if detail:
        data['replies'] = [
            {
                'id': post.id,
                'author': user_to_dict(post.author, public=True),
                'body': post.body,
                'created_at': iso(post.created_at),
            }
            for post in topic.posts.select_related('author')
        ]
    return data
