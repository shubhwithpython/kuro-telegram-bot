"""Whisper database logic will be implemented here.
Secrets stay in PostgreSQL, callbacks use opaque keys, recipient IDs are checked,
and secrets expire after seven days. Recipient history remains separate.
"""
