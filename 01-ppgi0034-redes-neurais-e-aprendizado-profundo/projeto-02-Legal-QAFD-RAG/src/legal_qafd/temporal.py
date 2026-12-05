from datetime import date


def in_interval(reference, start, end):
    date.fromisoformat(reference)
    return (not start or start <= reference) and (not end or reference < end)


def eligible(unit, query):
    ref = query['reference_date']
    window = unit['reviewed_window']
    if not in_interval(ref, window['from_inclusive'], window['to_exclusive']):
        raise ValueError('Consulta fora da janela documental revisada')
    if not unit.get('valid_from'):
        raise ValueError('Intervalo sem início revisado')
    if not in_interval(ref, unit['valid_from'], unit.get('valid_to_exclusive')):
        return False
    institution = query.get('scenario', {}).get('institution', '').casefold()
    military = any(x in institution for x in ['comando da marinha','comando do exército','comando da aeronáutica'])
    for condition in unit.get('applicability_conditions', []):
        if condition['evidence_role'] == 'governing_scope_rule':
            continue  # The scope rule itself explains the exemption.
        if military and ref >= condition['military_commands_exempt_from']:
            return False
    return True


def query_input(row):
    """Only public query fields cross the retrieval boundary; gold is not accepted."""
    return {k: row[k] for k in ['question_id','family_id','question','reference_date','scenario']}


def query_text(row):
    import json
    return (row['question']+'\nData de referência: '+row['reference_date']+
            '\nCenário: '+json.dumps(row['scenario'], ensure_ascii=False, sort_keys=True))
