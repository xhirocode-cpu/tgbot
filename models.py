from db import fetchone, fetchall, insert_and_getid, execute
from typing import Optional, List, Dict
import time

# Users
async def ensure_user(user_id: int, username: str=None, first_name: str=None, last_name: str=None):
    q = "SELECT id FROM users WHERE id=%s"
    row = await fetchone(q, (user_id,))
    if not row:
        await insert_and_getid(
            "INSERT INTO users (id, username, first_name, last_name) VALUES (%s,%s,%s,%s)",
            (user_id, username, first_name, last_name)
        )

# Managers
async def add_manager(user_id: int, username=None, first_name=None, last_name=None):
    await insert_and_getid(
        "INSERT IGNORE INTO managers (id, username, first_name, last_name) VALUES (%s,%s,%s,%s)",
        (user_id, username, first_name, last_name)
    )

async def remove_manager(user_id: int):
    await execute("DELETE FROM managers WHERE id=%s", (user_id,))

async def list_managers():
    rows = await fetchall("SELECT id, username, first_name, last_name FROM managers")
    return rows

# Tickets
async def get_active_ticket_for_user(user_id: int):
    q = "SELECT id, status, manager_group_thread_id, assigned_manager_id FROM tickets WHERE user_id=%s AND status IN ('NEW','ASSIGNED','REOPENED') ORDER BY created_at DESC LIMIT 1"
    return await fetchone(q, (user_id,))

async def create_ticket(user_id: int, subject: str=None):
    ticket_id = await insert_and_getid(
        "INSERT INTO tickets (user_id, status, subject) VALUES (%s,'NEW',%s)",
        (user_id, subject)
    )
    return ticket_id

async def add_message(ticket_id: int, from_role: str, from_user_id: int, text: str, attachments=None):
    await insert_and_getid(
        "INSERT INTO messages (ticket_id, from_role, from_user_id, text, attachments) VALUES (%s,%s,%s,%s,%s)",
        (ticket_id, from_role, from_user_id, text, attachments)
    )

async def set_ticket_thread(ticket_id: int, thread_id: int, topic_message_id: int):
    await execute("UPDATE tickets SET manager_group_thread_id=%s, manager_topic_message_id=%s WHERE id=%s", (thread_id, topic_message_id, ticket_id))

async def assign_ticket(ticket_id: int, manager_id: int):
    await execute("UPDATE tickets SET assigned_manager_id=%s, status='ASSIGNED' WHERE id=%s", (manager_id, ticket_id))

async def set_first_response(ticket_id: int):
    await execute("UPDATE tickets SET first_response_at=NOW() WHERE id=%s AND first_response_at IS NULL", (ticket_id,))

async def resolve_ticket(ticket_id: int):
    await execute("UPDATE tickets SET status='RESOLVED', closed_at=NOW() WHERE id=%s", (ticket_id,))

async def close_ticket_with_rating(ticket_id: int, rating: int, feedback_text: str=None):
    await insert_and_getid("INSERT INTO ratings (ticket_id, rating, feedback_text) VALUES (%s,%s,%s)", (ticket_id, rating, feedback_text))
    await execute("UPDATE tickets SET status='CLOSED', closed_at=NOW() WHERE id=%s", (ticket_id,))

async def reopen_ticket(ticket_id: int):
    await execute("UPDATE tickets SET status='REOPENED', closed_at=NULL WHERE id=%s", (ticket_id,))

# Admin / stats
async def ratings_stats_per_manager():
    q = """
    SELECT t.assigned_manager_id as manager_id, r.rating, COUNT(*) cnt
    FROM ratings r
    JOIN tickets t ON t.id = r.ticket_id
    WHERE t.assigned_manager_id IS NOT NULL
    GROUP BY t.assigned_manager_id, r.rating
    """
    rows = await fetchall(q)
    # transform to dict
    stats = {}
    for manager_id, rating, cnt in rows:
        stats.setdefault(manager_id, {})[rating] = cnt
    return stats

async def average_rating_per_manager():
    q = """
    SELECT t.assigned_manager_id as manager_id, AVG(r.rating) avg_rating, COUNT(*) cnt
    FROM ratings r
    JOIN tickets t ON t.id = r.ticket_id
    WHERE t.assigned_manager_id IS NOT NULL
    GROUP BY t.assigned_manager_id
    """
    return await fetchall(q)

async def tickets_count_period(from_dt, to_dt):
    q = "SELECT COUNT(*) FROM tickets WHERE created_at BETWEEN %s AND %s"
    return await fetchval(q, (from_dt, to_dt))