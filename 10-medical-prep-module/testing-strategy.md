# Medical Test Preparation Platform - Testing Strategy

**Version:** 1.0  
**Last Updated:** January 2025  
**Coverage Target:** >80% code coverage

---

## Table of Contents

1. [Testing Overview](#testing-overview)
2. [Unit Testing](#unit-testing)
3. [Integration Testing](#integration-testing)
4. [End-to-End Testing](#end-to-end-testing)
5. [AI/LLM Testing](#aillm-testing)
6. [Performance Testing](#performance-testing)
7. [Test Tools and Setup](#test-tools-and-setup)
8. [Test Data Management](#test-data-management)
9. [CI/CD Integration](#cicd-integration)

---

## Testing Overview

### Testing Philosophy

- **Test-Driven Development (TDD)**: Write tests before implementation for critical features
- **Comprehensive Coverage**: Aim for >80% code coverage
- **Fast Feedback**: Unit tests should run in <5 seconds
- **Reliable**: Tests should be deterministic and not flaky
- **Maintainable**: Tests should be easy to understand and modify

### Testing Pyramid

```
                    /\
                   /  \
                  /E2E \        Few, slow, expensive
                 /______\
                /        \
               /Integration\   Some, medium speed, moderate cost
              /____________\
             /              \
            /   Unit Tests    \  Many, fast, cheap
           /__________________\
```

### Test Categories

1. **Unit Tests** (70% of tests)
   - Test individual functions/components in isolation
   - Fast execution (<100ms per test)
   - No external dependencies

2. **Integration Tests** (20% of tests)
   - Test interactions between components
   - Include database interactions
   - Test API endpoints end-to-end

3. **End-to-End Tests** (10% of tests)
   - Test complete user flows
   - Include UI interactions
   - Test real integrations

---

## Unit Testing

### Backend Unit Tests

#### Test Structure

```python
# server/tests/unit/services/test_grading_service.py
import pytest
from app.services.medical_prep.grading_service import GradingService
from app.schemas.medical_prep.response_schemas import UserResponse

class TestGradingService:
    @pytest.fixture
    def grading_service(self):
        return GradingService()
    
    @pytest.fixture
    def sample_response(self):
        return UserResponse(
            diagnosis="Acute MI",
            reasoning="Chest pain with elevated troponins",
            treatmentPlan=["Aspirin", "Nitroglycerin"],
            confidence=8
        )
    
    def test_calculate_diagnostic_accuracy(self, grading_service, sample_response):
        """Test diagnostic accuracy calculation"""
        score = grading_service._calculate_diagnostic_accuracy(
            sample_response,
            expected_diagnosis="Acute MI"
        )
        assert 0 <= score <= 100
        assert score > 80  # Should be high for correct diagnosis
    
    def test_extract_response_components(self, grading_service, sample_response):
        """Test response component extraction"""
        components = grading_service._extract_components(sample_response)
        assert components["diagnosis"] == "Acute MI"
        assert len(components["treatment_plan"]) == 2
```

#### What to Unit Test

**Services Layer:**
- [ ] Business logic functions
- [ ] Data transformation functions
- [ ] Calculation algorithms (scoring, ranking)
- [ ] Validation logic
- [ ] Error handling

**Utils:**
- [ ] Helper functions
- [ ] Validators
- [ ] Formatters
- [ ] Security utilities (password hashing, JWT)

**Models:**
- [ ] Model validation
- [ ] Model methods
- [ ] Relationships

#### Example Unit Tests

**Test: Scoring Algorithm**
```python
# server/tests/unit/services/test_scoring.py
def test_weighted_score_calculation():
    component_scores = {
        "diagnostic_accuracy": 90,
        "treatment_appropriateness": 85,
        "clinical_reasoning": 80,
        "completeness": 75,
        "safety": 95
    }
    weights = {
        "diagnostic_accuracy": 0.30,
        "treatment_appropriateness": 0.25,
        "clinical_reasoning": 0.20,
        "completeness": 0.15,
        "safety": 0.10
    }
    
    result = calculate_weighted_score(component_scores, weights)
    expected = (90 * 0.30) + (85 * 0.25) + (80 * 0.20) + (75 * 0.15) + (95 * 0.10)
    assert result == expected
```

**Test: Security Utilities**
```python
# server/tests/unit/utils/test_security.py
def test_password_hashing():
    password = "test_password_123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) == True
    assert verify_password("wrong_password", hashed) == False

def test_jwt_token_generation():
    user_id = "123"
    token = create_access_token({"sub": user_id})
    decoded = verify_token(token)
    assert decoded["sub"] == user_id
```

**Test: Validators**
```python
# server/tests/unit/utils/test_validators.py
def test_validate_email():
    assert validate_email("user@example.com") == True
    assert validate_email("invalid-email") == False
    assert validate_email("") == False

def test_validate_response():
    response = {
        "diagnosis": "Acute MI",
        "reasoning": "Chest pain",
        "treatmentPlan": ["Aspirin"]
    }
    assert validate_response(response) == True
    
    invalid_response = {"diagnosis": ""}
    assert validate_response(invalid_response) == False
```

### Frontend Unit Tests

#### Test Structure (React Testing Library)

```typescript
// client/tests/components/TestCard.test.tsx
import { render, screen } from '@testing-library/react';
import { TestCard } from '@/components/medical-prep/TestCard';
import { MedicalTest } from '@/types/medical-prep';

describe('TestCard', () => {
  const mockTest: MedicalTest = {
    id: '1',
    title: 'Emergency Medicine Test',
    category: 'Emergency Medicine',
    difficulty: 'Intermediate',
    timeLimit: 60,
    scenariosCount: 5,
    passingScore: 70,
    maxAttempts: 3,
    tags: ['trauma', 'cardiac']
  };

  it('renders test information correctly', () => {
    render(<TestCard test={mockTest} />);
    
    expect(screen.getByText('Emergency Medicine Test')).toBeInTheDocument();
    expect(screen.getByText('Intermediate')).toBeInTheDocument();
    expect(screen.getByText('5 scenarios')).toBeInTheDocument();
  });

  it('displays user progress when available', () => {
    const testWithProgress = {
      ...mockTest,
      userProgress: {
        attemptsUsed: 1,
        bestScore: 85,
        lastAttempted: new Date()
      }
    };
    
    render(<TestCard test={testWithProgress} />);
    expect(screen.getByText('Best Score: 85%')).toBeInTheDocument();
  });

  it('handles click event', () => {
    const onSelect = jest.fn();
    render(<TestCard test={mockTest} onSelect={onSelect} />);
    
    screen.getByRole('button').click();
    expect(onSelect).toHaveBeenCalledWith(mockTest.id);
  });
});
```

#### What to Unit Test (Frontend)

**Components:**
- [ ] Component rendering
- [ ] Props handling
- [ ] User interactions (clicks, input)
- [ ] Conditional rendering
- [ ] Error states
- [ ] Loading states

**Hooks:**
- [ ] Custom hook logic
- [ ] State management
- [ ] Side effects

**Utils:**
- [ ] Formatters
- [ ] Validators
- [ ] Helper functions

**Stores (Zustand):**
- [ ] State updates
- [ ] Actions
- [ ] Selectors

#### Example Unit Tests (Frontend)

**Test: Zustand Store**
```typescript
// client/tests/store/authStore.test.ts
import { useAuthStore } from '@/store/authStore';

describe('AuthStore', () => {
  beforeEach(() => {
    useAuthStore.getState().logout();
  });

  it('initializes with null user', () => {
    const state = useAuthStore.getState();
    expect(state.user).toBeNull();
    expect(state.isAuthenticated).toBe(false);
  });

  it('sets auth correctly', () => {
    const user = { id: '1', email: 'test@example.com' };
    const token = 'test-token';
    
    useAuthStore.getState().setAuth(token, user);
    
    const state = useAuthStore.getState();
    expect(state.user).toEqual(user);
    expect(state.token).toBe(token);
    expect(state.isAuthenticated).toBe(true);
  });

  it('clears auth on logout', () => {
    useAuthStore.getState().setAuth('token', { id: '1', email: 'test@example.com' });
    useAuthStore.getState().logout();
    
    const state = useAuthStore.getState();
    expect(state.user).toBeNull();
    expect(state.isAuthenticated).toBe(false);
  });
});
```

**Test: API Utils**
```typescript
// client/tests/lib/api/client.test.ts
import apiClient from '@/lib/api/client';

describe('API Client', () => {
  it('sets base URL correctly', () => {
    expect(apiClient.defaults.baseURL).toBe(process.env.NEXT_PUBLIC_API_URL);
  });

  it('includes auth token in requests', async () => {
    const token = 'test-token';
    // Mock auth store
    jest.spyOn(require('@/store/authStore'), 'getAuthToken').mockReturnValue(token);
    
    // Create request
    const config = await apiClient.interceptors.request.handlers[0].fulfilled({});
    
    expect(config.headers.Authorization).toBe(`Bearer ${token}`);
  });
});
```

---

## Integration Testing

### Backend Integration Tests

#### Test Structure

```python
# server/tests/integration/test_test_management.py
import pytest
from httpx import AsyncClient
from app.main import app
from app.models.user import User
from app.core.database import get_database

@pytest.fixture
async def test_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture
async def authenticated_user(test_client):
    # Create test user
    user_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    response = await test_client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201
    
    # Login
    login_response = await test_client.post("/api/v1/auth/login", json=user_data)
    token = login_response.json()["access_token"]
    
    return {"token": token, "user_id": response.json()["id"]}

@pytest.mark.asyncio
async def test_get_tests_endpoint(test_client, authenticated_user):
    """Test GET /api/v1/medical-prep/tests"""
    headers = {"Authorization": f"Bearer {authenticated_user['token']}"}
    response = await test_client.get("/api/v1/medical-prep/tests", headers=headers)
    
    assert response.status_code == 200
    assert "tests" in response.json()
    assert isinstance(response.json()["tests"], list)

@pytest.mark.asyncio
async def test_start_test_session(test_client, authenticated_user):
    """Test starting a test session"""
    # First, create a test
    test_id = await create_test_fixture()
    
    headers = {"Authorization": f"Bearer {authenticated_user['token']}"}
    response = await test_client.post(
        f"/api/v1/medical-prep/tests/{test_id}/start",
        headers=headers
    )
    
    assert response.status_code == 200
    assert "testSessionId" in response.json()
    assert "test" in response.json()
```

#### What to Integration Test

**API Endpoints:**
- [ ] Authentication endpoints (register, login)
- [ ] Test management endpoints
- [ ] Response submission endpoints
- [ ] Grading status endpoints
- [ ] Ranking endpoints
- [ ] Error handling and status codes

**Database Operations:**
- [ ] CRUD operations
- [ ] Complex queries
- [ ] Relationships
- [ ] Indexes

**Service Integration:**
- [ ] Service to database integration
- [ ] Service to service integration
- [ ] External API integration (LLM)

#### Example Integration Tests

**Test: Complete User Flow**
```python
@pytest.mark.asyncio
async def test_complete_test_taking_flow(test_client, authenticated_user):
    """Test complete flow: start test → submit response → get results"""
    # 1. Get available tests
    headers = {"Authorization": f"Bearer {authenticated_user['token']}"}
    tests_response = await test_client.get(
        "/api/v1/medical-prep/tests",
        headers=headers
    )
    test_id = tests_response.json()["tests"][0]["id"]
    
    # 2. Start test session
    start_response = await test_client.post(
        f"/api/v1/medical-prep/tests/{test_id}/start",
        headers=headers
    )
    session_id = start_response.json()["testSessionId"]
    scenario_id = start_response.json()["test"]["scenarios"][0]["id"]
    
    # 3. Submit response
    response_data = {
        "testSessionId": session_id,
        "scenarioId": scenario_id,
        "response": {
            "diagnosis": "Acute MI",
            "reasoning": "Test reasoning",
            "treatmentPlan": ["Aspirin"],
            "confidence": 8
        },
        "timeSpent": 300
    }
    submit_response = await test_client.post(
        "/api/v1/medical-prep/responses",
        json=response_data,
        headers=headers
    )
    assert submit_response.status_code == 201
    response_id = submit_response.json()["responseId"]
    
    # 4. Poll for results (wait for grading)
    import asyncio
    for _ in range(10):  # Max 10 attempts
        await asyncio.sleep(1)
        results_response = await test_client.get(
            f"/api/v1/medical-prep/responses/{response_id}/results",
            headers=headers
        )
        if results_response.status_code == 200:
            break
    
    # 5. Verify results
    results = results_response.json()
    assert "gradingResult" in results
    assert "overallScore" in results["gradingResult"]
    assert 0 <= results["gradingResult"]["overallScore"] <= 100
```

**Test: Database Transactions**
```python
@pytest.mark.asyncio
async def test_user_response_persistence():
    """Test that user responses are saved correctly"""
    db = get_database()
    
    # Create test data
    response_data = {
        "user_id": "test_user_id",
        "test_id": "test_id",
        "scenario_id": "scenario_id",
        "response": {"diagnosis": "Test"},
        "time_spent": 300
    }
    
    # Insert
    result = await db.user_responses.insert_one(response_data)
    assert result.inserted_id
    
    # Retrieve
    saved_response = await db.user_responses.find_one({"_id": result.inserted_id})
    assert saved_response["response"]["diagnosis"] == "Test"
    assert saved_response["time_spent"] == 300
    
    # Cleanup
    await db.user_responses.delete_one({"_id": result.inserted_id})
```

### Frontend Integration Tests

**Test: API Integration**
```typescript
// client/tests/integration/api.test.ts
import { render, screen, waitFor } from '@testing-library/react';
import { TestSelectionPage } from '@/app/medical-prep/page';
import { server } from '@/tests/mocks/server';
import { rest } from 'msw';

describe('Test Selection Integration', () => {
  it('loads and displays tests from API', async () => {
    server.use(
      rest.get('/api/v1/medical-prep/tests', (req, res, ctx) => {
        return res(ctx.json({
          tests: [
            {
              id: '1',
              title: 'Test 1',
              category: 'Emergency Medicine',
              difficulty: 'Intermediate'
            }
          ]
        }));
      })
    );

    render(<TestSelectionPage />);

    await waitFor(() => {
      expect(screen.getByText('Test 1')).toBeInTheDocument();
    });
  });
});
```

---

## End-to-End Testing

### Playwright Setup

```typescript
// client/tests/e2e/test-taking.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Test Taking Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Login
    await page.goto('/login');
    await page.fill('[name="email"]', 'test@example.com');
    await page.fill('[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await page.waitForURL('/medical-prep');
  });

  test('user can take a test and view results', async ({ page }) => {
    // 1. Select test
    await page.click('[data-testid="test-card"]:first-child');
    await page.waitForURL(/\/medical-prep\/tests\/.*/);

    // 2. Start test
    await page.click('button:has-text("Start Test")');

    // 3. Fill response
    await page.fill('[name="diagnosis"]', 'Acute MI');
    await page.fill('[name="reasoning"]', 'Chest pain with elevated troponins');
    await page.click('button[data-testid="add-treatment"]');
    await page.fill('[name="treatment-0"]', 'Aspirin 325mg');

    // 4. Submit
    await page.click('button:has-text("Submit Response")');

    // 5. Wait for grading and view results
    await page.waitForSelector('[data-testid="grading-results"]', { timeout: 10000 });
    
    const score = await page.textContent('[data-testid="overall-score"]');
    expect(score).toMatch(/\d+/);
  });
});
```

---

## AI/LLM Testing

### LLM Mocking for Tests

```python
# server/tests/mocks/llm_mock.py
from unittest.mock import AsyncMock, MagicMock

class MockLLMClient:
    def __init__(self):
        self.completion = AsyncMock()
    
    async def grade_response(self, scenario, response):
        """Mock grading that returns consistent results"""
        return {
            "overall_score": 85.0,
            "component_scores": {
                "diagnostic_accuracy": 90,
                "treatment_appropriateness": 85,
                "clinical_reasoning": 80,
                "completeness": 75,
                "safety": 95
            },
            "detailed_feedback": {
                "strengths": ["Correct diagnosis", "Good treatment plan"],
                "weaknesses": ["Could improve reasoning"],
                "suggestions": ["Consider additional tests"],
                "critical_errors": []
            }
        }

@pytest.fixture
def mock_llm_client(monkeypatch):
    mock = MockLLMClient()
    monkeypatch.setattr("app.ai.llm_client.LLMClient", lambda: mock)
    return mock

# Usage in tests
@pytest.mark.asyncio
async def test_grading_service_with_mock_llm(mock_llm_client):
    service = GradingService()
    result = await service.grade_response(scenario, response)
    
    assert result.overall_score == 85.0
    assert len(result.detailed_feedback["strengths"]) == 2
```

### LLM Consistency Testing

```python
# server/tests/integration/test_llm_consistency.py
@pytest.mark.asyncio
async def test_grading_consistency():
    """Test that same response gets similar scores across multiple gradings"""
    scenario = create_test_scenario()
    response = create_test_response()
    
    scores = []
    for _ in range(10):
        result = await grading_service.grade_response(scenario, response)
        scores.append(result.overall_score)
    
    # Check that scores are within acceptable range (within 5 points)
    score_range = max(scores) - min(scores)
    assert score_range < 5, f"Score variance too high: {score_range}"
```

---

## Performance Testing

### Load Testing with Locust

```python
# server/tests/performance/locustfile.py
from locust import HttpUser, task, between

class MedicalPrepUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """Login before each test"""
        response = self.client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "password123"
        })
        self.token = response.json()["access_token"]
        self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task(3)
    def get_tests(self):
        """Get list of tests"""
        self.client.get("/api/v1/medical-prep/tests", headers=self.headers)
    
    @task(1)
    def start_test(self):
        """Start a test session"""
        # Assume test_id exists
        self.client.post(
            f"/api/v1/medical-prep/tests/{test_id}/start",
            headers=self.headers
        )
    
    @task(2)
    def submit_response(self):
        """Submit a response"""
        self.client.post(
            "/api/v1/medical-prep/responses",
            json={
                "scenarioId": "scenario_id",
                "response": {"diagnosis": "Test"}
            },
            headers=self.headers
        )
```

---

## Test Tools and Setup

### Backend Test Tools

```python
# server/pytest.ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_mode = auto
addopts = 
    -v
    --tb=short
    --strict-markers
    --cov=app
    --cov-report=term-missing
    --cov-report=html
    --cov-report=xml
```

### Frontend Test Tools

```json
// client/package.json
{
  "scripts": {
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage",
    "test:e2e": "playwright test"
  },
  "devDependencies": {
    "@testing-library/react": "^14.0.0",
    "@testing-library/jest-dom": "^6.1.0",
    "@testing-library/user-event": "^14.5.0",
    "jest": "^29.7.0",
    "jest-environment-jsdom": "^29.7.0",
    "@playwright/test": "^1.40.0",
    "msw": "^2.0.0"
  }
}
```

---

## Test Data Management

### Fixtures

```python
# server/tests/fixtures/test_data.py
@pytest.fixture
async def test_user(db):
    user = User(
        email="test@example.com",
        password_hash=hash_password("password123"),
        full_name="Test User"
    )
    await user.save()
    yield user
    await user.delete()

@pytest.fixture
async def sample_test(db):
    test = MedicalTest(
        title="Sample Test",
        category="Emergency Medicine",
        difficulty="Intermediate",
        time_limit=60,
        passing_score=70
    )
    await test.save()
    yield test
    await test.delete()
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          cd server
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      - name: Run tests
        run: |
          cd server
          pytest --cov=app --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install dependencies
        run: |
          cd client
          npm ci
      - name: Run tests
        run: |
          cd client
          npm run test:coverage
```

---

## Test Coverage Goals

- **Unit Tests**: >85% coverage
- **Integration Tests**: >70% coverage of critical paths
- **E2E Tests**: Cover main user flows (5-10 critical paths)

---

**Document Status**: Ready for Implementation  
**Next Steps**: Set up test infrastructure alongside feature development

