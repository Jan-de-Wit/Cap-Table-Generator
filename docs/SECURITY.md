# Security Baseline

- Minimize PII: store only necessary identifiers; avoid raw personal details.
- Secrets handling: use environment variables; do not commit secrets to VCS.
- Logging: structured logs without sensitive fields; hash or redact identifiers when possible.
- Files: validate uploaded file schemas and sizes; clean up temp files promptly.
- Encryption: TLS for data in transit; rely on provider disk encryption for at-rest where applicable.
- Access: plan RBAC roles (company_admin, counsel, finance_ops, investor_view) applied in API layer.
