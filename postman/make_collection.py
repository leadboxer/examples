#!/usr/bin/env python3
"""Make the Postman collection from the live API spec. Run: python3 postman/make_collection.py [spec.json]"""
import json
import re
import sys
import urllib.request
from pathlib import Path

SPEC = 'https://api.leadboxer.com/v3/api-docs'
OUT = Path(__file__).with_name('leadboxer.postman_collection.json')


def resolve(spec, schema):
    while '$ref' in schema:
        schema = spec['components']['schemas'][schema['$ref'].rsplit('/', 1)[1]]
    return schema


def sample(spec, schema, depth=0):
    """An example value for a schema, from its own examples where it has them."""
    schema = resolve(spec, schema)
    for key in ('example', 'default'):
        if key in schema:
            return schema[key]
    if schema.get('enum'):
        return schema['enum'][0]
    if schema.get('type') == 'array':
        return [sample(spec, schema.get('items', {}), depth + 1)] if depth < 6 else []
    if schema.get('properties'):
        return {k: sample(spec, v, depth + 1) for k, v in schema['properties'].items()} if depth < 6 else {}
    return {'integer': 0, 'number': 0, 'boolean': False, 'object': {}}.get(schema.get('type'), '')


def example_of(media):
    if 'example' in media:
        return media['example']
    return next((e['value'] for e in media.get('examples', {}).values() if 'value' in e), None)


def as_text(value):
    return value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False)


def request_for(spec, method, path, operation):
    parameters = operation.get('parameters', [])

    def value(p):
        v = p.get('example', sample(spec, p.get('schema', {})))
        if p['name'] in ('site', 'datasetId'):
            return '{{datasetId}}'
        return v if isinstance(v, str) else json.dumps(v)

    segments = [re.sub(r'^\{(.+)\}$', r':\1', s) for s in path.strip('/').split('/')]
    query = [{'key': p['name'], 'value': value(p), 'description': p.get('description', ''), 'disabled': not p.get('required', False)}
             for p in parameters if p['in'] == 'query']
    sent = '&'.join(f"{q['key']}={q['value']}" for q in query if not q['disabled'])
    request = {
        'method': method.upper(),
        'description': operation.get('description', ''),
        'header': [],
        'url': {
            'raw': '{{baseUrl}}/' + '/'.join(segments) + (f'?{sent}' if sent else ''),
            'host': ['{{baseUrl}}'],
            'path': segments,
            'query': query,
            'variable': [{'key': p['name'], 'value': value(p), 'description': p.get('description', '')} for p in parameters if p['in'] == 'path'],
        },
    }
    body = operation.get('requestBody', {}).get('content', {}).get('application/json')
    if body:
        example = example_of(body)
        request['header'].append({'key': 'Content-Type', 'value': 'application/json'})
        request['body'] = {'mode': 'raw', 'raw': as_text(sample(spec, body['schema']) if example is None else example),
                           'options': {'raw': {'language': 'json'}}}
    return request


def main():
    if len(sys.argv) > 1:
        spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    else:
        with urllib.request.urlopen(SPEC, timeout=30) as response:
            spec = json.load(response)

    folders = {}
    for path, operations in sorted(spec['paths'].items()):
        if not path.startswith('/v1/'):
            continue  # calls of the App itself
        for method, operation in sorted(operations.items()):
            request = request_for(spec, method, path, operation)
            answers = []
            for status, response in operation.get('responses', {}).items():
                for media in response.get('content', {}).values():
                    if status.startswith('2') and example_of(media) is not None:
                        answers.append({'name': response.get('description', 'Success'), 'originalRequest': request, 'code': int(status),
                                        '_postman_previewlanguage': 'json', 'header': [], 'body': as_text(example_of(media))})
            folder = folders.setdefault((operation.get('tags') or ['Other'])[0], [])
            folder.append({'name': operation.get('summary') or f'{method.upper()} {path}', 'request': request, 'response': answers})

    collection = {
        'info': {
            'name': 'LeadBoxer API',
            'schema': 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json',
            'description': 'Every call of the LeadBoxer API. Set the variable `apiKey` first. '
                           'Free key: https://signup.leadboxer.com/?from=examples-postman\n\n'
                           'Calls work on your real account, so creating, changing or deleting something is real.',
        },
        'auth': {'type': 'apikey', 'apikey': [{'key': 'key', 'value': 'x-api-key', 'type': 'string'},
                                              {'key': 'value', 'value': '{{apiKey}}', 'type': 'string'},
                                              {'key': 'in', 'value': 'header', 'type': 'string'}]},
        'variable': [{'key': 'baseUrl', 'value': 'https://api.leadboxer.com'}, {'key': 'apiKey', 'value': ''}, {'key': 'datasetId', 'value': ''}],
        'item': [{'name': name, 'item': items} for name, items in sorted(folders.items(), key=lambda f: (f[0] != 'Lookup API', f[0]))],
    }
    OUT.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'{sum(len(f["item"]) for f in collection["item"])} calls in {len(folders)} folders')


if __name__ == '__main__':
    main()
