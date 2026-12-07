let
    Fuente = PostgreSQL.Database(
        "localhost:55432",
        "nexo",
        [Query = "SELECT periodo::text AS periodo, CAST(fecha AS date) AS fecha, factura, sucursal, moneda, bruto, descuento, neto FROM public.bi_ventas_vigentes"]
    ),
    Tipos = Table.TransformColumnTypes(Fuente, {
        {"periodo", type text}, {"fecha", type date}, {"factura", type text},
        {"sucursal", type text}, {"moneda", type text}, {"bruto", Currency.Type},
        {"descuento", Currency.Type}, {"neto", Currency.Type}
    })
in
    Tipos
