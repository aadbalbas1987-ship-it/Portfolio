CREATE TABLE IF NOT EXISTS runs (
 id TEXT PRIMARY KEY, periodo TEXT, status TEXT NOT NULL CHECK(status IN ('published','rejected','duplicate','missing')),
 filename TEXT NOT NULL, received_at TEXT NOT NULL, rows_count INTEGER NOT NULL,
 total_net NUMERIC(18,2), message TEXT NOT NULL, sha TEXT, checks TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sales (
 run_id TEXT NOT NULL REFERENCES runs(id), periodo TEXT NOT NULL, fecha TEXT NOT NULL,
 factura TEXT NOT NULL, sucursal TEXT NOT NULL, moneda TEXT NOT NULL,
 bruto NUMERIC(18,2) NOT NULL, descuento NUMERIC(18,2) NOT NULL, neto NUMERIC(18,2) NOT NULL,
 PRIMARY KEY(run_id,factura)
);
CREATE TABLE IF NOT EXISTS active (
 periodo TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES runs(id)
);
CREATE UNIQUE INDEX IF NOT EXISTS accepted_file ON runs(sha) WHERE status='published';
CREATE UNIQUE INDEX IF NOT EXISTS one_missing_per_period ON runs(periodo) WHERE status='missing';
CREATE OR REPLACE VIEW bi_ventas_vigentes AS
 SELECT s.periodo,s.fecha,s.factura,s.sucursal,s.moneda,s.bruto,s.descuento,s.neto
 FROM sales s JOIN active a ON a.run_id=s.run_id;
CREATE OR REPLACE VIEW bi_lotes AS
 SELECT id,periodo,status,filename,received_at,rows_count,total_net,message FROM runs;
CREATE ROLE report_reader LOGIN PASSWORD 'nexo-lab-read-only';
GRANT CONNECT ON DATABASE nexo TO report_reader;
GRANT USAGE ON SCHEMA public TO report_reader;
GRANT SELECT ON bi_ventas_vigentes, bi_lotes TO report_reader;
