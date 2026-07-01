from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class FinBudgets(Base):
    __tablename__ = "fin_budgets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    category_id = Column(Integer, nullable=True)
    month = Column(Integer)
    year = Column(Integer)
    limit_amount = Column(Float)
    alerts_sent = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FinCategories(Base):
    __tablename__ = "fin_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    category_type = Column(String)
    icon = Column(String, nullable=True)
    color = Column(String, nullable=True)
    is_default = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FinTransactions(Base):
    __tablename__ = "fin_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    category_id = Column(Integer, nullable=True)
    amount = Column(Float)
    transaction_type = Column(String)
    transaction_date_dt = Column(DateTime, server_default=text_sql("now()"))
    transaction_time_tm = Column(String, nullable=True)
    note = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    receipt_image_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FinUserProfiles(Base):
    __tablename__ = "fin_user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    full_name = Column(String, nullable=True)
    google_id = Column(String, nullable=True)
    currency_code = Column(String, nullable=True)
    theme_preference = Column(String, nullable=True)
    notifications_enabled = Column(Integer, nullable=True)
    daily_reminder_time_tm = Column(String, nullable=True)
    last_backup_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


