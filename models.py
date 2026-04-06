from datetime import datetime
from enum import Enum
import uuid

class UserRole(Enum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"

class UserStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"

class User:
    def __init__(self, id=None, username=None, email=None, role=UserRole.VIEWER, status=UserStatus.ACTIVE, password_hash=None):
        self.id = id or str(uuid.uuid4())
        self.username = username
        self.email = email
        self.role = role.value
        self.status = status.value
        self.password_hash = password_hash
        self.created_at = datetime.utcnow()

class FinancialRecord:
    def __init__(self, id=None, amount=0, type=TransactionType.INCOME, category="", date=None, notes="", user_id=""):
        self.id = id or str(uuid.uuid4())
        self.amount = float(amount)
        self.type = type.value
        self.category = category
        self.date = date or datetime.utcnow()
        self.notes = notes
        self.user_id = user_id
        self.created_at = datetime.utcnow()