from core.errors import DomainError
from domain.ranking import rank


def run(conn,kind,payload):
    if kind=="rank_late_readers":
        return rank(conn,payload["watch_id"])
    raise DomainError(400,"Unknown worker calculation")
