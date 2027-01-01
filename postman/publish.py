#!/usr/bin/env python3
"""Put leadboxer.postman_collection.json in the public Postman workspace. Needs POSTMAN_API_KEY and POSTMAN_COLLECTION_UID."""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = 'https://api.getpostman.com/collections/'
FILE = Path(__file__).with_name('leadboxer.postman_collection.json')


def call(method, body=None):
    request = urllib.request.Request(
        API + os.environ['POSTMAN_COLLECTION_UID'], method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={'X-API-Key': os.environ['POSTMAN_API_KEY'], 'Content-Type': 'application/json', 'User-Agent': 'leadboxer-examples'})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        sys.exit(f'Postman answered {e.code} to {method}: {e.read().decode(errors="replace")[:500]}')


def key(item):
    """What makes a folder or a call the same one as before."""
    if 'request' not in item:
        return item['name']
    url = item['request']['url']
    return item['request']['method'], (url if isinstance(url, str) else url['raw']).split('?')[0]


def keep_ids(new, old):
    """Give known items their Postman id, so that links to them keep working. Postman deletes what is left out."""
    ids = {key(i): i for i in old}
    for item in new:
        known = ids.get(key(item))
        if known:
            item['id'] = known['id']
        if 'item' in item:
            keep_ids(item['item'], known['item'] if known else [])


def calls(collection):
    return sorted(key(i) for folder in collection['item'] for i in folder['item'])


def main():
    if not os.environ.get('POSTMAN_API_KEY'):
        sys.exit('The secret POSTMAN_API_KEY is not set.')
    new = json.loads(FILE.read_text(encoding='utf-8'))
    old = call('GET')['collection']
    if len(calls(new)) < 0.8 * len(calls(old)) and '--force' not in sys.argv:
        sys.exit(f'Only {len(calls(new))} calls, Postman has {len(calls(old))}. Check the API spec. If this is right, run the job by hand.')
    keep_ids(new['item'], old['item'])
    new['info']['_postman_id'] = old['info']['_postman_id']
    call('PUT', {'collection': new})
    if calls(call('GET')['collection']) != calls(new):
        sys.exit('Postman does not have the same calls as the file after the update.')
    print(f'{len(calls(new))} calls published')


if __name__ == '__main__':
    main()
