"""Fixture: OTel raw setup + psycopg violations (3 rules fire)."""

from opentelemetry.sdk.trace import TracerProvider

TracerProvider()
from opentelemetry.sdk.metrics import MeterProvider

MeterProvider()
from opentelemetry.trace import set_tracer_provider

set_tracer_provider(None)
from opentelemetry.sdk.metrics import set_meter_provider

set_meter_provider(None)
import psycopg
