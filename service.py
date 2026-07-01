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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzdXJham1hdXJ5YTI3MjUxQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjAwMGJhZDljYzUzMzQxZWQ5YWY2NDc3NzdhZDFmNzRkIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlN1cmFqTWF1cnlhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgzNTE4Mjk0LCAiZXhwaXJ5X3RpbWUiOiAxNzgzNTE4Mjk0fTUtgjtQPgIEv11UzOHkrnf46I9Yp9IF0Od2kmXPDAMfvsa0Sk6s82b-DSwYgcJplHH_S8AwId_Vxovd_Zx8AQE",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c185ee9ce0554a01a5ed8e0b11932cc6",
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


async def get_fin_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.FinCategories)

    fin_categories_all = query.all()
    fin_categories_all = (
        [new_data.to_dict() for new_data in fin_categories_all]
        if fin_categories_all
        else fin_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_categories_all": fin_categories_all},
    }
    return res


async def get_fin_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinCategories)
    query = query.filter(and_(models.FinCategories.id == id))

    fin_categories_one = query.first()

    fin_categories_one = (
        (
            fin_categories_one.to_dict()
            if hasattr(fin_categories_one, "to_dict")
            else vars(fin_categories_one)
        )
        if fin_categories_one
        else fin_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_categories_one": fin_categories_one},
    }
    return res


async def post_fin_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostFinCategories,
):
    name: str = raw_data.name
    category_type: str = raw_data.category_type
    icon: str = raw_data.icon
    color: str = raw_data.color
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "name": name,
        "color": color,
        "is_default": is_default,
        "category_type": category_type,
        "created_at_dt": created_at_dt,
    }
    new_fin_categories = models.FinCategories(**record_to_be_added)
    db.add(new_fin_categories)
    db.commit()
    db.refresh(new_fin_categories)
    fin_categories_inserted_record = new_fin_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_categories_inserted_record": fin_categories_inserted_record},
    }
    return res


async def get_fin_budgets(
    request: Request,
    db: Session,
):

    query = db.query(models.FinBudgets)

    fin_budgets_all = query.all()
    fin_budgets_all = (
        [new_data.to_dict() for new_data in fin_budgets_all]
        if fin_budgets_all
        else fin_budgets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_budgets_all": fin_budgets_all},
    }
    return res


async def get_fin_budgets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinBudgets)
    query = query.filter(and_(models.FinBudgets.id == id))

    fin_budgets_one = query.first()

    fin_budgets_one = (
        (
            fin_budgets_one.to_dict()
            if hasattr(fin_budgets_one, "to_dict")
            else vars(fin_budgets_one)
        )
        if fin_budgets_one
        else fin_budgets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_budgets_one": fin_budgets_one},
    }
    return res


async def get_fin_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.FinTransactions)

    fin_transactions_all = query.all()
    fin_transactions_all = (
        [new_data.to_dict() for new_data in fin_transactions_all]
        if fin_transactions_all
        else fin_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_transactions_all": fin_transactions_all},
    }
    return res


async def get_fin_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinTransactions)
    query = query.filter(and_(models.FinTransactions.id == id))

    fin_transactions_one = query.first()

    fin_transactions_one = (
        (
            fin_transactions_one.to_dict()
            if hasattr(fin_transactions_one, "to_dict")
            else vars(fin_transactions_one)
        )
        if fin_transactions_one
        else fin_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_transactions_one": fin_transactions_one},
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
            """Juc1PAx8k5B_YjL3UR1NGEgFLLN18hRncPoBU0596FI=""",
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


async def post_fin_budgets(
    request: Request,
    db: Session,
    raw_data: schemas.PostFinBudgets,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    month: Union[int, float] = raw_data.month
    year: Union[int, float] = raw_data.year
    limit_amount: float = raw_data.limit_amount
    alerts_sent: str = raw_data.alerts_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "year": year,
        "month": month,
        "user_id": user_id,
        "alerts_sent": alerts_sent,
        "category_id": category_id,
        "limit_amount": limit_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_fin_budgets = models.FinBudgets(**record_to_be_added)
    db.add(new_fin_budgets)
    db.commit()
    db.refresh(new_fin_budgets)
    fin_budgets_inserted_record = new_fin_budgets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_budgets_inserted_record": fin_budgets_inserted_record},
    }
    return res


async def get_fin_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.FinUserProfiles)

    fin_user_profiles_all = query.all()
    fin_user_profiles_all = (
        [new_data.to_dict() for new_data in fin_user_profiles_all]
        if fin_user_profiles_all
        else fin_user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_user_profiles_all": fin_user_profiles_all},
    }
    return res


async def get_fin_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinUserProfiles)
    query = query.filter(and_(models.FinUserProfiles.id == id))

    fin_user_profiles_one = query.first()

    fin_user_profiles_one = (
        (
            fin_user_profiles_one.to_dict()
            if hasattr(fin_user_profiles_one, "to_dict")
            else vars(fin_user_profiles_one)
        )
        if fin_user_profiles_one
        else fin_user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_user_profiles_one": fin_user_profiles_one},
    }
    return res


async def post_fin_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostFinUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    google_id: str = raw_data.google_id
    currency_code: str = raw_data.currency_code
    theme_preference: str = raw_data.theme_preference
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    daily_reminder_time_tm: str = convert_to_datetime(raw_data.daily_reminder_time_tm)
    last_backup_at_dt: str = convert_to_datetime(raw_data.last_backup_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "google_id": google_id,
        "created_at_dt": created_at_dt,
        "currency_code": currency_code,
        "updated_at_dt": updated_at_dt,
        "theme_preference": theme_preference,
        "last_backup_at_dt": last_backup_at_dt,
        "notifications_enabled": notifications_enabled,
        "daily_reminder_time_tm": daily_reminder_time_tm,
    }
    new_fin_user_profiles = models.FinUserProfiles(**record_to_be_added)
    db.add(new_fin_user_profiles)
    db.commit()
    db.refresh(new_fin_user_profiles)
    fin_user_profiles_inserted_record = new_fin_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "fin_user_profiles_inserted_record": fin_user_profiles_inserted_record
        },
    }
    return res


async def put_fin_budgets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFinBudgetsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    month: Union[int, float] = raw_data.month
    year: Union[int, float] = raw_data.year
    limit_amount: float = raw_data.limit_amount
    alerts_sent: str = raw_data.alerts_sent
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FinBudgets)
    query = query.filter(and_(models.FinBudgets.id == id))
    fin_budgets_edited_record = query.first()

    if fin_budgets_edited_record:
        for key, value in {
            "id": id,
            "year": year,
            "month": month,
            "user_id": user_id,
            "alerts_sent": alerts_sent,
            "category_id": category_id,
            "limit_amount": limit_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(fin_budgets_edited_record, key, value)

        db.commit()

        db.refresh(fin_budgets_edited_record)

        fin_budgets_edited_record = (
            fin_budgets_edited_record.to_dict()
            if hasattr(fin_budgets_edited_record, "to_dict")
            else vars(fin_budgets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_budgets_edited_record": fin_budgets_edited_record},
    }
    return res


async def delete_fin_budgets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinBudgets)
    query = query.filter(and_(models.FinBudgets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fin_budgets_deleted = record_to_delete.to_dict()
    else:
        fin_budgets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_budgets_deleted": fin_budgets_deleted},
    }
    return res


async def post_fin_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostFinTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    transaction_time_tm: str = convert_to_datetime(raw_data.transaction_time_tm)
    note: str = raw_data.note
    payment_method: str = raw_data.payment_method
    receipt_image_url: str = raw_data.receipt_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "note": note,
        "amount": amount,
        "user_id": user_id,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "transaction_type": transaction_type,
        "receipt_image_url": receipt_image_url,
        "transaction_date_dt": transaction_date_dt,
        "transaction_time_tm": transaction_time_tm,
    }
    new_fin_transactions = models.FinTransactions(**record_to_be_added)
    db.add(new_fin_transactions)
    db.commit()
    db.refresh(new_fin_transactions)
    fin_transactions_inserted_record = new_fin_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_transactions_inserted_record": fin_transactions_inserted_record},
    }
    return res


async def put_fin_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFinTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    amount: float = raw_data.amount
    transaction_type: str = raw_data.transaction_type
    transaction_date_dt: str = convert_to_datetime(raw_data.transaction_date_dt)
    transaction_time_tm: str = convert_to_datetime(raw_data.transaction_time_tm)
    note: str = raw_data.note
    payment_method: str = raw_data.payment_method
    receipt_image_url: str = raw_data.receipt_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FinTransactions)
    query = query.filter(and_(models.FinTransactions.id == id))
    fin_transactions_edited_record = query.first()

    if fin_transactions_edited_record:
        for key, value in {
            "id": id,
            "note": note,
            "amount": amount,
            "user_id": user_id,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "transaction_type": transaction_type,
            "receipt_image_url": receipt_image_url,
            "transaction_date_dt": transaction_date_dt,
            "transaction_time_tm": transaction_time_tm,
        }.items():
            setattr(fin_transactions_edited_record, key, value)

        db.commit()

        db.refresh(fin_transactions_edited_record)

        fin_transactions_edited_record = (
            fin_transactions_edited_record.to_dict()
            if hasattr(fin_transactions_edited_record, "to_dict")
            else vars(fin_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_transactions_edited_record": fin_transactions_edited_record},
    }
    return res


async def delete_fin_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinTransactions)
    query = query.filter(and_(models.FinTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fin_transactions_deleted = record_to_delete.to_dict()
    else:
        fin_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_transactions_deleted": fin_transactions_deleted},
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

    secret_key = """Juc1PAx8k5B_YjL3UR1NGEgFLLN18hRncPoBU0596FI="""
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


async def put_fin_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFinUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    google_id: str = raw_data.google_id
    currency_code: str = raw_data.currency_code
    theme_preference: str = raw_data.theme_preference
    notifications_enabled: Union[int, float] = raw_data.notifications_enabled
    daily_reminder_time_tm: str = convert_to_datetime(raw_data.daily_reminder_time_tm)
    last_backup_at_dt: str = convert_to_datetime(raw_data.last_backup_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.FinUserProfiles)
    query = query.filter(and_(models.FinUserProfiles.id == id))
    fin_user_profiles_edited_record = query.first()

    if fin_user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "google_id": google_id,
            "created_at_dt": created_at_dt,
            "currency_code": currency_code,
            "updated_at_dt": updated_at_dt,
            "theme_preference": theme_preference,
            "last_backup_at_dt": last_backup_at_dt,
            "notifications_enabled": notifications_enabled,
            "daily_reminder_time_tm": daily_reminder_time_tm,
        }.items():
            setattr(fin_user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(fin_user_profiles_edited_record)

        fin_user_profiles_edited_record = (
            fin_user_profiles_edited_record.to_dict()
            if hasattr(fin_user_profiles_edited_record, "to_dict")
            else vars(fin_user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_user_profiles_edited_record": fin_user_profiles_edited_record},
    }
    return res


async def delete_fin_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinUserProfiles)
    query = query.filter(and_(models.FinUserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fin_user_profiles_deleted = record_to_delete.to_dict()
    else:
        fin_user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_user_profiles_deleted": fin_user_profiles_deleted},
    }
    return res


async def put_fin_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFinCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category_type: str = raw_data.category_type
    icon: str = raw_data.icon
    color: str = raw_data.color
    is_default: Union[int, float] = raw_data.is_default
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FinCategories)
    query = query.filter(and_(models.FinCategories.id == id))
    fin_categories_edited_record = query.first()

    if fin_categories_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "color": color,
            "is_default": is_default,
            "category_type": category_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(fin_categories_edited_record, key, value)

        db.commit()

        db.refresh(fin_categories_edited_record)

        fin_categories_edited_record = (
            fin_categories_edited_record.to_dict()
            if hasattr(fin_categories_edited_record, "to_dict")
            else vars(fin_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_categories_edited_record": fin_categories_edited_record},
    }
    return res


async def delete_fin_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FinCategories)
    query = query.filter(and_(models.FinCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fin_categories_deleted = record_to_delete.to_dict()
    else:
        fin_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fin_categories_deleted": fin_categories_deleted},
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

    secret_key = """Juc1PAx8k5B_YjL3UR1NGEgFLLN18hRncPoBU0596FI="""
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
