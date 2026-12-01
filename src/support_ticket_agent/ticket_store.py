
import sqlite3

from .models import SupportTicket, ResolutionProposal


class TicketStore:
    def __init__(self, db_path="tickets.db"):
        self.db_path = str(db_path)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    ticket_id TEXT PRIMARY KEY,
                    ticket_json TEXT NOT NULL,
                    proposal_json TEXT NOT NULL
                )
            """)

    def save(
        self,
        ticket: SupportTicket,
        proposal: ResolutionProposal,
    ) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO tickets
                    (ticket_id, ticket_json, proposal_json)
                VALUES (?, ?, ?)
                """,
                (
                    ticket.id,
                    ticket.model_dump_json(),
                    proposal.model_dump_json(),
                ),
            )

    def get(self, ticket_id: str):
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                """
                SELECT ticket_json, proposal_json
                FROM tickets
                WHERE ticket_id = ?
                """,
                (ticket_id,),
            ).fetchone()

        if row is None:
            return None

        return (
            SupportTicket.model_validate_json(row[0]),
            ResolutionProposal.model_validate_json(row[1]),
        )

    def list_tickets(self):
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT ticket_json, proposal_json
                FROM tickets
                """
            ).fetchall()

        tickets = [
            (
                SupportTicket.model_validate_json(row[0]),
                ResolutionProposal.model_validate_json(row[1]),
            )
            for row in rows
        ]

        return sorted(
            tickets,
            key=lambda item: item[0].created_at,
            reverse=True,
        )
