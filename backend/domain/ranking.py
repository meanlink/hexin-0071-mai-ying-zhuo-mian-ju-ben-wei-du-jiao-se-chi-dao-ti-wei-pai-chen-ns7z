from domain import cox, roster, watch_store


def rank(conn,item):
    start=watch_store.watch(conn,item)
    roster.table(conn,start["table_code"],lock=True)
    row=watch_store.watch(conn,item)
    if row["state"]!="queued":
        return {"state":row["state"],"processed":False}
    role=roster.role(conn,row["table_code"],row["role_code"])
    primary=roster.reader(conn,row["table_code"],role["primary_reader"])
    data=conn.execute("SELECT * FROM arrival_examples ORDER BY reference").fetchall()
    try:
        beta,baseline,digest=cox.fit(data)
    except ValueError as error:
        conn.execute("UPDATE casting_watches SET state='unsupported' WHERE id=%s",(item,))
        return {"state":"unsupported","reason":str(error)}
    probability=1.0 if primary["arrival_minute"] is not None else cox.arrival_probability(
        cox.relative_hazard(beta,primary),baseline,row["elapsed"],row["elapsed"]+row["grace"],
    )
    options=conn.execute(
        """SELECT r.*,EXISTS(SELECT 1 FROM lines_in_use l WHERE l.table_code=r.table_code AND l.reader=r.reader
                                           AND l.active) AS busy
           FROM understudies u JOIN reader_roster r USING(table_code,reader)
           WHERE u.table_code=%s AND u.role_code=%s ORDER BY r.reader""",
        (row["table_code"],row["role_code"]),
    ).fetchall()
    choices=[{"reader":r["reader"],"hazard_ratio":round(cox.relative_hazard(beta,r),7),
              "eligible":r["arrival_minute"] is not None and r["arrival_minute"]<=row["elapsed"] and not r["busy"]}
             for r in options]
    choices.sort(key=lambda r:(not r["eligible"],-r["hazard_ratio"],r["reader"]))
    state="offer" if probability<0.45 and any(r["eligible"] for r in choices) else "waiting"
    with conn.cursor() as cursor:
        cursor.executemany("INSERT INTO ranked_readers(watch_id,reader,arrival_risk,eligible) VALUES (%s,%s,%s,%s)",
                           [(item,r["reader"],r["hazard_ratio"],r["eligible"]) for r in choices])
    conn.execute("UPDATE casting_watches SET state=%s,primary_probability=%s,model_digest=%s WHERE id=%s",
                 (state,probability,digest,item))
    return {"state":state,"method":"Cox proportional hazards / Breslow baseline","primary_probability":probability,
            "recommendations":choices,"history":len(data),"censored":sum(not r["arrived"] for r in data),"digest":digest}
