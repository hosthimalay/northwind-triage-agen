"""Minimal FastAPI wrapper. Run with: uvicorn cloudserve.api:app --reload"""
import json
import logging
import sqlite3
import uuid
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import FileResponse
from prometheus_client import CollectorRegistry, Counter, Histogram, make_asgi_app
from pydantic import BaseModel, ConfigDict

from .core import CloudServeEngine, DecisionStore, ROOT

app = FastAPI(title='CloudServe AI Support Resolution', version='0.2.0')
registry = CollectorRegistry()
tickets = Counter('cloudserve_tickets', 'Persisted ticket decisions', ('channel', 'outcome'), registry=registry)
latency = Histogram('cloudserve_response_seconds', 'Ticket processing latency in seconds', registry=registry,
                    buckets=(.001, .0025, .005, .01, .025, .05, .1, .25, .5, 1, 2, 3, 5, 10, 30))
guards = Counter('cloudserve_guardrail_activations', 'Guardrail findings', ('guardrail',), registry=registry)
confidence = Histogram('cloudserve_confidence', 'Classification confidence', ('prediction',), registry=registry,
                       buckets=(0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1))
app.mount('/metrics', make_asgi_app(registry=registry))

AUDIT_PATH = ROOT / 'storage' / 'api_decisions.sqlite3'
PAUSE_FILE = ROOT / 'storage' / 'pause-auto-drafts'
ERROR_PATH = ROOT / 'storage' / 'api_errors.jsonl'
logger = logging.getLogger('uvicorn.error')


def record_error(stage, error_type, decision_id=None):
    line = json.dumps({'timestamp': datetime.now(timezone.utc).isoformat(),
                       'stage': stage, 'error_type': error_type, 'decision_id': decision_id})
    logger.warning('%s', line)
    try:
        ERROR_PATH.parent.mkdir(parents=True, exist_ok=True)
        with ERROR_PATH.open('a', encoding='utf-8') as errors:
            errors.write(line + '\n')
    except OSError:
        logger.error('Could not write the CloudServe operational error log')


@app.exception_handler(RequestValidationError)
async def handle_invalid_request(request, error):
    if request.url.path == '/tickets':
        record_error('request', 'RequestValidationError')
    return await request_validation_exception_handler(request, error)


class TicketInput(BaseModel):
    model_config = ConfigDict(extra='allow', json_schema_extra={'example': {
        'ticket_id': 'DEMO-003', 'channel': 'chat',
        'subject': 'HTTP 429 Too Many Requests API rate limit exceeded',
        'body': 'Requests exceed rate limit, please explain quota and backoff.'
    }})
    ticket_id: str = ''
    channel: str = ''
    subject: str = ''
    body: str = ''


@lru_cache(maxsize=1)
def engine():
    return CloudServeEngine()


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/', include_in_schema=False)
def demo():
    return FileResponse(ROOT / 'cloudserve' / 'ticket-demo.html', media_type='text/html')


@app.post('/tickets', response_model=dict[str, Any])
def evaluate_ticket(ticket: TicketInput):
    try:
        result = engine().process(ticket.model_dump(), pause_auto_drafts=PAUSE_FILE.is_file)
    except (OSError, ValueError) as error:
        record_error('startup', type(error).__name__)
        raise HTTPException(503, 'Ticket service is unavailable. Try again after checking the local log.') from None
    decision_id = result['audit']['decision_id']
    try:
        store = DecisionStore(AUDIT_PATH)
        try:
            store.save(uuid.uuid4().hex, result)
        finally:
            store.close()
    except (OSError, sqlite3.Error) as error:
        record_error('audit', type(error).__name__, decision_id)
        raise HTTPException(503, 'Decision could not be saved. No draft was released.') from None
    if 'failure' in result:
        record_error(**result['failure'], decision_id=decision_id)
    tickets.labels(result['channel'], result['route']).inc()
    latency.observe(result['latency_ms'] / 1000)
    confidence.labels('intent').observe(result['intent_confidence'])
    confidence.labels('urgency').observe(result['urgency_confidence'])
    for guard in result['guardrails']:
        guards.labels(guard).inc()
    return result
