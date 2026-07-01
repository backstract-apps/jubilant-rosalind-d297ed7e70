from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class FinBudgets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    month: int
    year: int
    limit_amount: float
    alerts_sent: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFinBudgets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    month: int
    year: int
    limit_amount: float
    alerts_sent: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FinCategories(BaseModel):
    name: str
    category_type: str
    icon: Optional[str]=None
    color: Optional[str]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFinCategories(BaseModel):
    name: str
    category_type: str
    icon: Optional[str]=None
    color: Optional[str]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FinTransactions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    amount: float
    transaction_type: str
    transaction_date_dt: Any
    transaction_time_tm: Optional[str]=None
    note: Optional[str]=None
    payment_method: Optional[str]=None
    receipt_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFinTransactions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    amount: float
    transaction_type: str
    transaction_date_dt: Any
    transaction_time_tm: Optional[str]=None
    note: Optional[str]=None
    payment_method: Optional[str]=None
    receipt_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FinUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    google_id: Optional[str]=None
    currency_code: Optional[str]=None
    theme_preference: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    daily_reminder_time_tm: Optional[str]=None
    last_backup_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFinUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    google_id: Optional[str]=None
    currency_code: Optional[str]=None
    theme_preference: Optional[str]=None
    notifications_enabled: Optional[Union[int, float]]=None
    daily_reminder_time_tm: Optional[str]=None
    last_backup_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostFinCategories(BaseModel):
    name: str = Field(..., max_length=100)
    category_type: str = Field(..., max_length=20)
    icon: Optional[str]=None
    color: Optional[str]=None
    is_default: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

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



class PostFinBudgets(BaseModel):
    user_id: Optional[int]=None
    category_id: Optional[int]=None
    month: int = Field(...)
    year: int = Field(...)
    limit_amount: Any = Field(...)
    alerts_sent: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFinUserProfiles(BaseModel):
    user_id: Optional[int]=None
    full_name: Optional[str]=None
    google_id: Optional[str]=None
    currency_code: Optional[str]=None
    theme_preference: Optional[str]=None
    notifications_enabled: Optional[int]=None
    daily_reminder_time_tm: Optional[str]=None
    last_backup_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFinBudgetsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    month: Union[int, float] = Field(...)
    year: Union[int, float] = Field(...)
    limit_amount: Any = Field(...)
    alerts_sent: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFinTransactions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=10)
    transaction_date_dt: str = Field(..., max_length=100)
    transaction_time_tm: Optional[str]=None
    note: Optional[str]=None
    payment_method: Optional[str]=None
    receipt_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFinTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    category_id: Optional[Union[int, float]]=None
    amount: Any = Field(...)
    transaction_type: str = Field(..., max_length=10)
    transaction_date_dt: str = Field(..., max_length=100)
    transaction_time_tm: Optional[str]=None
    note: Optional[str]=None
    payment_method: Optional[str]=None
    receipt_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutFinUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    full_name: Optional[str]=None
    google_id: Optional[str]=None
    currency_code: Optional[str]=None
    theme_preference: Optional[str]=None
    notifications_enabled: Optional[int]=None
    daily_reminder_time_tm: Optional[str]=None
    last_backup_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFinCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    category_type: str = Field(..., max_length=20)
    icon: Optional[str]=None
    color: Optional[str]=None
    is_default: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetFinCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_fin_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFinBudgetsIdQueryParams(BaseModel):
    """Query parameter validation for get_fin_budgets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFinTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_fin_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFinUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_fin_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFinBudgetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_fin_budgets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFinTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_fin_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFinUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_fin_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFinCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_fin_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
