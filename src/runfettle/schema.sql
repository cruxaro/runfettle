CREATE TABLE users(name TEXT PRIMARY KEY, role TEXT NOT NULL CHECK (role IN
 ('developer','operator','reviewer','admin')), salt BLOB NOT NULL, password BLOB NOT NULL,
 active INTEGER NOT NULL DEFAULT 1 CHECK(active IN(0,1))) STRICT;
CREATE TABLE sessions(digest TEXT PRIMARY KEY,user TEXT NOT NULL REFERENCES users(name),
 csrf TEXT NOT NULL,expires INTEGER NOT NULL) STRICT;
CREATE INDEX session_expiry ON sessions(expires);
CREATE TABLE agents (name TEXT PRIMARY KEY) STRICT;
CREATE TABLE versions(
 id INTEGER PRIMARY KEY,agent TEXT NOT NULL REFERENCES agents(name),revision INTEGER NOT NULL,
 actor TEXT NOT NULL REFERENCES users(name),created INTEGER NOT NULL,spec TEXT NOT NULL,
 config_hash TEXT NOT NULL, UNIQUE(agent,revision)
) STRICT;
CREATE TABLE evaluations(
 id INTEGER PRIMARY KEY,version INTEGER NOT NULL REFERENCES versions(id),actor TEXT NOT NULL
 REFERENCES users(name),dataset TEXT NOT NULL,model TEXT NOT NULL,passed INTEGER NOT NULL
 CHECK (passed IN(0,1)),results TEXT NOT NULL,at INTEGER NOT NULL
) STRICT;
CREATE INDEX evaluations_current ON evaluations(version, id DESC);
CREATE TABLE deployments(
 agent TEXT PRIMARY KEY REFERENCES agents(name),version INTEGER NOT NULL REFERENCES versions(id),
 model TEXT NOT NULL, evaluation INTEGER NOT NULL REFERENCES evaluations(id)
) STRICT;
CREATE TABLE deployment_history(
 id INTEGER PRIMARY KEY,agent TEXT NOT NULL REFERENCES agents(name),
 version INTEGER NOT NULL REFERENCES versions(id),previous INTEGER REFERENCES versions(id),
 evaluation INTEGER NOT NULL REFERENCES evaluations(id),actor TEXT NOT NULL REFERENCES users(name),
 decision TEXT NOT NULL CHECK (decision IN ('deploy','rollback')),note TEXT NOT NULL,at INTEGER NOT NULL
) STRICT;
CREATE TABLE runs(
 id TEXT PRIMARY KEY,version INTEGER NOT NULL REFERENCES versions(id),model TEXT NOT NULL,
 requester TEXT NOT NULL REFERENCES users(name),object_key TEXT NOT NULL,request_note TEXT NOT NULL,
 created INTEGER NOT NULL,deadline INTEGER NOT NULL,updated INTEGER NOT NULL,next_at INTEGER NOT NULL,
 status TEXT NOT NULL CHECK (status IN ('queued','running','waiting','succeeded','failed','denied',
   'cancelled','expired','uncertain')),
 phase TEXT NOT NULL CHECK (phase IN ('read','infer','write')),
 lease TEXT,lease_until INTEGER,attempts INTEGER NOT NULL DEFAULT 0,
 tool_calls INTEGER NOT NULL DEFAULT 0,token_reserve INTEGER NOT NULL DEFAULT 0,
 evidence TEXT,result TEXT,action TEXT,effect_id TEXT,summary TEXT
) STRICT;
CREATE INDEX claimable ON runs(status,next_at,lease_until,created);
CREATE TABLE decisions(
 run TEXT PRIMARY KEY REFERENCES runs(id),effect_id TEXT NOT NULL,actor TEXT NOT NULL
 REFERENCES users(name),decision TEXT NOT NULL CHECK(decision IN ('allow','deny')),
 note TEXT NOT NULL,at INTEGER NOT NULL
) STRICT;
CREATE TABLE trace (
 seq INTEGER PRIMARY KEY,run TEXT NOT NULL REFERENCES runs(id),kind TEXT NOT NULL,
 data TEXT NOT NULL,at INTEGER NOT NULL
) STRICT;
CREATE INDEX trace_by_run ON trace(run,seq);
