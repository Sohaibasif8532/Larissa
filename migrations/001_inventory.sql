CREATE TABLE IF NOT EXISTS inventory (
    home TEXT NOT NULL,
    slot TEXT NOT NULL,
    model TEXT NOT NULL,
    PRIMARY KEY (home, slot)
);
