CREATE TABLE objects(
 key TEXT PRIMARY KEY,type TEXT NOT NULL CHECK(type IN ('document','investigation','ticket')),
 title TEXT NOT NULL, body TEXT NOT NULL, revision INTEGER NOT NULL, route TEXT, facts TEXT
) STRICT;

CREATE TABLE effects(
 id TEXT PRIMARY KEY,payload TEXT NOT NULL,receipt TEXT NOT NULL
) STRICT;
