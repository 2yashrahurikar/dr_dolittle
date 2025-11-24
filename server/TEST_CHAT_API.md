# Chat API Test Script

## Quick Start

```bash
# Make sure your server is running
cd server
uvicorn app.main:app --reload --port 8001

# In another terminal, run the test
python test_chat_api.py
```

## Setup

The test script will automatically:
1. Register a new user (or login if user exists)
2. Create a chat session
3. Send messages and verify responses
4. Check message retrieval

## Configuration

You can customize the test with environment variables:

```bash
# Set test credentials
export TEST_USER_EMAIL=test@example.com
export TEST_USER_PASSWORD=password123

# Set API URL (default: http://localhost:8001)
export API_BASE_URL=http://localhost:8001

# Run test
python test_chat_api.py
```

## What It Tests

1. **Authentication**
   - User registration
   - User login
   - JWT token retrieval

2. **Session Management**
   - Create chat session
   - List chat sessions
   - Get session by ID

3. **Messaging**
   - Send message and get AI response
   - Verify response content
   - Get messages for a session

4. **Response Validation**
   - Checks that responses are non-empty
   - Verifies response structure
   - Tests multiple message types

## Expected Output

```
============================================================
CHAT API TEST SUITE
============================================================

[PHASE 1] Authentication
✅ Login successful! Token: ...

[PHASE 2] Session Management
✅ Found 1 sessions

[PHASE 3] Messaging
✅ Message sent successfully!
   Assistant Response (assistant):
   The answer is 4...
✅ Valid AI response received (length: 156 chars)

[PHASE 4] Testing with complex query
✅ Message sent successfully!
   Assistant Response (assistant):
   The human heart is a muscular organ...
✅ Valid AI response received (length: 324 chars)

============================================================
TEST SUMMARY
============================================================
send_message: ✅ PASS
get_messages: ✅ PASS
complex_message: ✅ PASS

Overall: ✅ ALL TESTS PASSED
============================================================
```

## Troubleshooting

### "Cannot authenticate"
- Check if server is running
- Verify database connection
- Check if test user already exists (try different email)

### "Send message failed"
- Verify Gemini API key is set in `.env`
- Check server logs for LLM errors
- Ensure LLM service is working

### "Response seems empty"
- Check Gemini API key validity
- Verify model name in config
- Check server logs for errors

## Manual Testing

You can also test manually using curl:

```bash
# 1. Login and get token
TOKEN=$(curl -X POST "http://localhost:8001/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=password123" | \
  jq -r '.access_token')

# 2. Create session
curl -X POST "http://localhost:8001/api/v1/chat/sessions" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Chat"}'

# 3. Send message
curl -X POST "http://localhost:8001/api/v1/chat/send" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, what is 2+2?",
    "session_id": "YOUR_SESSION_ID"
  }'
```

