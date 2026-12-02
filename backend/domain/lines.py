from core.errors import DomainError
from domain import roster, schedule, watch_store


def active(conn,table,role):
    return conn.execute("SELECT * FROM lines_in_use WHERE table_code=%s AND role_code=%s AND active",
                        (table,role)).fetchone()


def activate(conn,item,reader):
    snapshot=watch_store.watch(conn,item)
    roster.table(conn,snapshot["table_code"],lock=True)
    watch=watch_store.watch(conn,item)
    if watch["state"]=="active":
        # A timed-out claim may be retried; the retry returns the line already held.
        held=conn.execute("SELECT * FROM lines_in_use WHERE watch_id=%s AND active",(item,)).fetchone()
        if held is not None and held["reader"]==reader:
            return watch_store.detail(conn,item)
        raise DomainError(409,"Only one reading substitute can be activated for this offer")
    if watch["state"]!="offer":
        raise DomainError(409,"Only one reading substitute can be activated for this offer")
    table=roster.table(conn,watch["table_code"])
    if watch["rank_revision"]!=table["revision"]:
        raise DomainError(409,"This offer was superseded by a newer arrival or lineup")
    if watch["claimable_reader"]!=reader:
        raise DomainError(409,"Use the substitute this table's current lineup assigns to the role")
    role=roster.role(conn,watch["table_code"],watch["role_code"])
    primary=roster.reader(conn,watch["table_code"],role["primary_reader"])
    if primary["arrival_minute"] is not None or active(conn,watch["table_code"],watch["role_code"]):
        raise DomainError(409,"Primary reader or another active reading assignment takes precedence")
    busy=conn.execute("SELECT 1 FROM lines_in_use WHERE table_code=%s AND reader=%s AND active",
                      (watch["table_code"],reader)).fetchone()
    if busy:
        raise DomainError(409,"That reader is already holding another role's lines")
    allowed=conn.execute("SELECT 1 FROM ranked_readers WHERE watch_id=%s AND reader=%s AND eligible",
                         (item,reader)).fetchone()
    if allowed is None:
        raise DomainError(409,"Use the highest ranked available substitute without active lines")
    conn.execute("INSERT INTO lines_in_use(table_code,role_code,reader,watch_id) VALUES (%s,%s,%s,%s)",
                 (watch["table_code"],watch["role_code"],reader,item))
    conn.execute("UPDATE casting_watches SET state='active' WHERE id=%s",(item,))
    schedule.begin(conn,watch["table_code"])
    schedule.refresh(conn,watch["table_code"])
    return watch_store.detail(conn,item)
