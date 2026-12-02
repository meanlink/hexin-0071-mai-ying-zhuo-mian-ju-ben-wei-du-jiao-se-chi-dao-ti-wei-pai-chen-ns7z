from core.errors import DomainError
from domain import roster, schedule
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
    # Demote any old offer first so the new watch may take its place.
    plan=schedule.begin(conn,body.table_code)
    row=conn.execute("INSERT INTO casting_watches(reference,table_code,role_code,elapsed,grace,requested_by) "
                     "VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
                     (body.reference,body.table_code,body.role_code,body.elapsed,body.grace,actor)).fetchone()
    job_id=schedule.refresh(conn,body.table_code)
    return {"watch_id":row["id"],"job_id":job_id,"revision":plan["revision"]}
