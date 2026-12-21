"""The hop classes, each traced at import: a span per public method, Class.method."""

from aethon.circuit_breaker import CircuitBreaker
from aethon.heartbeat import HeartbeatLoop
from aethon.otel import trace_all
from aethon.rabbitmq import AsyncResilientConnection, ResilientConnection
from aethon.stream_consumer import StreamConsumer
from aethon_idempotent_consumer import (
    AsyncMessageHandler,
    AsyncStreamHandler,
    MessageHandler,
    StreamHandler,
)
from aethon_rule_registry import RuleRegistry
from aethon_schema_driven_postgres import PoolManager, SchemaDrivenTable
from aethon_state_machine import StateMachineEngine
from aethon_template_pattern import AsyncTemplateMethod, TemplateMethod

TRACED = (
    StreamConsumer, CircuitBreaker, StateMachineEngine, HeartbeatLoop, RuleRegistry,
    ResilientConnection, AsyncResilientConnection, PoolManager, SchemaDrivenTable,
    StreamHandler, AsyncStreamHandler, MessageHandler, AsyncMessageHandler, TemplateMethod, AsyncTemplateMethod,
)
for _cls in TRACED:
    trace_all(_cls)
