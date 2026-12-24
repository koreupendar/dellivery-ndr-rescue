CREATE TABLE tenants (
	id VARCHAR NOT NULL, 
	credential TEXT NOT NULL, 
	expires INTEGER NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE jobs (
	id VARCHAR NOT NULL, 
	kind VARCHAR NOT NULL, 
	target VARCHAR NOT NULL, 
	state VARCHAR NOT NULL, 
	due INTEGER NOT NULL, 
	tries INTEGER NOT NULL, 
	lease INTEGER NOT NULL, 
	error VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (kind, target)
);
CREATE INDEX ix_jobs_state ON jobs (state);
CREATE INDEX ix_jobs_target ON jobs (target);
CREATE INDEX ix_jobs_due ON jobs (due);
CREATE TABLE rescue_signals (
	id VARCHAR NOT NULL, 
	tenant VARCHAR NOT NULL, 
	at INTEGER NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_rescue_signals_tenant ON rescue_signals (tenant);
CREATE TABLE runtime_state (
	id VARCHAR NOT NULL, 
	value JSON NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE brands (
	id VARCHAR NOT NULL, 
	tenant VARCHAR NOT NULL, 
	name VARCHAR NOT NULL, 
	settings JSON NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (tenant, name), 
	FOREIGN KEY(tenant) REFERENCES tenants (id)
);
CREATE INDEX ix_brands_tenant ON brands (tenant);
CREATE TABLE cases (
	id VARCHAR NOT NULL, 
	tenant VARCHAR NOT NULL, 
	brand VARCHAR NOT NULL, 
	event VARCHAR NOT NULL, 
	awb VARCHAR NOT NULL, 
	reason VARCHAR NOT NULL, 
	city VARCHAR NOT NULL, 
	amount INTEGER NOT NULL, 
	mode VARCHAR NOT NULL, 
	attempt INTEGER NOT NULL, 
	failed INTEGER NOT NULL, 
	created INTEGER NOT NULL, 
	updated INTEGER NOT NULL, 
	resolved INTEGER NOT NULL, 
	state VARCHAR NOT NULL, 
	lang VARCHAR NOT NULL, 
	outcome VARCHAR NOT NULL, 
	pending TEXT NOT NULL, 
	sentiment VARCHAR NOT NULL, 
	summary VARCHAR NOT NULL, 
	stopped BOOLEAN NOT NULL, 
	responded BOOLEAN NOT NULL, 
	reminded BOOLEAN NOT NULL, 
	unclear INTEGER NOT NULL, 
	version INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (tenant, event), 
	FOREIGN KEY(tenant) REFERENCES tenants (id), 
	FOREIGN KEY(brand) REFERENCES brands (id)
);
CREATE INDEX ix_cases_awb ON cases (awb);
CREATE INDEX ix_cases_brand ON cases (brand);
CREATE INDEX ix_cases_state ON cases (state);
CREATE INDEX ix_cases_updated ON cases (updated);
CREATE INDEX ix_cases_tenant ON cases (tenant);
CREATE TABLE messages (
	id SERIAL NOT NULL, 
	case_id VARCHAR NOT NULL, 
	role VARCHAR NOT NULL, 
	body TEXT NOT NULL, 
	at INTEGER NOT NULL, 
	request VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (case_id, request), 
	FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE
);
CREATE INDEX ix_messages_case_id ON messages (case_id);
CREATE TABLE actions (
	id VARCHAR NOT NULL, 
	case_id VARCHAR NOT NULL, 
	nonce VARCHAR NOT NULL, 
	kind VARCHAR NOT NULL, 
	payload TEXT NOT NULL, 
	status VARCHAR NOT NULL, 
	at INTEGER NOT NULL, 
	evidence VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE, 
	UNIQUE (nonce)
);
CREATE INDEX ix_actions_case_id ON actions (case_id);
CREATE TABLE tickets (
	case_id VARCHAR NOT NULL, 
	owner VARCHAR NOT NULL, 
	reason VARCHAR NOT NULL, 
	active BOOLEAN NOT NULL, 
	at INTEGER NOT NULL, 
	PRIMARY KEY (case_id), 
	FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE
);
CREATE TABLE audit (
	id SERIAL NOT NULL, 
	case_id VARCHAR NOT NULL, 
	at INTEGER NOT NULL, 
	actor VARCHAR NOT NULL, 
	event VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE
);
CREATE INDEX ix_audit_case_id ON audit (case_id);
CREATE TABLE usage_records (
	id VARCHAR NOT NULL, 
	case_id VARCHAR NOT NULL, 
	provider VARCHAR NOT NULL, 
	model VARCHAR NOT NULL, 
	at INTEGER NOT NULL, 
	ms INTEGER NOT NULL, 
	tokens INTEGER NOT NULL, 
	cost FLOAT NOT NULL, 
	success BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(case_id) REFERENCES cases (id) ON DELETE CASCADE
);
CREATE INDEX ix_usage_records_case_id ON usage_records (case_id);
CREATE TABLE alembic_version(version_num VARCHAR(32) PRIMARY KEY);
INSERT INTO alembic_version VALUES ('v1');
ALTER TABLE tenants ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON tenants FROM anon, authenticated;
ALTER TABLE jobs ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON jobs FROM anon, authenticated;
ALTER TABLE rescue_signals ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON rescue_signals FROM anon, authenticated;
ALTER TABLE runtime_state ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON runtime_state FROM anon, authenticated;
ALTER TABLE brands ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON brands FROM anon, authenticated;
ALTER TABLE cases ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON cases FROM anon, authenticated;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON messages FROM anon, authenticated;
ALTER TABLE actions ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON actions FROM anon, authenticated;
ALTER TABLE tickets ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON tickets FROM anon, authenticated;
ALTER TABLE audit ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON audit FROM anon, authenticated;
ALTER TABLE usage_records ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON usage_records FROM anon, authenticated;
ALTER TABLE alembic_version ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON alembic_version FROM anon, authenticated;
GRANT SELECT ON rescue_signals TO authenticated;
CREATE POLICY staff_signals ON rescue_signals FOR SELECT TO authenticated
USING (tenant = (select auth.jwt()->'app_metadata'->>'tenant') AND (select auth.jwt()->'app_metadata'->>'role') IN ('agent','admin'));
ALTER PUBLICATION supabase_realtime ADD TABLE rescue_signals;
