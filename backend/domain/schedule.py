from core.jobs import enqueue


def begin(conn,table_code):
    """Invalidate every unactivated plan for the table before a change lands.

    The caller must already hold the reading_tables row lock. Bumping the
    revision is what makes a plan computed before this change unusable, even
    while the recomputation is still queued. Offers are demoted to waiting so
    another watch for the same role can be opened, and the partial "one current
    watch" index keeps at most one row per role.
    """
    revision=conn.execute("UPDATE reading_tables SET revision=revision+1 WHERE code=%s RETURNING revision",
                          (table_code,)).fetchone()["revision"]
    pending=conn.execute("SELECT id FROM casting_watches WHERE table_code=%s "
                         "AND state IN ('queued','waiting','offer') ORDER BY id",(table_code,)).fetchall()
    watch_ids=[row["id"] for row in pending]
    if watch_ids:
        conn.execute("UPDATE casting_watches SET state='waiting',claimable_reader=NULL "
                     "WHERE state='offer' AND table_code=%s",(table_code,))
        conn.execute("UPDATE ranked_readers SET claimable=false WHERE watch_id=ANY(%s)",(watch_ids,))
    return {"revision":revision,"watch_ids":watch_ids}


def refresh(conn,table_code):
    """Queue one table-wide re-rank for the pending watches of this table."""
    pending=conn.execute("SELECT id FROM casting_watches WHERE table_code=%s "
                         "AND state IN ('queued','waiting','offer') ORDER BY id",(table_code,)).fetchall()
    if not pending:
        return None
    job=enqueue(conn,"rank_table",{"table_code":table_code})
    conn.execute("UPDATE casting_watches SET job_id=%s WHERE id=%s",(job["id"],pending[0]["id"]))
    return job["id"]
