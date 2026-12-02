THRESHOLD = 0.45


def candidates(conn, table_code, role_code, elapsed):
    rows = conn.execute(
        """SELECT r.reader,r.ack_minutes,r.remote,r.rehearsals,r.arrival_minute,
                  EXISTS(SELECT 1 FROM lines_in_use l WHERE l.table_code=r.table_code
                         AND l.reader=r.reader AND l.active) AS busy
           FROM understudies u JOIN reader_roster r USING(table_code,reader)
           WHERE u.table_code=%s AND u.role_code=%s ORDER BY r.reader""",
        (table_code, role_code),
    ).fetchall()
    return [
        {
            "reader": row["reader"],
            "row": row,
            "arrived": row["arrival_minute"] is not None and row["arrival_minute"] <= elapsed,
            "busy": row["busy"],
        }
        for row in rows
    ]


def fill(options, scores):
    """Fill the most roles first, then the highest total substitute score.

    A role need is satisfied by at most one reader and a reader holds at most
    one role, which keeps line custody per person instead of picking the first
    eligible reader role by role.
    """
    from scipy.optimize import linear_sum_assignment

    needs = sorted(options)
    if not any(options.values()):
        return {}
    readers = sorted({reader for option in options.values() for reader in option})
    largest = max(scores.get(reader, 0.0) for reader in readers)
    # One more filled role beats any summed score difference across the plan.
    bonus = len(needs) * largest + 1.0
    weight = []
    for role in needs:
        weight.append([
            bonus + scores.get(reader, 0.0) if reader in options[role] else 0.0
            for reader in readers
        ])
    chosen = {}
    for row, column in zip(*linear_sum_assignment(weight, maximize=True)):
        reader = readers[column]
        if reader in options[needs[row]]:
            chosen[needs[row]] = reader
    return chosen
