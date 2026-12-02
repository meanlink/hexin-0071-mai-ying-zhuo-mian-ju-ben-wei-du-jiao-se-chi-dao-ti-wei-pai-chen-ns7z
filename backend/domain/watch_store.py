from core.errors import DomainError


def watch(conn,item):
    row=conn.execute("SELECT * FROM casting_watches WHERE id=%s",(item,)).fetchone()
    if row is None:
        raise DomainError(404,"Cast replacement watch not found")
    return row


def detail(conn,item):
    row=watch(conn,item)
    row["ranking"]=conn.execute("SELECT reader,arrival_risk,eligible FROM ranked_readers WHERE watch_id=%s "
                               "ORDER BY eligible DESC,arrival_risk DESC,reader",(item,)).fetchall()
    row["line_uses"]=conn.execute("SELECT id,reader,active FROM lines_in_use WHERE watch_id=%s ORDER BY id",(item,)).fetchall()
    row["receipt"]=conn.execute("SELECT * FROM continuation_receipts WHERE watch_id=%s",(item,)).fetchone()
    return row
