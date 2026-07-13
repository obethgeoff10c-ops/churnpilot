from typing import List, Dict, Any
from services.database_service import get_db_connection

class NotificationService:
    """Manages system alerts and user inbox notifications."""
    
    @staticmethod
    def send_alert(user_id: int, message: str) -> None:
        """Creates a new notification alert for a specific user (or system-wide if user_id is None)."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO notifications (message, user_id, read) VALUES (?, ?, 0)", (message, user_id))
            conn.commit()
        except Exception as e:
            print(f"Failed to send alert: {e}")
        finally:
            conn.close()

    @staticmethod
    def get_unread_alerts(user_id: int = None, limit: int = 5) -> List[Dict[str, Any]]:
        """Retrieves unread notifications."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            if user_id:
                cursor.execute("SELECT * FROM notifications WHERE (user_id = ? OR user_id IS NULL) AND read = 0 ORDER BY created_at DESC LIMIT ?", (user_id, limit))
            else:
                cursor.execute("SELECT * FROM notifications WHERE read = 0 ORDER BY created_at DESC LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Failed to get alerts: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def mark_as_read(notification_id: int) -> None:
        """Marks a specific notification as read."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE notifications SET read = 1 WHERE id = ?", (notification_id,))
            conn.commit()
        except Exception as e:
            print(f"Failed to mark alert read: {e}")
        finally:
            conn.close()
