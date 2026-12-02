from domain import assign, cox, roster

PENDING_STATES = ("queued", "waiting", "offer")


def rank_table(conn, table_code):
    table = roster.table(conn, table_code, lock=True)
    revision = table["revision"]
    pending = conn.execute(
        "SELECT * FROM casting_watches WHERE table_code=%s AND state=ANY(%s) ORDER BY id",
        (table_code, list(PENDING_STATES)),
    ).fetchall()

    data = conn.execute("SELECT * FROM arrival_examples ORDER BY reference").fetchall()
    try:
        beta, baseline, digest = cox.fit(data)
    except ValueError as error:
        for watch in pending:
            conn.execute("DELETE FROM ranked_readers WHERE watch_id=%s", (watch["id"],))
            conn.execute(
                "UPDATE casting_watches SET state='unsupported',primary_probability=NULL,"
                "rank_revision=%s,claimable_reader=NULL WHERE id=%s",
                (revision, watch["id"]),
            )
        return {"state": "unsupported", "reason": str(error), "revision": revision, "watches": len(pending)}

    # One arrival sample and one probability threshold for every pending role.
    plans = {}
    for watch in pending:
        role = roster.role(conn, table_code, watch["role_code"])
        primary = roster.reader(conn, table_code, role["primary_reader"])
        probability = 1.0 if primary["arrival_minute"] is not None else cox.arrival_probability(
            cox.relative_hazard(beta, primary), baseline, watch["elapsed"], watch["elapsed"] + watch["grace"],
        )
        plans.setdefault(watch["role_code"], []).append((watch, role, primary, probability))

    active_role = {
        row["role_code"]
        for row in conn.execute(
            "SELECT role_code FROM lines_in_use WHERE table_code=%s AND active", (table_code,)
        ).fetchall()
    }

    cache = {}

    def candidates(watch, role_code):
        if watch["id"] not in cache:
            cache[watch["id"]] = assign.candidates(conn, table_code, role_code, watch["elapsed"])
        return cache[watch["id"]]

    # For each role below the threshold, its newest watch carries the claim.
    options, scores, claim_watch = {}, {}, {}
    for role_code, rows in plans.items():
        if role_code in active_role:
            continue
        late = [row for row in rows if row[2]["arrival_minute"] is None and row[3] < assign.THRESHOLD]
        if not late:
            continue
        watch = max(late, key=lambda row: row[0]["id"])[0]
        eligible = {
            candidate["reader"]: cox.relative_hazard(beta, candidate["row"])
            for candidate in candidates(watch, role_code)
            if candidate["arrived"] and not candidate["busy"]
        }
        if eligible:
            claim_watch[role_code] = watch["id"]
            options[role_code] = set(eligible)
            for reader, risk in eligible.items():
                scores[reader] = max(scores.get(reader, 0.0), risk)

    # Fill every role at most once and every person at most once.
    chosen = assign.fill(options, scores) if options else {}

    offers = []
    for role_code, rows in plans.items():
        for watch, role, primary, probability in rows:
            is_claim = claim_watch.get(role_code) == watch["id"]
            claimable = chosen.get(role_code) if is_claim else None
            ranked = [
                (
                    watch["id"], candidate["reader"], round(cox.relative_hazard(beta, candidate["row"]), 7),
                    candidate["arrived"] and not candidate["busy"],
                    is_claim and claimable == candidate["reader"],
                )
                for candidate in candidates(watch, role_code)
            ]
            conn.execute("DELETE FROM ranked_readers WHERE watch_id=%s", (watch["id"],))
            with conn.cursor() as cursor:
                cursor.executemany(
                    "INSERT INTO ranked_readers(watch_id,reader,arrival_risk,eligible,claimable) "
                    "VALUES (%s,%s,%s,%s,%s)", ranked,
                )
            conn.execute(
                "UPDATE casting_watches SET state=%s,primary_probability=%s,model_digest=%s,"
                "rank_revision=%s,claimable_reader=%s WHERE id=%s",
                ("offer" if claimable else "waiting", probability, digest, revision, claimable, watch["id"]),
            )
            if claimable:
                offers.append({"watch_id": watch["id"], "role_code": role_code, "reader": claimable})

    return {
        "state": "planned", "method": "Cox proportional hazards / Breslow baseline",
        "revision": revision, "watches": len(pending), "roles_needing": len(options),
        "roles_filled": len(chosen), "offers": offers, "history": len(data),
        "censored": sum(not row["arrived"] for row in data), "digest": digest,
    }
