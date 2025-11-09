from prometheus_client import Counter, Histogram, Gauge, generate_latest
import time

# Request counters
requests_total = Counter(
	'cyberguard_requests_total',
	'Total number of requests',
	['endpoint', 'method']
)

# Blocked content counter
blocked_content_total = Counter(
	'cyberguard_blocked_content_total',
	'Total number of blocked content',
	['content_type', 'label']
)

# Inference time histogram
inference_time = Histogram(
	'cyberguard_inference_seconds',
	'Time spent on inference',
	['content_type'],
	buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0]
)

# Last successful moderation timestamp
last_moderation_timestamp = Gauge(
	'cyberguard_last_moderation_timestamp',
	'Timestamp of last successful moderation',
	['content_type']
)

def record_request(endpoint: str, method: str = "POST"):
	requests_total.labels(endpoint=endpoint, method=method).inc()

def record_blocked(content_type: str, label: str):
	blocked_content_total.labels(content_type=content_type, label=label).inc()

def record_inference_time(content_type: str, duration: float):
	inference_time.labels(content_type=content_type).observe(duration)

def update_last_moderation(content_type: str):
	last_moderation_timestamp.labels(content_type=content_type).set(time.time())

def get_metrics():
	return generate_latest()

