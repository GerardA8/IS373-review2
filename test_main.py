import io
import json
import os
import subprocess
import sys
import tempfile
import urllib.error

os.environ["SCHEDULING_DB"] = tempfile.mktemp(suffix=".sqlite3")
os.environ["SCHEDULING_DISABLE_RATE_LIMIT"] = "1"
os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("OPENAI_MODEL", None)

import main
from main import app, ingest, stored
from fastapi.testclient import TestClient

client=TestClient(app)

def test_home(): assert client.get('/').status_code==200

def test_final_products_page():
    response = client.get('/final')
    assert response.status_code==200
    for text in (
        'Individual Portfolio and Career Research',
        'Scheduling Database Assistant and Technical Research',
        'REVIEW3.md',
        'REVIEW4.md',
        'Vector retrieval',
        'Graph retrieval',
    ):
        assert text in response.text

def test_import():
    ingest(); ingest(); assert len(stored())==5
    sources=client.get('/api/sources').json()
    assert len(sources)==5
    assert all({'source_title','source_type','citation','section'} <= source.keys() for source in sources)

def test_question():
    r=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'}).json()
    assert r['passages'][0]['id']=='query-01'; assert 'Extractive fallback' in r['mode']
    assert r['answer_type']=='extractive-fallback'

def test_employee_shift_question():
    r=client.post('/api/ask',json={'question':'How do I find all shifts assigned to an employee?'})
    assert r.status_code==200
    data=r.json()
    assert data['answer_type']=='extractive-fallback'
    assert data['passages']
    assert data['passages'][0]['id']=='query-02'

def test_unknown():
    r=client.post('/api/ask',json={'question':'What is my employer’s overtime policy?'}).json()
    assert not r['passages']; assert 'Insufficient' in r['answer']
    assert r['answer_type']=='no-evidence'

def test_no_public_import(): assert client.post('/api/import').status_code==404

def test_sources_are_read_only():
    for method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        assert client.request(
            method,
            '/api/sources',
            json={'id': 'unauthorized-change'},
        ).status_code==405
        assert client.request(
            method,
            '/api/import',
            json={'id': 'unauthorized-import'},
        ).status_code==404

def test_sqlite_data_persists_across_process_restarts(tmp_path):
    database = tmp_path / 'persistent.sqlite3'
    environment = os.environ.copy()
    environment['SCHEDULING_DB'] = str(database)
    environment['SCHEDULING_DISABLE_RATE_LIMIT'] = '1'
    environment.pop('OPENAI_API_KEY', None)
    first_process = subprocess.run(
        [
            sys.executable,
            '-c',
            'import json, main; print(json.dumps(sorted(row["id"] for row in main.stored())))',
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    expected_ids = json.loads(first_process.stdout.splitlines()[-1])
    assert len(expected_ids)==5
    assert len(set(expected_ids))==5

    second_process = subprocess.run(
        [
            sys.executable,
            '-c',
            (
                'import json, os, sqlite3; '
                'connection = sqlite3.connect(os.environ["SCHEDULING_DB"]); '
                'before = sorted(row[0] for row in connection.execute("SELECT id FROM chunks")); '
                'connection.close(); '
                'import main; '
                'after = sorted(row["id"] for row in main.stored()); '
                'print(json.dumps({"before": before, "after": after}))'
            ),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    result = json.loads(second_process.stdout.splitlines()[-1])
    assert result['before']==expected_ids
    assert result['after']==expected_ids

def test_rate_limit(monkeypatch):
    monkeypatch.delenv('SCHEDULING_DISABLE_RATE_LIMIT',raising=False)
    monkeypatch.setattr(main,'RATE_LIMIT_REQUESTS',1)
    with main.rate_limit_lock:
        main.rate_limit_calls.clear()
    first=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'})
    second=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'})
    assert first.status_code==200
    assert second.status_code==429
    assert 'Rate limit exceeded' in second.json()['detail']
    os.environ['SCHEDULING_DISABLE_RATE_LIMIT']='1'
    monkeypatch.setattr(main,'RATE_LIMIT_REQUESTS',10)
    with main.rate_limit_lock:
        main.rate_limit_calls.clear()

def test_health():
    r=client.get('/api/health')
    assert r.status_code==200
    assert r.json()=={'status':'ok'}

def test_source_citation_metadata():
    sources=client.get('/api/sources').json()
    query_source=next(source for source in sources if source['id']=='query-01')
    assert query_source['source_title']=='Fictional Employee Scheduling Schema Reference'
    assert query_source['citation']=='Scheduling schema, Shift worker query'

def test_ai_generated_answer(monkeypatch):
    os.environ['OPENAI_API_KEY']='test-key'

    class Response(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, exc_type, exc, tb): return False

    def fake_urlopen(request,timeout):
        assert 'Authorization' in request.headers
        assert timeout==30
        payload=b'{"choices":[{"message":{"content":"Use the employee and assignments join (query-01)."}}]}'
        return Response(payload)

    monkeypatch.setattr(main.urllib.request,'urlopen',fake_urlopen)
    r=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'})
    assert r.status_code==200
    data=r.json()
    assert data['answer_type']=='ai-generated'
    assert data['mode']=='AI-generated answer'
    assert data['passages'][0]['id']=='query-01'
    os.environ.pop('OPENAI_API_KEY',None)

def test_ai_provider_http_error(monkeypatch):
    os.environ['OPENAI_API_KEY']='test-key'

    def fake_urlopen(request,timeout):
        body=io.BytesIO(b'{"error":{"message":"Provider unavailable"}}')
        raise urllib.error.HTTPError(request.full_url,503,'Unavailable',{},body)

    monkeypatch.setattr(main.urllib.request,'urlopen',fake_urlopen)
    r=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'})
    assert r.status_code==502
    assert 'no generated answer' in r.json()['detail']
    os.environ.pop('OPENAI_API_KEY',None)

def test_ai_provider_unreachable(monkeypatch):
    os.environ['OPENAI_API_KEY']='test-key'

    def fake_urlopen(request,timeout):
        raise urllib.error.URLError('network unavailable')

    monkeypatch.setattr(main.urllib.request,'urlopen',fake_urlopen)
    r=client.post('/api/ask',json={'question':'How do I find who is working a particular shift?'})
    assert r.status_code==502
    assert 'provider was unavailable' in r.json()['detail']
    os.environ.pop('OPENAI_API_KEY',None)
