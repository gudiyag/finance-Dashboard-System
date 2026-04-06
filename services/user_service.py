from database import db_manager
from models import User, UserRole, UserStatus

class UserService:
    def create_user(self, username, email, password_hash, role=UserRole.VIEWER):
        user = User(username=username, email=email, password_hash=password_hash, role=role)
        
        with db_manager.get_mysql_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (id, username, email, role, status, password_hash, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (user.id, user.username, user.email, user.role, user.status, user.password_hash, user.created_at))
            conn.commit()
        
        return user
    
    def get_user(self, user_id):
        with db_manager.get_mysql_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            result = cursor.fetchone()
            if result:
                return User(**result)
        return None
    
    def update_user_role(self, user_id, new_role):
        with db_manager.get_mysql_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET role = %s WHERE id = %s", (new_role.value, user_id))
            conn.commit()
        return True
    
    def list_users(self):
        users = []
        with db_manager.get_mysql_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users ORDER BY created_at DESC")
            for row in cursor.fetchall():
                users.append(User(**row))
        return users