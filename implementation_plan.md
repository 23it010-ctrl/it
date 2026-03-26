# Implementation Plan - Fix Database Schema & Template Compatibility

The user reported a registration error due to the missing `id` column. We discovered that the database had an older schema with `_id` while the application code was using `id`. Additionally, the existing templates are tightly coupled to the `_id` naming convention (likely from a previous MongoDB implementation).

## Proposed Changes

### Database Layer
- [x] **setup_db.py**: Force-recreate the `depart` database with the correct `id` primary key for all tables.

### Application Logic (app.py)
- [ ] **Data Normalization**: Update all database fetch operations (users, news, notes, achievements) to inject an `_id` key matching the `id` value. This ensures that existing templates using `user._id` or `news._id` continue to work without modification.
- [ ] **Context Processor**: Ensure the `current_user` in `inject_globals` also includes the `_id` alias.

## Verification Plan
- [ ] **Registration**: Test student registration to verify the `id` column error is gone.
- [ ] **Admin Dashboard**: Verify that users and news items appear correctly (confirming `_id` alias works).
- [ ] **Login**: Verify that logging in correctly sets the session.
