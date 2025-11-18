"""PostgreSQL LISTEN/NOTIFY support"""

from typing import Callable, Optional
import select
import threading

from .connection import PostgresORMConnection
from ...core.exceptions import DriverError


class NotificationListener:
    """Listener for PostgreSQL NOTIFY events"""
    
    def __init__(self, connection: PostgresORMConnection):
        self.connection = connection
        self._listening = False
        self._thread: Optional[threading.Thread] = None
        self._handlers: dict[str, list[Callable]] = {}
    
    def listen(self, channel: str, handler: Callable[[str, str], None]) -> None:
        """Listen to a notification channel"""
        if not self.connection.is_connected:
            self.connection.connect()
        
        raw_conn = self.connection.get_raw_connection()
        if raw_conn is None:
            raise DriverError("Connection is not active")
        
        cursor = raw_conn.cursor()
        cursor.execute(f"LISTEN {channel}")
        raw_conn.commit()
        
        if channel not in self._handlers:
            self._handlers[channel] = []
        self._handlers[channel].append(handler)
        
        if not self._listening:
            self._start_listening()
    
    def unlisten(self, channel: str) -> None:
        """Stop listening to a channel"""
        raw_conn = self.connection.get_raw_connection()
        if raw_conn is None:
            return
        
        cursor = raw_conn.cursor()
        cursor.execute(f"UNLISTEN {channel}")
        raw_conn.commit()
        
        if channel in self._handlers:
            del self._handlers[channel]
    
    def _start_listening(self) -> None:
        """Start the notification listening thread"""
        self._listening = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
    
    def _listen_loop(self) -> None:
        """Main listening loop"""
        raw_conn = self.connection.get_raw_connection()
        if raw_conn is None:
            return
        
        while self._listening:
            if select.select([raw_conn], [], [], 5) == ([], [], []):
                continue
            
            raw_conn.poll()
            while raw_conn.notifies:
                notify = raw_conn.notifies.pop(0)
                channel = notify.channel
                payload = notify.payload
                
                if channel in self._handlers:
                    for handler in self._handlers[channel]:
                        try:
                            handler(channel, payload)
                        except Exception as e:
                            print(f"Error in notification handler: {e}")
    
    def stop(self) -> None:
        """Stop listening"""
        self._listening = False
        if self._thread:
            self._thread.join(timeout=1)


def notify(connection: PostgresORMConnection, channel: str, payload: str = "") -> None:
    """Send a NOTIFY event"""
    if not connection.is_connected:
        connection.connect()
    
    raw_conn = connection.get_raw_connection()
    if raw_conn is None:
        raise DriverError("Connection is not active")
    
    cursor = raw_conn.cursor()
    cursor.execute(f"NOTIFY {channel}, '{payload}'")
    raw_conn.commit()

