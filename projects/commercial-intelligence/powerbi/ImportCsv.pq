let
    Folder = "CHANGE_ME",
    Source = Csv.Document(File.Contents(Folder & "/Deals.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"amount", type number}, {"stage_id", Int64.Type}}, "en-US")
in
    Typed
