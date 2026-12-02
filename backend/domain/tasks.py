from core.errors import DomainError
from domain.ranking import rank_table


def run(conn,kind,payload):
    if kind=="rank_table":
        return rank_table(conn,payload["table_code"])
    raise DomainError(400,"Unknown worker calculation")
