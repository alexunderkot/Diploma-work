import os
from flask import Flask, jsonify
import json
from datetime import datetime
import logging
import sys
import redis

# JSON-логирование
class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'service': 'api',
            'message': record.getMessage(),
            'logger': record.name,
        }
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JSONFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
logger = logging.getLogger(__name__)

app = Flask(__name__)


redis_client = redis.Redis(host=os.environ.get('REDIS_HOST', 'redis-service'), port=6379, decode_responses=True)
APP_VERSION = os.environ.get('APP_VERSION', 'dev')

def read_data():
    counter = redis_client.get('counter')
    history = redis_client.lrange('history', -100, -1)
    return {
        'counter': int(counter) if counter else 0,
        'history': [json.loads(h) for h in history]
    }

def write_data(data):
    redis_client.set('counter', data['counter'])
    if data['history']:
        last = data['history'][-1]
        redis_client.rpush('history', json.dumps(last))
        redis_client.ltrim('history', -100, -1)


@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'service': 'api'})

@app.route('/version')
def version():
    return jsonify({'service': 'api', 'version': APP_VERSION})


@app.route('/ready')
def ready():
    try:
        redis_client.ping()
        return jsonify({'status': 'ready', 'service': 'api'}), 200
    except Exception as e:
        logger.error('Redis not ready', extra={'error': str(e)})
        return jsonify({'status': 'not ready', 'service': 'api'}), 503

@app.route('/counter')
def get_counter():
    data = read_data()
    return jsonify({'counter': data['counter']})


@app.route('/increment', methods=['POST'])
def increment():
    data = read_data()
    data['counter'] += 1
    data['history'].append({
        'action': 'increment',
        'timestamp': datetime.now().isoformat(),
        'value': data['counter']
    })
    if len(data['history']) > 100:
        data['history'] = data['history'][-100:]
    write_data(data)
    logger.info('Counter incremented', extra={'counter_value': data['counter']})  # <- добавили
    return jsonify({'counter': data['counter']})


@app.route('/history')
def history():
    data = read_data()
    return jsonify({'history': data['history'][-20:]})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
