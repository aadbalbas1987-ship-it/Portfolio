let
    Fuente = PostgreSQL.Database(
        "localhost:55432",
        "nexo",
        [Query = "SELECT id, periodo::text AS periodo, status, filename, CAST(received_at AS timestamptz) AT TIME ZONE 'UTC' AS received_at, rows_count, total_net, message FROM public.bi_lotes"]
    ),
    Tipos = Table.TransformColumnTypes(Fuente, {
        {"id", type text}, {"periodo", type text}, {"status", type text},
        {"filename", type text}, {"received_at", type datetime}, {"rows_count", Int64.Type},
        {"total_net", Currency.Type}, {"message", type text}
    })
in
    Tipos
