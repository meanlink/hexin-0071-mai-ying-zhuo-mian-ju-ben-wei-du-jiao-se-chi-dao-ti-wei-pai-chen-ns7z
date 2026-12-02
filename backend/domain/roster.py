from core.errors import DomainError
from domain import schedule


def table(conn,code,*,lock=False):
    sql="SELECT * FROM reading_tables WHERE code=%s"
    if lock:
        sql+=" FOR UPDATE"
    row=conn.execute(sql,(code,)).fetchone()
    if row is None:
        raise DomainError(404,"Reading table not found")
    return row


def role(conn,table_code,code):
    row=conn.execute("SELECT * FROM script_roles WHERE table_code=%s AND role_code=%s",(table_code,code)).fetchone()
    if row is None:
        raise DomainError(404,"Script role not found at this table")
    return row


def reader(conn,table_code,alias):
    row=conn.execute("SELECT * FROM reader_roster WHERE table_code=%s AND reader=%s",(table_code,alias)).fetchone()
    if row is None:
        raise DomainError(404,"Anonymous reader not on the roster")
    return row


def arrival(conn,table_code,alias,minute):
    table(conn,table_code,lock=True)
    row=reader(conn,table_code,alias)
    if row["arrival_minute"] is not None:
        raise DomainError(409,"Arrival has already been recorded for this reader")
    row=conn.execute("UPDATE reader_roster SET arrival_minute=%s WHERE table_code=%s AND reader=%s RETURNING *",
                     (minute,table_code,alias)).fetchone()
    schedule.begin(conn,table_code)
    schedule.refresh(conn,table_code)
    return row


def detail(conn,code):
    row=table(conn,code)
    row["roles"]=conn.execute("SELECT * FROM script_roles WHERE table_code=%s ORDER BY role_code",(code,)).fetchall()
    row["active_lines"]=conn.execute(
        "SELECT role_code,reader,watch_id FROM lines_in_use WHERE table_code=%s AND active ORDER BY role_code",(code,),
    ).fetchall()
    return row
