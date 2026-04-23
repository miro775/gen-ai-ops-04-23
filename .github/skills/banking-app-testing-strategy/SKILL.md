---
name: banking-app-testing-strategy
description: "Use when: implementing tests for the Happy Bank application. Guides developers through the complete testing workflow including test level selection, test design, data setup, tool configuration, and CI/CD integration."
applyTo: ["**/*test*.py", "**/*_test.py"]
---

# Banking App Testing Strategy Skill

## Overview
This skill documents the complete testing workflow for the Happy Bank (HB) banking application. It ensures that the system's core functions—account management, money transfers, transactional history—are functional, secure, reliable, and production-ready.

## Test Levels & When to Use

### 1. **Unit Tests** — Business Logic & Validation
- **Purpose**: Test individual functions, classes, and business rules in isolation
- **Scope**: Services, validators, models
- **Examples**: `account_service.py`, `amount_validator.py`
- **Tools**: pytest
- **Speed**: Fast (~ms per test)
- **When to write**: For every business calculation, validation rule, and edge case

**Decision**: Does this test a single function or class without external dependencies (DB, API)? → Unit test.

```python
# Example: amount_validator_test.py
def test_valid_transfer_amount():
    assert validate_transfer_amount(100, min_amount=10, max_amount=10000) is True

def test_negative_amount_rejected():
    assert validate_transfer_amount(-50) is False
```

### 2. **Integration Tests** — Components + Database
- **Purpose**: Test interaction between services, repositories, and database
- **Scope**: API endpoints with database calls, repository operations, complete workflows
- **Examples**: Make a transfer and verify both accounts are updated in DB
- **Tools**: pytest + testcontainers or in-memory DB
- **Speed**: Medium (~100ms-1s per test)
- **When to write**: For any code path that touches the database or orchestrates multiple components

**Decision**: Does this test require database interaction or orchestrates multiple services? → Integration test.

```python
# Example: test_account_service.py
def test_transfer_between_accounts_updates_both_balances(db_session):
    # Setup: Create accounts
    from_account = Account(balance=1000)
    to_account = Account(balance=500)
    db_session.add_all([from_account, to_account])
    db_session.commit()
    
    # Act: Transfer money
    service = AccountService(db_session)
    service.transfer(from_account.id, to_account.id, 200)
    
    # Assert: Verify both accounts updated
    assert from_account.balance == 800
    assert to_account.balance == 700
```

### 3. **End-to-End (E2E) Tests** — Full API Workflows
- **Purpose**: Test complete user journeys through HTTP API
- **Scope**: Client creates account → deposits money → transfers to another account → views transaction history
- **Examples**: `/api/clients`, `/api/accounts`, `/api/transactions`
- **Tools**: pytest + requests or Postman/Newman
- **Speed**: Slow (~1-5s per test)
- **When to write**: For critical business workflows; fewer but broader tests

**Decision**: Can this only be tested through the API without internal DB access? → E2E test.

### 4. **Smoke Tests** — Health & Basic Sanity
- **Purpose**: Quick verification that the application is running and responsive
- **Scope**: Health check endpoint, basic CRUD operations
- **Tools**: pytest + requests
- **Speed**: Very fast (~10ms per test)
- **When to run**: After deployment, before running full test suite

### 5. **Regression Tests** — Critical Scenarios After Changes
- **Purpose**: Prevent breaking existing functionality during refactoring or feature changes
- **Scope**: Run on every commit—should include all critical user workflows
- **When to write**: Mark critical tests with `@pytest.mark.regression`

## Test Types by Risk & Business Value

| Type | What to Test | Examples |
|------|--------------|----------|
| **Functional** | CRUD operations, business logic | Create account, transfer money, list transactions |
| **API Contract** | HTTP status codes, response format, error handling | 200 OK, 400 Bad Request, 404 Not Found |
| **Data Integrity** | Atomicity, consistency, rollback on error | Partial transfer fails, both accounts unchanged |
| **Performance** | API latency, database query speed | Transfer completes in <200ms |
| **Security** | Authentication, authorization, input validation | Unauthenticated user cannot transfer, SQL injection blocked |
| **Concurrency** | Race conditions with simultaneous transfers | Two concurrent transfers don't corrupt balance |
| **Negative/Edge Cases** | Invalid inputs, boundary conditions | Transfer 0 amount, insufficient balance, non-existent account |

## Test Data & Environment Setup

### Isolation Strategy
- **Use testcontainers** or Docker for isolated database per test run
- **Alternative**: Transactional rollback (wrap each test in a transaction, rollback after)
- **Benefit**: Tests run in parallel without state interference

### Fixtures & Seed Data
Define reusable test fixtures in `conftest.py`:

```python
# conftest.py
import pytest
from app.models import Client, Account

@pytest.fixture
def sample_client(db_session):
    """Create a test client: Vilém with accounts"""
    client = Client(name="Vilém", national_id="123456789")
    db_session.add(client)
    db_session.flush()
    
    account = Account(client_id=client.id, balance=2000)
    db_session.add(account)
    db_session.commit()
    
    return client

@pytest.fixture
def db_session():
    """Provide isolated database session per test"""
    # Setup: Create in-memory DB or use testcontainers
    session = create_test_db_session()
    yield session
    session.rollback()  # Cleanup
```

### Test Data Priorities
1. **Happy path data**: Valid clients, sufficient balances, correct formats
2. **Boundary data**: Zero balance, maximum transaction amount, minimum balance
3. **Error data**: Negative amounts, non-existent accounts, invalid formats

## Tool & Infrastructure Setup

### Python Testing Stack (Used in HB App)
- **pytest**: Unit & integration test runner
- **pytest-cov**: Coverage reporting
- **pytest-xdist**: Parallel test execution
- **testcontainers**: Isolated PostgreSQL for integration tests
- **requests**: HTTP client for E2E tests

### Configuration Files
- **pyproject.toml**: pytest settings, coverage thresholds
- **pytest.ini**: Test discovery patterns
- **.github/workflows/**: CI/CD pipeline configuration

### CI/CD Integration (GitHub Actions)
```yaml
# .github/workflows/test.yml
- name: Run Unit Tests
  run: pytest app/ --cov=app --cov-report=xml -m "not integration"

- name: Run Integration Tests
  run: pytest app/ -m integration

- name: Upload Coverage
  uses: codecov/codecov-action@v3
```

## Test Design Workflow

### Step 1: Define Test Scope
- What is the feature or fix?
- Which parts of the system are affected?
- What are the acceptance criteria?

### Step 2: Identify Test Cases
For each acceptance criterion, write at least:
- **Happy path**: Valid inputs, expected behavior
- **Error path**: Invalid inputs, expected error handling
- **Edge case**: Boundary values, special conditions

**Example: Transfer Money Feature**
```
Acceptance Criteria:
  ✓ User can transfer money between their own accounts
  ✓ Insufficient balance prevents transfer
  ✓ Receiver account balance increases
  ✓ Transaction is recorded in history

Test Cases:
  1. Transfer 100 from savings to checking (happy path)
  2. Attempt transfer with 0 balance (error)
  3. Attempt transfer negative amount (error)
  4. Verify transaction appears in history (data integrity)
  5. Concurrent transfers don't cause double-spend (concurrency)
```

### Step 3: Choose Test Level
| Test Count | Breakdown |
|-----------|-----------|
| ~70% | Unit tests (fast, isolated, high coverage) |
| ~20% | Integration tests (slower, broader scope) |
| ~10% | E2E tests (slowest, user workflows only) |

**Decision matrix**:
- If testing a single function → Unit test
- If testing database + service → Integration test
- If testing full API workflow → E2E test

### Step 4: Write & Name Consistently
```python
# Pattern: test_<component>_<scenario>_<expected_outcome>
def test_transfer_service_with_sufficient_balance_debits_source_account():
    ...

def test_transfer_endpoint_returns_400_when_balance_insufficient():
    ...
```

### Step 5: Ensure Data Cleanup
- Use fixtures to set up data
- Use teardown/rollback to clean up after each test
- Verify tests are idempotent (can run multiple times with same result)

## Running & Debugging Tests

### Run All Tests
```bash
pytest app/
```

### Run by Level
```bash
pytest app/ -m "not integration"  # Unit tests only
pytest app/ -m integration         # Integration tests only
```

### Run with Coverage
```bash
pytest app/ --cov=app --cov-report=html
```

### Debug a Failing Test
```bash
pytest app/test_something.py::test_specific_case -vv -s
# -vv: verbose output
# -s: show print statements
```

## Quality Criteria & Success Metrics

### Coverage Targets
- **Business logic**: ≥80% code coverage (services, validators, models)
- **Repositories**: ≥70% code coverage (DB interactions)
- **API endpoints**: ≥75% coverage (happy path + errors)
- **Total project**: ≥75% overall

### Flakiness Tolerance
- **No flaky tests**: If a test fails intermittently, isolate and fix immediately
- **Parallel safety**: Tests must be safe to run in parallel (no shared state)
- **Timeout rules**: No test should exceed 5 seconds (flag for refactor)

### Pass Rate
- **Pre-merge**: 100% pass rate required on PR
- **Main branch**: 100% pass rate on every commit
- **Nightly runs**: E2E + performance tests; failures trigger on-call alerts

## CI/CD Integration Checklist

- [ ] Unit + lint tests run on every push
- [ ] Integration tests run before merge to main
- [ ] E2E smoke tests run after deployment
- [ ] Test results appear as PR check
- [ ] Coverage reports linked to PR
- [ ] Nightly performance tests configured
- [ ] Failed tests block merge to main
- [ ] Test reports sent to Slack/Teams for visibility

## Common Pitfalls & Fixes

| Problem | Solution |
|---------|----------|
| Tests pass locally, fail in CI | Ensure test isolation; use testcontainers in CI too |
| Tests are slow | Move DB-dependent tests to integration tier; parallelize with pytest-xdist |
| Flaky tests (intermittent failures) | Check for race conditions, time-dependent assertions, or shared state |
| Hard to debug test failures | Add descriptive assertion messages; use `-vv -s` flags |
| Tests don't catch real bugs | Increase edge case coverage; add concurrency tests |

## Test Maintenance Workflow

1. **Every PR**: Review new tests as part of code review
2. **Every Month**: Clean up obsolete test fixtures and data
3. **Quarterly**: Assess coverage gaps and risk areas
4. **After Bug**: Add regression test to prevent recurrence

## Related Customizations

- **Instructions**: [github-actions-ci-cd-best-practices.instructions.md](.github/instructions/github-actions-ci-cd-best-practices.instructions.md)
- **Strategy Doc**: [test-strategy.md](docs/test-strategy/test-strategy.md)

## Example Prompts to Try This Skill

```
/write unit tests for the account service transfer method
/add integration tests for the transaction repository
/help me debug a flaky test in the concurrent transfer scenario
/design tests for the client creation endpoint
```
