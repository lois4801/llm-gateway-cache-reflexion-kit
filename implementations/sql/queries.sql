-- Reliability & SLA Audit Queries (llm-gateway-cache-reflexion-kit)
SELECT sla_status, COUNT(*) AS requests, ROUND(AVG(latency_ms), 2) AS avg_latency_ms
FROM gateway_route_telemetry
GROUP BY sla_status
ORDER BY avg_latency_ms DESC;

SELECT provider_route, MAX(latency_ms) AS peak_ms, MAX(retry_attempt) AS max_retries
FROM gateway_route_telemetry
GROUP BY provider_route
ORDER BY peak_ms DESC;

SELECT circuit_state, COUNT(*) AS transitions
FROM gateway_route_telemetry
GROUP BY circuit_state;
