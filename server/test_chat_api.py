#!/usr/bin/env python3
"""
Test script for Chat API endpoints

Usage:
    python test_chat_api.py

Requirements:
    - Server must be running on http://localhost:8001
    - You need a valid JWT token (get it from login/register)
    
    Set these environment variables:
    export TEST_USER_EMAIL=test@example.com
    export TEST_USER_PASSWORD=password123
    export API_BASE_URL=http://localhost:8001
"""

import os
import sys
import json
import requests
from typing import Dict, Any, Optional

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8001")
API_V1_PREFIX = "/api/v1"
BASE_URL = f"{API_BASE_URL}{API_V1_PREFIX}"

# Test credentials
TEST_EMAIL = os.getenv("TEST_USER_EMAIL", "test@example.com")
TEST_PASSWORD = os.getenv("TEST_USER_PASSWORD", "password123")


class ChatAPITester:
    """Test Chat API endpoints"""
    
    def __init__(self):
        self.token: Optional[str] = None
        self.session_id: Optional[str] = None
        
    def get_headers(self) -> Dict[str, str]:
        """Get headers with auth token"""
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers
    
    def print_response(self, method: str, endpoint: str, response: requests.Response):
        """Print formatted response"""
        print(f"\n{'='*60}")
        print(f"{method} {endpoint}")
        print(f"Status: {response.status_code}")
        if response.status_code < 400:
            try:
                data = response.json()
                print(f"Response:\n{json.dumps(data, indent=2)}")
            except:
                print(f"Response: {response.text}")
        else:
            print(f"Error: {response.text}")
        print(f"{'='*60}\n")
    
    def test_register(self) -> bool:
        """Test user registration"""
        print("\n[TEST] Registering user...")
        url = f"{BASE_URL}/auth/register"
        data = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "full_name": "Test User"
        }
        
        try:
            response = requests.post(url, json=data)
            self.print_response("POST", "/auth/register", response)
            
            if response.status_code == 201:
                result = response.json()
                if "access_token" in result:
                    self.token = result["access_token"]
                    print(f"✅ Registration successful! Token: {self.token[:50]}...")
                    return True
            elif response.status_code == 400:
                print("⚠️  User might already exist, trying login...")
                return False
            else:
                print(f"❌ Registration failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Registration error: {e}")
            return False
    
    def test_login(self) -> bool:
        """Test user login"""
        print("\n[TEST] Logging in...")
        url = f"{BASE_URL}/auth/login"
        # Use UserLogin schema format (JSON, not OAuth2 form)
        data = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        }
        
        try:
            response = requests.post(
                url,
                json=data,  # Use JSON for UserLogin
                headers={"Content-Type": "application/json"}
            )
            self.print_response("POST", "/auth/login", response)
            
            if response.status_code == 200:
                result = response.json()
                if "access_token" in result:
                    self.token = result["access_token"]
                    print(f"✅ Login successful! Token: {self.token[:50]}...")
                    return True
            else:
                print(f"❌ Login failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def test_create_session(self) -> bool:
        """Test creating a chat session"""
        print("\n[TEST] Creating chat session...")
        url = f"{BASE_URL}/chat/sessions"
        data = {
            "title": "Test Chat Session",
            "agent_type": "medical"
        }
        
        try:
            response = requests.post(url, json=data, headers=self.get_headers())
            self.print_response("POST", "/chat/sessions", response)
            
            if response.status_code == 201:
                result = response.json()
                self.session_id = result.get("id")
                print(f"✅ Session created! ID: {self.session_id}")
                return True
            else:
                print(f"❌ Session creation failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Session creation error: {e}")
            return False
    
    def test_list_sessions(self) -> bool:
        """Test listing chat sessions"""
        print("\n[TEST] Listing chat sessions...")
        url = f"{BASE_URL}/chat/sessions"
        
        try:
            response = requests.get(url, headers=self.get_headers())
            self.print_response("GET", "/chat/sessions", response)
            
            if response.status_code == 200:
                sessions = response.json()
                print(f"✅ Found {len(sessions)} sessions")
                if sessions and not self.session_id:
                    self.session_id = sessions[0].get("id")
                    print(f"   Using session ID: {self.session_id}")
                return True
            else:
                print(f"❌ List sessions failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ List sessions error: {e}")
            return False
    
    def test_send_message(self, message: str = "Hello, what is the capital of India?") -> bool:
        """Test sending a message and getting AI response"""
        print(f"\n[TEST] Sending message: '{message}'...")
        url = f"{BASE_URL}/chat/send"
        data = {
            "message": message,
            "session_id": self.session_id,
            "agent_type": "medical",
            "stream": False
        }
        
        try:
            response = requests.post(url, json=data, headers=self.get_headers())
            self.print_response("POST", "/chat/send", response)
            
            if response.status_code == 200:
                result = response.json()
                
                # New API structure: returns user_message, assistant_message, and all messages
                user_message = result.get("user_message", {})
                assistant_message = result.get("assistant_message", {})
                all_messages = result.get("messages", [])
                
                assistant_content = assistant_message.get("content", "")
                assistant_role = assistant_message.get("role", "")
                
                print(f"✅ Message sent successfully!")
                print(f"   User message saved: {user_message.get('id', 'N/A')}")
                print(f"   Assistant Response ({assistant_role}):")
                print(f"   {assistant_content[:200]}..." if len(assistant_content) > 200 else f"   {assistant_content}")
                print(f"   Total messages in thread: {len(all_messages)}")
                
                # Check if we got a valid response
                if assistant_content and len(assistant_content.strip()) > 0:
                    print(f"✅ Valid AI response received (length: {len(assistant_content)} chars)")
                    if len(all_messages) >= 2:  # Should have at least user + assistant
                        print(f"✅ Message thread synced correctly ({len(all_messages)} messages)")
                    return True
                else:
                    print(f"⚠️  Response seems empty or too short")
                    return False
            else:
                print(f"❌ Send message failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Send message error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def test_get_messages(self) -> bool:
        """Test getting messages for a session"""
        if not self.session_id:
            print("⚠️  No session ID, skipping get messages test")
            return False
            
        print(f"\n[TEST] Getting messages for session {self.session_id}...")
        url = f"{BASE_URL}/chat/sessions/{self.session_id}/messages"
        
        try:
            response = requests.get(url, headers=self.get_headers())
            self.print_response("GET", f"/chat/sessions/{self.session_id}/messages", response)
            
            if response.status_code == 200:
                messages = response.json()
                print(f"✅ Found {len(messages)} messages in session")
                for i, msg in enumerate(messages, 1):
                    role = msg.get("role", "unknown")
                    content = msg.get("content", "")[:100]
                    print(f"   {i}. [{role}]: {content}...")
                return True
            else:
                print(f"❌ Get messages failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Get messages error: {e}")
            return False
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("\n" + "="*60)
        print("CHAT API TEST SUITE")
        print("="*60)
        
        results = {}
        
        # 1. Authenticate
        print("\n[PHASE 1] Authentication")
        if not self.test_register():
            if not self.test_login():
                print("❌ Cannot authenticate. Exiting.")
                return False
        
        # 2. Session Management
        print("\n[PHASE 2] Session Management")
        if not self.test_list_sessions():
            if not self.test_create_session():
                print("❌ Cannot create or list sessions. Exiting.")
                return False
        
        # 3. Messaging
        print("\n[PHASE 3] Messaging")
        results["send_message"] = self.test_send_message("What is 2+2?")
        results["get_messages"] = self.test_get_messages()
        
        # 4. Test with longer message
        print("\n[PHASE 4] Testing with complex query")
        results["complex_message"] = self.test_send_message(
            "Can you explain how the human heart works? Be brief."
        )
        
        # Summary
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name}: {status}")
        
        all_passed = all(results.values())
        print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
        print("="*60)
        
        return all_passed


def main():
    """Main entry point"""
    tester = ChatAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

