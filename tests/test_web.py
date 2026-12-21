import requests


def test_version(web_app):
    r = web_app.app.test_client().get('/version')
    assert r.status_code == 200
    data = r.get_json()
    assert data['service'] == 'web'
    assert 'version' in data


def test_ready_ok(web_app, monkeypatch):
    class Resp:
        status_code = 200

    monkeypatch.setattr(web_app.requests, 'get', lambda url, timeout=None: Resp())
    r = web_app.app.test_client().get('/ready')
    assert r.status_code == 200


def test_ready_api_down(web_app, monkeypatch):
    def boom(url, timeout=None):
        raise requests.exceptions.ConnectionError('down')

    monkeypatch.setattr(web_app.requests, 'get', boom)
    r = web_app.app.test_client().get('/ready')
    assert r.status_code == 503


def test_ready_api_not_ready(web_app, monkeypatch):
    class Resp:
        status_code = 503

    monkeypatch.setattr(web_app.requests, 'get', lambda url, timeout=None: Resp())
    r = web_app.app.test_client().get('/ready')
    assert r.status_code == 503


def test_click_posts_increment(web_app, monkeypatch):
    called = {}

    def fake_post(url, timeout=None):
        called['url'] = url

        class Resp:
            status_code = 200

        return Resp()

    monkeypatch.setattr(web_app.requests, 'post', fake_post)
    r = web_app.app.test_client().post('/click')
    assert r.status_code in (301, 302)
    # именно /increment (ловит K3: /incremen)
    assert called['url'].endswith('/increment')


def test_index(web_app, monkeypatch):
    class Resp:
        def json(self):
            return {'counter': 5}

    monkeypatch.setattr(web_app.requests, 'get', lambda url, timeout=None: Resp())
    r = web_app.app.test_client().get('/')
    assert r.status_code == 200
    assert b'5' in r.data