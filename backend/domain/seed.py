from domain.demo import arrivals


def seed(conn):
    conn.execute("INSERT INTO reading_tables(code,script_title) VALUES ('TABLE-ASH','树窗片段围读') "
                 "ON CONFLICT (code) DO NOTHING")
    with conn.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO reader_roster(table_code,reader,ack_minutes,remote,rehearsals,arrival_minute) "
            "VALUES ('TABLE-ASH',%s,%s,%s,%s,%s) ON CONFLICT (table_code,reader) DO NOTHING",
            [("READ-PRIM-7",24,True,2,None),("READ-FAST-5",1,False,16,2),
             ("READ-ALT-8",10,False,4,3),("READ-BUSY-4",0,False,19,1)],
        )
        cursor.executemany(
            "INSERT INTO script_roles(table_code,role_code,scene,cue_line,primary_reader) "
            "VALUES ('TABLE-ASH',%s,%s,%s,%s) ON CONFLICT (table_code,role_code) DO NOTHING",
            [("ROLE-LAMP","灯台段",47,"READ-PRIM-7"),("ROLE-NOTE","台口旁白",58,"READ-BUSY-4")],
        )
        cursor.executemany(
            "INSERT INTO understudies(table_code,role_code,reader) "
            "VALUES ('TABLE-ASH','ROLE-LAMP',%s) ON CONFLICT DO NOTHING",
            [(name,) for name in ("READ-FAST-5","READ-ALT-8","READ-BUSY-4")],
        )
        cursor.executemany(
            "INSERT INTO arrival_examples(reference,ack_minutes,remote,rehearsals,waited,arrived) "
            "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (reference) DO NOTHING",arrivals(),
        )
    conn.execute("INSERT INTO lines_in_use(table_code,role_code,reader) "
                 "VALUES ('TABLE-ASH','ROLE-NOTE','READ-BUSY-4') ON CONFLICT DO NOTHING")
