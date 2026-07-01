from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_child_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.ChildProfiles)

    child_profiles_all = query.all()
    child_profiles_all = (
        [new_data.to_dict() for new_data in child_profiles_all]
        if child_profiles_all
        else child_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_profiles_all": child_profiles_all},
    }
    return res


async def get_child_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChildProfiles)
    query = query.filter(and_(models.ChildProfiles.id == id))

    child_profiles_one = query.first()

    child_profiles_one = (
        (
            child_profiles_one.to_dict()
            if hasattr(child_profiles_one, "to_dict")
            else vars(child_profiles_one)
        )
        if child_profiles_one
        else child_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_profiles_one": child_profiles_one},
    }
    return res


async def post_child_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostChildProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    grade_level: str = raw_data.grade_level
    avatar_url: str = raw_data.avatar_url
    streak_count: Union[int, float] = raw_data.streak_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "age": age,
        "name": name,
        "user_id": user_id,
        "avatar_url": avatar_url,
        "grade_level": grade_level,
        "streak_count": streak_count,
        "created_at_dt": created_at_dt,
    }
    new_child_profiles = models.ChildProfiles(**record_to_be_added)
    db.add(new_child_profiles)
    db.commit()
    db.refresh(new_child_profiles)
    child_profiles_inserted_record = new_child_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_profiles_inserted_record": child_profiles_inserted_record},
    }
    return res


async def put_child_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChildProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    grade_level: str = raw_data.grade_level
    avatar_url: str = raw_data.avatar_url
    streak_count: Union[int, float] = raw_data.streak_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ChildProfiles)
    query = query.filter(and_(models.ChildProfiles.id == id))
    child_profiles_edited_record = query.first()

    if child_profiles_edited_record:
        for key, value in {
            "id": id,
            "age": age,
            "name": name,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "grade_level": grade_level,
            "streak_count": streak_count,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(child_profiles_edited_record, key, value)

        db.commit()

        db.refresh(child_profiles_edited_record)

        child_profiles_edited_record = (
            child_profiles_edited_record.to_dict()
            if hasattr(child_profiles_edited_record, "to_dict")
            else vars(child_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_profiles_edited_record": child_profiles_edited_record},
    }
    return res


async def get_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.Badges)

    badges_all = query.all()
    badges_all = (
        [new_data.to_dict() for new_data in badges_all] if badges_all else badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_all": badges_all},
    }
    return res


async def get_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    badges_one = query.first()

    badges_one = (
        (badges_one.to_dict() if hasattr(badges_one, "to_dict") else vars(badges_one))
        if badges_one
        else badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_one": badges_one},
    }
    return res


async def post_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostBadges,
):
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    criteria: str = raw_data.criteria
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "criteria": criteria,
        "icon_url": icon_url,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_badges = models.Badges(**record_to_be_added)
    db.add(new_badges)
    db.commit()
    db.refresh(new_badges)
    badges_inserted_record = new_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_inserted_record": badges_inserted_record},
    }
    return res


async def put_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBadgesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    icon_url: str = raw_data.icon_url
    criteria: str = raw_data.criteria
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))
    badges_edited_record = query.first()

    if badges_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "criteria": criteria,
            "icon_url": icon_url,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(badges_edited_record, key, value)

        db.commit()

        db.refresh(badges_edited_record)

        badges_edited_record = (
            badges_edited_record.to_dict()
            if hasattr(badges_edited_record, "to_dict")
            else vars(badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_edited_record": badges_edited_record},
    }
    return res


async def delete_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        badges_deleted = record_to_delete.to_dict()
    else:
        badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_deleted": badges_deleted},
    }
    return res


async def get_child_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.ChildBadges)

    child_badges_all = query.all()
    child_badges_all = (
        [new_data.to_dict() for new_data in child_badges_all]
        if child_badges_all
        else child_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_badges_all": child_badges_all},
    }
    return res


async def get_child_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChildBadges)
    query = query.filter(and_(models.ChildBadges.id == id))

    child_badges_one = query.first()

    child_badges_one = (
        (
            child_badges_one.to_dict()
            if hasattr(child_badges_one, "to_dict")
            else vars(child_badges_one)
        )
        if child_badges_one
        else child_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_badges_one": child_badges_one},
    }
    return res


async def post_child_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostChildBadges,
):
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "badge_id": badge_id,
        "earned_at_dt": earned_at_dt,
        "child_profile_id": child_profile_id,
    }
    new_child_badges = models.ChildBadges(**record_to_be_added)
    db.add(new_child_badges)
    db.commit()
    db.refresh(new_child_badges)
    child_badges_inserted_record = new_child_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_badges_inserted_record": child_badges_inserted_record},
    }
    return res


async def get_lessons(
    request: Request,
    db: Session,
):

    query = db.query(models.Lessons)

    lessons_all = query.all()
    lessons_all = (
        [new_data.to_dict() for new_data in lessons_all] if lessons_all else lessons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_all": lessons_all},
    }
    return res


async def get_lessons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))

    lessons_one = query.first()

    lessons_one = (
        (
            lessons_one.to_dict()
            if hasattr(lessons_one, "to_dict")
            else vars(lessons_one)
        )
        if lessons_one
        else lessons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_one": lessons_one},
    }
    return res


async def post_lessons(
    request: Request,
    db: Session,
    raw_data: schemas.PostLessons,
):
    title: str = raw_data.title
    subject: str = raw_data.subject
    difficulty: str = raw_data.difficulty
    content_blocks: str = raw_data.content_blocks
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "subject": subject,
        "difficulty": difficulty,
        "is_published": is_published,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "updated_at_dt": updated_at_dt,
        "content_blocks": content_blocks,
    }
    new_lessons = models.Lessons(**record_to_be_added)
    db.add(new_lessons)
    db.commit()
    db.refresh(new_lessons)
    lessons_inserted_record = new_lessons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_inserted_record": lessons_inserted_record},
    }
    return res


async def put_lessons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLessonsId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    subject: str = raw_data.subject
    difficulty: str = raw_data.difficulty
    content_blocks: str = raw_data.content_blocks
    thumbnail_url: str = raw_data.thumbnail_url
    is_published: Union[int, float] = raw_data.is_published
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))
    lessons_edited_record = query.first()

    if lessons_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "subject": subject,
            "difficulty": difficulty,
            "is_published": is_published,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "updated_at_dt": updated_at_dt,
            "content_blocks": content_blocks,
        }.items():
            setattr(lessons_edited_record, key, value)

        db.commit()

        db.refresh(lessons_edited_record)

        lessons_edited_record = (
            lessons_edited_record.to_dict()
            if hasattr(lessons_edited_record, "to_dict")
            else vars(lessons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_edited_record": lessons_edited_record},
    }
    return res


async def delete_lessons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Lessons)
    query = query.filter(and_(models.Lessons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        lessons_deleted = record_to_delete.to_dict()
    else:
        lessons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"lessons_deleted": lessons_deleted},
    }
    return res


async def get_progress_records(
    request: Request,
    db: Session,
):

    query = db.query(models.ProgressRecords)

    progress_records_all = query.all()
    progress_records_all = (
        [new_data.to_dict() for new_data in progress_records_all]
        if progress_records_all
        else progress_records_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_records_all": progress_records_all},
    }
    return res


async def get_progress_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProgressRecords)
    query = query.filter(and_(models.ProgressRecords.id == id))

    progress_records_one = query.first()

    progress_records_one = (
        (
            progress_records_one.to_dict()
            if hasattr(progress_records_one, "to_dict")
            else vars(progress_records_one)
        )
        if progress_records_one
        else progress_records_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_records_one": progress_records_one},
    }
    return res


async def post_progress_records(
    request: Request,
    db: Session,
    raw_data: schemas.PostProgressRecords,
):
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    lesson_id: Union[int, float] = raw_data.lesson_id
    quiz_score: Union[int, float] = raw_data.quiz_score
    stars_earned: Union[int, float] = raw_data.stars_earned
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "lesson_id": lesson_id,
        "quiz_score": quiz_score,
        "stars_earned": stars_earned,
        "created_at_dt": created_at_dt,
        "completed_at_dt": completed_at_dt,
        "child_profile_id": child_profile_id,
    }
    new_progress_records = models.ProgressRecords(**record_to_be_added)
    db.add(new_progress_records)
    db.commit()
    db.refresh(new_progress_records)
    progress_records_inserted_record = new_progress_records.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_records_inserted_record": progress_records_inserted_record},
    }
    return res


async def put_progress_records_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProgressRecordsId,
):
    id: str = raw_data.id
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    lesson_id: Union[int, float] = raw_data.lesson_id
    quiz_score: Union[int, float] = raw_data.quiz_score
    stars_earned: Union[int, float] = raw_data.stars_earned
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProgressRecords)
    query = query.filter(and_(models.ProgressRecords.id == id))
    progress_records_edited_record = query.first()

    if progress_records_edited_record:
        for key, value in {
            "id": id,
            "lesson_id": lesson_id,
            "quiz_score": quiz_score,
            "stars_earned": stars_earned,
            "created_at_dt": created_at_dt,
            "completed_at_dt": completed_at_dt,
            "child_profile_id": child_profile_id,
        }.items():
            setattr(progress_records_edited_record, key, value)

        db.commit()

        db.refresh(progress_records_edited_record)

        progress_records_edited_record = (
            progress_records_edited_record.to_dict()
            if hasattr(progress_records_edited_record, "to_dict")
            else vars(progress_records_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_records_edited_record": progress_records_edited_record},
    }
    return res


async def get_daily_activity_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyActivityLogs)

    daily_activity_logs_all = query.all()
    daily_activity_logs_all = (
        [new_data.to_dict() for new_data in daily_activity_logs_all]
        if daily_activity_logs_all
        else daily_activity_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_activity_logs_all": daily_activity_logs_all},
    }
    return res


async def get_daily_activity_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyActivityLogs)
    query = query.filter(and_(models.DailyActivityLogs.id == id))

    daily_activity_logs_one = query.first()

    daily_activity_logs_one = (
        (
            daily_activity_logs_one.to_dict()
            if hasattr(daily_activity_logs_one, "to_dict")
            else vars(daily_activity_logs_one)
        )
        if daily_activity_logs_one
        else daily_activity_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_activity_logs_one": daily_activity_logs_one},
    }
    return res


async def post_daily_activity_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyActivityLogs,
):
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    activity_date_dt: str = convert_to_datetime(raw_data.activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "created_at_dt": created_at_dt,
        "activity_date_dt": activity_date_dt,
        "child_profile_id": child_profile_id,
    }
    new_daily_activity_logs = models.DailyActivityLogs(**record_to_be_added)
    db.add(new_daily_activity_logs)
    db.commit()
    db.refresh(new_daily_activity_logs)
    daily_activity_logs_inserted_record = new_daily_activity_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_activity_logs_inserted_record": daily_activity_logs_inserted_record
        },
    }
    return res


async def put_daily_activity_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyActivityLogsId,
):
    id: str = raw_data.id
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    activity_date_dt: str = convert_to_datetime(raw_data.activity_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyActivityLogs)
    query = query.filter(and_(models.DailyActivityLogs.id == id))
    daily_activity_logs_edited_record = query.first()

    if daily_activity_logs_edited_record:
        for key, value in {
            "id": id,
            "created_at_dt": created_at_dt,
            "activity_date_dt": activity_date_dt,
            "child_profile_id": child_profile_id,
        }.items():
            setattr(daily_activity_logs_edited_record, key, value)

        db.commit()

        db.refresh(daily_activity_logs_edited_record)

        daily_activity_logs_edited_record = (
            daily_activity_logs_edited_record.to_dict()
            if hasattr(daily_activity_logs_edited_record, "to_dict")
            else vars(daily_activity_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "daily_activity_logs_edited_record": daily_activity_logs_edited_record
        },
    }
    return res


async def delete_child_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChildProfiles)
    query = query.filter(and_(models.ChildProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        child_profiles_deleted = record_to_delete.to_dict()
    else:
        child_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_profiles_deleted": child_profiles_deleted},
    }
    return res


async def get_quizzes(
    request: Request,
    db: Session,
):

    query = db.query(models.Quizzes)

    quizzes_all = query.all()
    quizzes_all = (
        [new_data.to_dict() for new_data in quizzes_all] if quizzes_all else quizzes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_all": quizzes_all},
    }
    return res


async def get_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    quizzes_one = query.first()

    quizzes_one = (
        (
            quizzes_one.to_dict()
            if hasattr(quizzes_one, "to_dict")
            else vars(quizzes_one)
        )
        if quizzes_one
        else quizzes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_one": quizzes_one},
    }
    return res


async def post_quizzes(
    request: Request,
    db: Session,
    raw_data: schemas.PostQuizzes,
):
    lesson_id: Union[int, float] = raw_data.lesson_id
    questions: str = raw_data.questions
    max_stars: Union[int, float] = raw_data.max_stars
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "lesson_id": lesson_id,
        "max_stars": max_stars,
        "questions": questions,
        "created_at_dt": created_at_dt,
    }
    new_quizzes = models.Quizzes(**record_to_be_added)
    db.add(new_quizzes)
    db.commit()
    db.refresh(new_quizzes)
    quizzes_inserted_record = new_quizzes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_inserted_record": quizzes_inserted_record},
    }
    return res


async def put_child_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChildBadgesId,
):
    id: str = raw_data.id
    child_profile_id: Union[int, float] = raw_data.child_profile_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.ChildBadges)
    query = query.filter(and_(models.ChildBadges.id == id))
    child_badges_edited_record = query.first()

    if child_badges_edited_record:
        for key, value in {
            "id": id,
            "badge_id": badge_id,
            "earned_at_dt": earned_at_dt,
            "child_profile_id": child_profile_id,
        }.items():
            setattr(child_badges_edited_record, key, value)

        db.commit()

        db.refresh(child_badges_edited_record)

        child_badges_edited_record = (
            child_badges_edited_record.to_dict()
            if hasattr(child_badges_edited_record, "to_dict")
            else vars(child_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_badges_edited_record": child_badges_edited_record},
    }
    return res


async def delete_child_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChildBadges)
    query = query.filter(and_(models.ChildBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        child_badges_deleted = record_to_delete.to_dict()
    else:
        child_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"child_badges_deleted": child_badges_deleted},
    }
    return res


async def delete_progress_records_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProgressRecords)
    query = query.filter(and_(models.ProgressRecords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        progress_records_deleted = record_to_delete.to_dict()
    else:
        progress_records_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_records_deleted": progress_records_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def delete_daily_activity_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyActivityLogs)
    query = query.filter(and_(models.DailyActivityLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_activity_logs_deleted = record_to_delete.to_dict()
    else:
        daily_activity_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_activity_logs_deleted": daily_activity_logs_deleted},
    }
    return res


async def put_quizzes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutQuizzesId,
):
    id: str = raw_data.id
    lesson_id: Union[int, float] = raw_data.lesson_id
    questions: str = raw_data.questions
    max_stars: Union[int, float] = raw_data.max_stars
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))
    quizzes_edited_record = query.first()

    if quizzes_edited_record:
        for key, value in {
            "id": id,
            "lesson_id": lesson_id,
            "max_stars": max_stars,
            "questions": questions,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(quizzes_edited_record, key, value)

        db.commit()

        db.refresh(quizzes_edited_record)

        quizzes_edited_record = (
            quizzes_edited_record.to_dict()
            if hasattr(quizzes_edited_record, "to_dict")
            else vars(quizzes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_edited_record": quizzes_edited_record},
    }
    return res


async def delete_quizzes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Quizzes)
    query = query.filter(and_(models.Quizzes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        quizzes_deleted = record_to_delete.to_dict()
    else:
        quizzes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"quizzes_deleted": quizzes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """LL07LEk5XiownDq2OTQmxraNr4Hy_RL18FqbplLOAoM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """LL07LEk5XiownDq2OTQmxraNr4Hy_RL18FqbplLOAoM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzMwOEBtYXlzb24uZGV2IiwgInVzZXJfaWQiOiAiNzFiMTVkZWQ2Yzk2NDc0ZGE5ZTMxMWU3YjFiNjM3ODciLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiNzFiMTVkZWQ2Yzk2NDc0ZGE5ZTMxMWU3YjFiNjM3ODciLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODM0ODk1OTUsICJleHBpcnlfdGltZSI6IDE3ODM0ODk1OTV97PWMPiEP5guk06JnX0mPFqsb4IAsiD23A6fEiegPGM_7X9jeqENVIDriWntNtkt2I8qihl7fwobrEEEIwZfDDA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api-release.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_3d6095d3d7024c54bdb7193b3ed48b42",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """LL07LEk5XiownDq2OTQmxraNr4Hy_RL18FqbplLOAoM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
