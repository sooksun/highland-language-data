from pathlib import Path
import json
ROOT = Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT/'data'/'catalog'/f'{name}.json').read_text())
def indexed(items):
    result = {item['id']: item for item in items}
    if len(result) != len(items): raise ValueError('Duplicate ID')
    return result
def validate():
    langs=indexed(load('languages')); sources=indexed(load('sources')); models=indexed(load('models')); benchmarks=indexed(load('benchmarks'))
    for source in sources.values():
        if not source['url'].startswith('https://') or source['access'] not in ('link_only','bundled_reference'): raise ValueError('Unsafe source')
        if source['access']=='bundled_reference' and (source.get('license')!='CC-BY-4.0' or source['redistribution_rights']!='allowed'): raise ValueError('Unlicensed bundled reference')
        if not set(source['languages']) <= langs.keys(): raise ValueError('Unknown language')
    for model in models.values():
        if model['source_id'] not in sources or not set(model['languages']) <= langs.keys(): raise ValueError('Unknown model references')
    for b in benchmarks.values():
        if b['language_id'] not in langs or b['source_id'] not in sources or b['model_id'] not in models or b['local_test'] or b['scope']!='developer_reported' or b['cer_percent'] < 0: raise ValueError('Invalid benchmark')
    return {k:len(v) for k,v in [('languages',langs),('sources',sources),('models',models),('benchmarks',benchmarks)]}
if __name__=='__main__': print(json.dumps(validate()))
