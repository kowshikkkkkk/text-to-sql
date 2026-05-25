def validate_sql(sql, intents):
    sql_upper = sql.upper()
    issues = []

    if 'COUNT' in intents and 'COUNT' not in sql_upper:
        issues.append("User asked for a count but SQL has no COUNT")

    if 'SUM' in intents and 'SUM' not in sql_upper:
        issues.append("User asked for a sum but SQL has no SUM")

    if 'AVG' in intents and 'AVG' not in sql_upper:
        issues.append("User asked for average but SQL has no AVG")

    if 'LIMIT' in intents and 'LIMIT' not in sql_upper:
        issues.append("User asked for top N but SQL has no LIMIT")

    return issues