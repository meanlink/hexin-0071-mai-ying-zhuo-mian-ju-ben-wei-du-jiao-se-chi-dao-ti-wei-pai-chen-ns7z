from core.errors import DomainError
from core.jobs import enqueue
from domain import roster
from domain.contracts import WatchIn


def open_watch(conn,body: WatchIn,actor):
    roster.table(conn,body.table_code,lock=True)
    role=roster.role(conn,body.table_code,body.role_code)
    primary=roster.reader(conn,body.table_code,role["primary_reader"])
    if primary["arrival_minute"] is not None:
        raise DomainError(409,"Primary reader already checked in")
    occupied=conn.execute("SELECT id FROM lines_in_use WHERE table_code=%s AND role_code=%s AND active",
                          (body.table_code,body.role_code)).fetchone()
    if occupied:
        raise DomainError(409,"Role already has an active reader")
    row=conn.execute("INSERT INTO casting_watches(reference,table_code,role_code,elapsed,grace,requested_by) "
                     "VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
                     (body.reference,body.table_code,body.role_code,body.elapsed,body.grace,actor)).fetchone()
    job=enqueue(conn,"rank_late_readers",{"watch_id":row["id"]})
    conn.execute("UPDATE casting_watches SET job_id=%s WHERE id=%s",(job["id"],row["id"]))
    return {"watch_id":row["id"],"job_id":job["id"]}
