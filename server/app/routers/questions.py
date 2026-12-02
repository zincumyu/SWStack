"""Question list/detail, ask, voting, bookmarks and answers."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from ..models import (
    Answer,
    AnswerComment,
    AnswerVote,
    Bookmark,
    Question,
    QuestionComment,
    QuestionVote,
    Tag,
    utcnow,
)
from ..schemas import (
    BookmarkInput,
    CreateAnswerInput,
    CreateCommentInput,
    CreateQuestionInput,
    VoteInput,
)
from ..security import get_current_user, get_db, get_optional_user
from .notifications import notify
from ..serializers import (
    answer_payload,
    answer_score_map,
    comment_payload,
    question_detail,
    question_score_map,
    question_summary,
    tag_follower_count_map,
)
from ..services import (
    all_public_questions,
    coerce_int,
    get_public_question,
    make_excerpt,
    question_search_text,
    related_for_question,
    viewer_answer_vote_map,
    viewer_bookmarked,
    viewer_question_vote,
)

router = APIRouter(prefix="/api", tags=["questions"])


def _validate_vote(value: int) -> int:
    if value not in (-1, 0, 1):
        raise HTTPException(status_code=422, detail="投票值必须是 -1, 0 或 1")
    return value


MAX_PAGE = 1_000_000
MAX_QUERY_LEN = 80
MAX_TAG_LEN = 32


@router.get("/questions")
def list_questions(
    page: str | None = None,
    pageSize: str | None = None,
    sort: str | None = None,
    tag: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
) -> dict:
    requested_page = min(MAX_PAGE, max(1, coerce_int(page, 1)))
    page_size = min(30, max(1, coerce_int(pageSize, 8)))
    keyword = (q or "").strip()[:MAX_QUERY_LEN]
    tag_slug = (tag or "").strip()[:MAX_TAG_LEN]

    items = [
        question
        for question in all_public_questions(db)
        if (not tag_slug or any(item.slug == tag_slug for item in question.tags))
        and (not keyword or keyword.lower() in question_search_text(question))
    ]

    if sort == "unanswered":
        items = [question for question in items if not question.answers]

    question_scores = question_score_map(db)
    if sort == "votes":
        items.sort(
            key=lambda item: -(item.base_score + question_scores.get(item.id, 0))
        )
    elif sort == "active":
        items.sort(key=lambda item: item.last_activity_at, reverse=True)
    else:
        items.sort(key=lambda item: item.created_at, reverse=True)

    total = len(items)
    start = (requested_page - 1) * page_size
    tag_counts = tag_follower_count_map(db)
    return {
        "items": [
            question_summary(question, question_scores, tag_counts)
            for question in items[start : start + page_size]
        ],
        "total": total,
        "page": requested_page,
        "pageSize": page_size,
    }


@router.get("/questions/{question_id}")
def get_question(
    question_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_optional_user),
) -> dict:
    question = get_public_question(db, question_id)
    db.execute(
        update(Question)
        .where(Question.id == question.id)
        .values(view_count=Question.view_count + 1)
        .execution_options(synchronize_session=False)
    )
    db.commit()
    db.refresh(question)

    question_scores = question_score_map(db)
    answer_scores = answer_score_map(db)
    tag_counts = tag_follower_count_map(db)
    viewer_vote = 0
    bookmarked = False
    answer_votes: dict[int, int] = {}
    if user is not None:
        viewer_vote = viewer_question_vote(db, user.id, question.id)
        bookmarked = viewer_bookmarked(db, user.id, question.id)
        answer_votes = viewer_answer_vote_map(db, user.id, question.id)

    return question_detail(
        question,
        question_scores,
        answer_scores,
        tag_counts,
        viewer_vote=viewer_vote,
        bookmarked=bookmarked,
        answer_viewer_votes=answer_votes,
        related=related_for_question(db, question, question_scores, tag_counts),
    )


@router.post("/questions")
def create_question(
    payload: CreateQuestionInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    title = payload.title.strip()
    body = payload.body.strip()
    requested_tags = [tag.strip() for tag in payload.tags if tag.strip()]

    if len(title) < 8:
        raise HTTPException(status_code=422, detail="标题至少需要 8 个字符")
    if len(body) < 20:
        raise HTTPException(status_code=422, detail="问题描述至少需要 20 个字符")
    if not requested_tags:
        raise HTTPException(status_code=422, detail="请至少添加一个标签")

    selected_tags: list[Tag] = []
    seen_slugs: set[str] = set()
    for raw_slug in requested_tags[:5]:
        slug = raw_slug[:MAX_TAG_LEN]
        if slug in seen_slugs:
            continue
        seen_slugs.add(slug)
        tag = db.scalar(select(Tag).where(Tag.slug == slug))
        if tag is None:
            # The mock accepts free-form tag slugs on questions without adding
            # them to the public tag directory; a hidden row gives us the same
            # behavior while keeping a relational tag reference.
            # Use ON CONFLICT DO NOTHING so concurrent questions with the same
            # new custom tag never fail with a UNIQUE constraint 500.
            db.execute(
                sqlite_insert(Tag)
                .values(
                    slug=slug,
                    name=slug,
                    description="",
                    base_question_count=0,
                    weekly_count=0,
                    base_follower_count=0,
                    status="hidden",
                )
                .on_conflict_do_nothing(index_elements=["slug"])
            )
            tag = db.scalar(select(Tag).where(Tag.slug == slug))
            if tag is None:
                raise HTTPException(status_code=500, detail="无法创建标签")
        selected_tags.append(tag)

    timestamp = utcnow()
    question = Question(
        title=title,
        excerpt=make_excerpt(body),
        body=body,
        base_score=0,
        view_count=1,
        is_featured=False,
        status="published",
        author_id=user.id,
        created_at=timestamp,
        last_activity_at=timestamp,
        tags=selected_tags,
    )
    user.profile_question_count += 1
    for tag in selected_tags:
        tag.base_question_count += 1
        tag.weekly_count += 1

    db.add(question)
    db.commit()

    question_scores = question_score_map(db)
    tag_counts = tag_follower_count_map(db)
    return question_summary(question, question_scores, tag_counts)


@router.post("/questions/{question_id}/vote")
def vote_question(
    question_id: int,
    payload: VoteInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    value = _validate_vote(payload.value)
    question = get_public_question(db, question_id)

    if value == 0:
        db.execute(
            delete(QuestionVote).where(
                QuestionVote.user_id == user.id,
                QuestionVote.question_id == question.id,
            )
        )
    else:
        db.execute(
            sqlite_insert(QuestionVote)
            .values(user_id=user.id, question_id=question.id, value=value)
            .on_conflict_do_update(
                index_elements=["user_id", "question_id"],
                set_={"value": value},
            )
        )
    db.commit()

    score = question.base_score
    rows = db.execute(
        select(QuestionVote.value).where(QuestionVote.question_id == question.id)
    ).all()
    score += sum(int(row[0]) for row in rows)
    return {"score": score, "viewerVote": value}


@router.post("/questions/{question_id}/bookmark")
def bookmark_question(
    question_id: int,
    payload: BookmarkInput | None = None,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    question = get_public_question(db, question_id)
    if payload is not None and payload.bookmarked is not None:
        desired = payload.bookmarked
    else:
        existing = db.scalar(
            select(Bookmark).where(
                Bookmark.user_id == user.id,
                Bookmark.question_id == question.id,
            )
        )
        desired = existing is None

    if desired:
        db.execute(
            sqlite_insert(Bookmark)
            .values(user_id=user.id, question_id=question.id)
            .on_conflict_do_nothing(index_elements=["user_id", "question_id"])
        )
    else:
        db.execute(
            delete(Bookmark).where(
                Bookmark.user_id == user.id,
                Bookmark.question_id == question.id,
            )
        )
    db.commit()
    return {"bookmarked": desired}


@router.post("/questions/{question_id}/answers")
def create_answer(
    question_id: int,
    payload: CreateAnswerInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    question = get_public_question(db, question_id)
    body = payload.body.strip()
    if len(body) < 20:
        raise HTTPException(status_code=422, detail="回答至少需要 20 个字符")

    timestamp = utcnow()
    answer = Answer(
        question_id=question.id,
        body=body,
        base_score=0,
        accepted=False,
        author_id=user.id,
        created_at=timestamp,
    )
    db.add(answer)
    user.profile_answer_count += 1
    question.last_activity_at = timestamp
    if question.author_id != user.id:
        notify(
            db,
            question.author_id,
            type="question_answered",
            title="你的问题收到新回答",
            body=f"{user.name} 回答了你的问题: {question.title}.",
            link=f"/questions/{question.id}",
            created_at=timestamp,
        )
    db.commit()

    return answer_payload(answer, answer_score_map(db))


@router.post("/answers/{answer_id}/vote")
def vote_answer(
    answer_id: int,
    payload: VoteInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    value = _validate_vote(payload.value)
    answer = db.get(Answer, answer_id)
    if answer is None:
        raise HTTPException(status_code=404, detail="没有找到这个回答")
    parent = db.get(Question, answer.question_id)
    if parent is None or parent.status != "published":
        raise HTTPException(status_code=404, detail="没有找到这个回答")

    if value == 0:
        db.execute(
            delete(AnswerVote).where(
                AnswerVote.user_id == user.id,
                AnswerVote.answer_id == answer.id,
            )
        )
    else:
        db.execute(
            sqlite_insert(AnswerVote)
            .values(user_id=user.id, answer_id=answer.id, value=value)
            .on_conflict_do_update(
                index_elements=["user_id", "answer_id"],
                set_={"value": value},
            )
        )
    db.commit()

    rows = db.execute(
        select(AnswerVote.value).where(AnswerVote.answer_id == answer.id)
    ).all()
    score = answer.base_score + sum(int(row[0]) for row in rows)
    return {"score": score, "viewerVote": value}


@router.post("/answers/{answer_id}/accept")
def accept_answer(
    answer_id: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    answer = db.get(Answer, answer_id)
    if answer is None:
        raise HTTPException(status_code=404, detail="没有找到这个回答")
    parent = db.get(Question, answer.question_id)
    if parent is None or parent.status != "published":
        raise HTTPException(status_code=404, detail="没有找到这个回答")
    if parent.author_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="只有提问者或管理员可以采纳回答")

    next_accepted = not bool(answer.accepted)
    db.execute(
        update(Answer)
        .where(Answer.question_id == parent.id)
        .values(accepted=False)
        .execution_options(synchronize_session="fetch")
    )
    answer.accepted = next_accepted
    timestamp = utcnow()
    parent.last_activity_at = timestamp
    if next_accepted and answer.author_id != user.id:
        notify(
            db,
            answer.author_id,
            type="answer_accepted",
            title="你的回答已被采纳",
            body=f"{user.name} 采纳了你在问题「{parent.title}」中的回答.",
            link=f"/questions/{parent.id}#answer-{answer.id}",
            created_at=timestamp,
        )
    db.commit()
    return {
        "answerId": answer.id,
        "accepted": next_accepted,
        "hasAcceptedAnswer": next_accepted,
    }


@router.post("/questions/{question_id}/comments")
def create_question_comment(
    question_id: int,
    payload: CreateCommentInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    question = get_public_question(db, question_id)
    body = payload.body.strip()
    if len(body) < 5 or len(body) > 600:
        raise HTTPException(status_code=422, detail="评论长度需在 5 到 600 个字符之间")

    timestamp = utcnow()
    comment = QuestionComment(
        question_id=question.id,
        author_id=user.id,
        body=body,
        created_at=timestamp,
    )
    db.add(comment)
    question.last_activity_at = timestamp
    if question.author_id != user.id:
        notify(
            db,
            question.author_id,
            type="comment_received",
            title="你的问题收到新评论",
            body=f"{user.name} 评论了你的问题: {question.title}.",
            link=f"/questions/{question.id}",
            created_at=timestamp,
        )
    db.commit()
    db.refresh(comment)
    return comment_payload(comment)


@router.post("/answers/{answer_id}/comments")
def create_answer_comment(
    answer_id: int,
    payload: CreateCommentInput,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    answer = db.get(Answer, answer_id)
    if answer is None:
        raise HTTPException(status_code=404, detail="没有找到这个回答")
    parent = db.get(Question, answer.question_id)
    if parent is None or parent.status != "published":
        raise HTTPException(status_code=404, detail="没有找到这个回答")

    body = payload.body.strip()
    if len(body) < 5 or len(body) > 600:
        raise HTTPException(status_code=422, detail="评论长度需在 5 到 600 个字符之间")

    timestamp = utcnow()
    comment = AnswerComment(
        answer_id=answer.id,
        author_id=user.id,
        body=body,
        created_at=timestamp,
    )
    db.add(comment)
    parent.last_activity_at = timestamp
    if answer.author_id != user.id:
        notify(
            db,
            answer.author_id,
            type="comment_received",
            title="你的回答收到新评论",
            body=f"{user.name} 评论了你在「{parent.title}」中的回答.",
            link=f"/questions/{parent.id}#answer-{answer.id}",
            created_at=timestamp,
        )
    db.commit()
    db.refresh(comment)
    return comment_payload(comment)


@router.get("/me/bookmarks")
def list_my_bookmarks(
    page: str | None = None,
    pageSize: str | None = None,
    user=Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    requested_page = min(MAX_PAGE, max(1, coerce_int(page, 1)))
    page_size = min(30, max(1, coerce_int(pageSize, 12)))

    saved_ids = set(
        db.scalars(
            select(Bookmark.question_id).where(Bookmark.user_id == user.id)
        ).all()
    )
    items = [
        question
        for question in all_public_questions(db)
        if question.id in saved_ids
    ]
    items.sort(key=lambda item: item.last_activity_at, reverse=True)
    total = len(items)
    start = (requested_page - 1) * page_size
    question_scores = question_score_map(db)
    tag_counts = tag_follower_count_map(db)
    return {
        "items": [
            question_summary(question, question_scores, tag_counts)
            for question in items[start : start + page_size]
        ],
        "total": total,
        "page": requested_page,
        "pageSize": page_size,
    }
