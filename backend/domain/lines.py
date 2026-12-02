from core.errors import DomainError
from domain import roster, watch_store


def active(conn,table,role):
    return conn.execute("SELECT * FROM lines_in_use WHERE table_code=%s AND role_code=%s AND active",
                        (table,role)).fetchone()


def activate(conn,item,reader):
    snapshot=watch_store.watch(conn,item)
    roster.table(conn,snapshot["table_code"],lock=True)
    watch=watch_store.watch(conn,item)
    if watch["state"]!="offer":
        raise DomainError(409,"Only one reading substitute can be activated for this offer")
    role=roster.role(conn,watch["table_code"],watch["role_code"])
    primary=roster.reader(conn,watch["table_code"],role["primary_reader"])
    if primary["arrival_minute"] is not None or active(conn,watch["table_code"],watch["role_code"]):
        raise DomainError(409,"Primary reader or another active reading assignment takes precedence")
    choice=conn.execute(
        "SELECT r.reader FROM ranked_readers r WHERE r.watch_id=%s AND r.eligible AND NOT EXISTS "
        "(SELECT 1 FROM lines_in_use l WHERE l.table_code=%s AND l.reader=r.reader AND l.active) "
        "ORDER BY r.arrival_risk DESC,r.reader LIMIT 1",(item,watch["table_code"]),
    ).fetchone()
    if choice is None or reader!=choice["reader"]:
        raise DomainError(409,"Use the highest ranked available substitute without active lines")
    conn.execute("INSERT INTO lines_in_use(table_code,role_code,reader,watch_id) VALUES (%s,%s,%s,%s)",
                 (watch["table_code"],watch["role_code"],reader,item))
    conn.execute("UPDATE casting_watches SET state='active' WHERE id=%s",(item,))
    return watch_store.detail(conn,item)
