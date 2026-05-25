def validate_sql(sql, intents):
    sql_upper = sql.upper()
    issues = []

    if 'COUNT' in intents and 'COUNT' not in sql_upper:
        issues.append('MISSING_COUNT')

    if 'SUM' in intents and 'SUM' not in sql_upper:
        issues.append('MISSING_SUM')

    if 'AVG' in intents and 'AVG' not in sql_upper:
        issues.append('MISSING_AVG')

    if 'LIMIT' in intents and 'LIMIT' not in sql_upper:
        issues.append('MISSING_LIMIT')

    return issues


def rule_based_fix(sql, issues):
    fixed_sql = sql.strip().rstrip(';')
    applied = []

    for issue in issues:
        if issue == 'MISSING_COUNT':
            fixed_sql = f"SELECT COUNT(*) FROM ({fixed_sql}) AS subquery"
            applied.append('MISSING_COUNT')

        elif issue == 'MISSING_LIMIT':
            fixed_sql = f"{fixed_sql} LIMIT 5"
            applied.append('MISSING_LIMIT')

    unfixed = [i for i in issues if i not in applied]
    return fixed_sql, unfixed