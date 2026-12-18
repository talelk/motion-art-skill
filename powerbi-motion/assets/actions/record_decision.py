"""Action Engine starter: record an approved operational decision from a Power BI data function button.

Deploy as a Fabric User Data Function. It only writes a request to your own table: it never commands an operational system.
Create the table with record_decision.sql. Replace the connection alias. Give the function only INSERT and SELECT rights on that table.
"""
import datetime
import uuid

import fabric.functions as fn

udf = fn.UserDataFunctions()
MAX_HOLD = 40


@udf.connection(argName="decisions", alias="<REPLACE_WITH_CONNECTION_ALIAS>")
@udf.context(argName="caller")
@udf.function()
def record_decision(decisions: fn.FabricSqlConnection, caller: fn.UserDataFunctionContext, departure: str, holdMinutes: int, reason: str) -> str:
    departure, reason = departure.strip(), reason.strip()
    if not departure or len(departure) > 40:
        raise fn.UserThrownError("Select exactly one departure.", {"departure": departure[:40]})
    if not 0 <= holdMinutes <= MAX_HOLD:
        raise fn.UserThrownError(f"Hold must be between 0 and {MAX_HOLD} minutes.", {"holdMinutes": holdMinutes})
    if not 10 <= len(reason) <= 300:
        raise fn.UserThrownError("Give a reason of 10 to 300 characters.", {"length": len(reason)})
    # Identity comes from the platform, never from a report parameter that a reader could change.
    person = caller.executing_user.get("PreferredUsername") or caller.executing_user.get("Oid")
    if not person:
        raise fn.UserThrownError("Your identity could not be confirmed.", {})
    connection = decisions.connect()
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM dbo.HoldDecision WHERE Departure = ? AND Status = 'Requested'", departure)
        if cursor.fetchone()[0]:
            raise fn.UserThrownError("A request for this departure is already waiting for approval.", {"departure": departure})
        cursor.execute("INSERT INTO dbo.HoldDecision (Id, Departure, HoldMinutes, Reason, RequestedBy, RequestedAt, Status) VALUES (?, ?, ?, ?, ?, ?, 'Requested')",
                       (str(uuid.uuid4()), departure, holdMinutes, reason, person, datetime.datetime.now(datetime.timezone.utc)))
        connection.commit()
    finally:
        cursor.close()
        connection.close()
    return f"Request recorded: hold {departure} for {holdMinutes} min. It still needs approval."
