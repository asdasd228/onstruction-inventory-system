# Security notes

This is an academic prototype, not a production-ready inventory management system.

- Database credentials are configured through environment variables in this export.
- Application passwords are still stored and compared in plaintext. Do not use real or reused passwords.
- Demo users are created only if corresponding DEMO_*_PASSWORD variables are supplied.
- Review authorization and SQL safety before deployment.
- Replace any original database passwords that may have been used elsewhere.
