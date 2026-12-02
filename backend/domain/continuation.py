from core.errors import DomainError
from domain import roster, schedule, watch_store


def handoff(conn,item,cue,actor):
    start=watch_store.watch(conn,item)
    roster.table(conn,start["table_code"],lock=True)
    watch=watch_store.watch(conn,item)
    if watch["state"]!="active":
        raise DomainError(409,"Only an active substitute can hand back a role")
    role=roster.role(conn,watch["table_code"],watch["role_code"])
    primary=roster.reader(conn,watch["table_code"],role["primary_reader"])
    if primary["arrival_minute"] is None:
        raise DomainError(409,"The primary reader has not checked in")
    if cue!=role["cue_line"]:
        raise DomainError(409,"Hand back the script only at the registered scene cue")
    previous=conn.execute("SELECT * FROM lines_in_use WHERE watch_id=%s AND active",(item,)).fetchone()
    if previous is None:
        raise DomainError(409,"Only an active substitute can hand back a role")
    conn.execute("UPDATE lines_in_use SET active=false WHERE id=%s",(previous["id"],))
    current=conn.execute("INSERT INTO lines_in_use(table_code,role_code,reader,watch_id) VALUES (%s,%s,%s,%s) "
                         "RETURNING id",(watch["table_code"],watch["role_code"],primary["reader"],item)).fetchone()
    conn.execute(
        "INSERT INTO continuation_receipts(watch_id,from_line,to_line,cue_line,recorder) VALUES (%s,%s,%s,%s,%s)",
        (item,previous["id"],current["id"],cue,actor),
    )
    conn.execute("UPDATE casting_watches SET state='ended' WHERE id=%s",(item,))
    schedule.begin(conn,watch["table_code"])
    schedule.refresh(conn,watch["table_code"])
    return watch_store.detail(conn,item)
