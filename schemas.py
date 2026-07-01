from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Badges(BaseModel):
    name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadBadges(BaseModel):
    name: str
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChildBadges(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[Any]=None


class ReadChildBadges(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ChildProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    age: Optional[Union[int, float]]=None
    grade_level: Optional[str]=None
    avatar_url: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadChildProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    age: Optional[Union[int, float]]=None
    grade_level: Optional[str]=None
    avatar_url: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DailyActivityLogs(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDailyActivityLogs(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    activity_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Lessons(BaseModel):
    title: str
    subject: str
    difficulty: str
    content_blocks: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLessons(BaseModel):
    title: str
    subject: str
    difficulty: str
    content_blocks: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProgressRecords(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    lesson_id: Optional[Union[int, float]]=None
    quiz_score: Optional[Union[int, float]]=None
    stars_earned: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadProgressRecords(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    lesson_id: Optional[Union[int, float]]=None
    quiz_score: Optional[Union[int, float]]=None
    stars_earned: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Quizzes(BaseModel):
    lesson_id: Optional[Union[int, float]]=None
    questions: Optional[str]=None
    max_stars: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadQuizzes(BaseModel):
    lesson_id: Optional[Union[int, float]]=None
    questions: Optional[str]=None
    max_stars: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostChildProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    age: Optional[Union[int, float]]=None
    grade_level: Optional[str]=None
    avatar_url: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChildProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    age: Optional[Union[int, float]]=None
    grade_level: Optional[str]=None
    avatar_url: Optional[str]=None
    streak_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBadges(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon_url: Optional[str]=None
    criteria: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChildBadges(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLessons(BaseModel):
    title: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    content_blocks: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLessonsId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    subject: str = Field(..., max_length=50)
    difficulty: str = Field(..., max_length=20)
    content_blocks: Optional[str]=None
    thumbnail_url: Optional[str]=None
    is_published: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProgressRecords(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    lesson_id: Optional[Union[int, float]]=None
    quiz_score: Optional[Union[int, float]]=None
    stars_earned: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProgressRecordsId(BaseModel):
    id: str = Field(..., max_length=100)
    child_profile_id: Optional[Union[int, float]]=None
    lesson_id: Optional[Union[int, float]]=None
    quiz_score: Optional[Union[int, float]]=None
    stars_earned: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyActivityLogs(BaseModel):
    child_profile_id: Optional[Union[int, float]]=None
    activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyActivityLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    child_profile_id: Optional[Union[int, float]]=None
    activity_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostQuizzes(BaseModel):
    lesson_id: Optional[Union[int, float]]=None
    questions: Optional[str]=None
    max_stars: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChildBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    child_profile_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutQuizzesId(BaseModel):
    id: str = Field(..., max_length=100)
    lesson_id: Optional[Union[int, float]]=None
    questions: Optional[str]=None
    max_stars: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetChildProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_child_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChildBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_child_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLessonsIdQueryParams(BaseModel):
    """Query parameter validation for get_lessons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLessonsIdQueryParams(BaseModel):
    """Query parameter validation for delete_lessons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProgressRecordsIdQueryParams(BaseModel):
    """Query parameter validation for get_progress_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDailyActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChildProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_child_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for get_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChildBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_child_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProgressRecordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_progress_records_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteQuizzesIdQueryParams(BaseModel):
    """Query parameter validation for delete_quizzes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
