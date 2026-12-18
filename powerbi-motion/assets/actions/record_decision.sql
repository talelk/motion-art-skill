CREATE TABLE dbo.HoldDecision (
    Id uniqueidentifier NOT NULL PRIMARY KEY,
    Departure nvarchar(40) NOT NULL,
    HoldMinutes int NOT NULL CHECK (HoldMinutes BETWEEN 0 AND 40),
    Reason nvarchar(300) NOT NULL,
    RequestedBy nvarchar(256) NOT NULL,
    RequestedAt datetime2 NOT NULL,
    Status varchar(12) NOT NULL CHECK (Status IN ('Requested', 'Approved', 'Rejected')),
    ReviewedBy nvarchar(256) NULL,
    CHECK (ReviewedBy IS NULL OR ReviewedBy <> RequestedBy)
);
-- One open request per departure, even when two people click at once.
CREATE UNIQUE INDEX OneOpenRequest ON dbo.HoldDecision (Departure) WHERE Status = 'Requested';
