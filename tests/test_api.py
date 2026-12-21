import json


def test_version(api_app):
    r = api_app.app.test_client().get('/version')
    assert r.status_code == 200
    data = r.get_json()
    assert data['service'] == 'api'
    assert 'version' in data


def test_health(api_app):
    r = api_app.app.test_client().get('/health')
    assert r.status_code == 200
    assert r.get_json()['status'] == 'ok'


def test_ready_ok(api_app, monkeypatch):
    monkeypatch.setattr(api_app.redis_client, 'ping', lambda: True)
    r = api_app.app.test_client().get('/ready')
    assert r.status_code == 200


def test_ready_redis_down(api_app, monkeypatch):
    def boom():
        raise ConnectionError('no redis')

    monkeypatch.setattr(api_app.redis_client, 'ping', boom)
    r = api_app.app.test_client().get('/ready')
    assert r.status_code == 503


def test_counter(api_app, monkeypatch):
    monkeypatch.setattr(api_app.redis_client, 'get', lambda k: '42')
    monkeypatch.setattr(api_app.redis_client, 'lrange', lambda *a: [])
    r = api_app.app.test_client().get('/counter')
    assert r.status_code == 200
    assert r.get_json()['counter'] == 42


def test_increment(api_app, monkeypatch):
    monkeypatch.setattr(api_app.redis_client, 'get', lambda k: '5')
    monkeypatch.setattr(api_app.redis_client, 'lrange', lambda *a: [])
    monkeypatch.setattr(api_app.redis_client, 'set', lambda k, v: None)
    monkeypatch.setattr(api_app.redis_client, 'rpush', lambda k, v: None)
    monkeypatch.setattr(api_app.redis_client, 'ltrim', lambda *a: None)
    r = api_app.app.test_client().post('/increment')
    assert r.status_code == 200
    assert r.get_json()['counter'] == 6


def test_history(api_app, monkeypatch):
    monkeypatch.setattr(api_app.redis_client, 'get', lambda k: '0')
    monkeypatch.setattr(
        api_app.redis_client,
        'lrange',
        lambda *a: [json.dumps({'action': 'increment', 'value': 1})],
    )
    r = api_app.app.test_client().get('/history')
    assert r.status_code == 200
    assert len(r.get_json()['history']) == 1