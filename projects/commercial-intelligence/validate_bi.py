"""Optional developer check: validate PBIR JSON against official Microsoft schemas.
Requires jsonschema. This checker downloads schemas; the actual ETL is offline.
It does not replace opening the project in Power BI Desktop.
"""
import json
from functools import lru_cache
from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path
from jsonschema import Draft7Validator
from referencing import Registry, Resource

@lru_cache(maxsize=None)
def schema(uri):
    if not uri.startswith('https://developer.microsoft.com/json-schemas/'):
        raise ValueError('Only official Microsoft schema URLs are accepted')
    try:
        with urlopen(uri, timeout=30) as r:
            return json.load(r)
    except HTTPError as e:
        # Some official schema refs use a dot while the hosted resource uses a dash.
        if e.code != 404 or 'schema.embedded.json' not in uri:
            raise
        with urlopen(uri.replace('schema.embedded.json','schema-embedded.json'), timeout=30) as r:
            return json.load(r)

if __name__=='__main__':
    root=Path(__file__).parent/'powerbi'
    checked=0
    for p in sorted(root.rglob('*.json')):
        data=json.loads(p.read_text(encoding='utf-8'))
        if '$schema' not in data: continue
        s=schema(data['$schema'])
        registry=Registry(retrieve=lambda uri:Resource.from_contents(schema(uri)))
        errors=list(Draft7Validator(s,registry=registry).iter_errors(data))
        if errors:
            raise ValueError(str(p.relative_to(root))+': '+ '; '.join(e.message for e in errors[:3]))
        checked+=1
    print(json.dumps({'pbir_files_validated':checked,'validation_scope':'JSON schemas only; see VALIDATION.md for Desktop acceptance'}))
