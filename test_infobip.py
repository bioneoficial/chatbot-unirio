#!/usr/bin/env python3
"""
Test script for InfoBip integration
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_infobip_config():
    """Test InfoBip configuration"""
    print("🧪 Testing InfoBip Configuration")
    print("=" * 50)
    
    # Check required variables
    required_vars = ['INFOBIP_API_KEY', 'INFOBIP_BASE_URL', 'INFOBIP_WHATSAPP_NUMBER']
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            masked = value[:8] + "..." if len(value) > 8 else value
            print(f"✅ {var}: {masked}")
        else:
            print(f"❌ {var}: MISSING")
            return False
    
    print("📊 InfoBip is the only supported provider")
    return True

def test_infobip_client():
    """Test InfoBip client initialization"""
    print("\n🔧 Testing InfoBip Client")
    print("=" * 50)
    
    try:
        from infobip_client import InfoBipClient
        
        # Initialize client
        client = InfoBipClient()
        print("✅ InfoBip client initialized successfully")
        print(f"📡 Base URL: {client.base_url}")
        print(f"📱 WhatsApp Number: {client.whatsapp_number}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error initializing InfoBip client: {str(e)}")
        return False

def test_webhook_parsing():
    """Test webhook parsing functionality"""
    print("\n📨 Testing Webhook Parsing")
    print("=" * 50)
    
    try:
        from infobip_client import InfoBipClient
        
        client = InfoBipClient()
        
        # Test message webhook
        message_webhook = {
            "results": [
                {
                    "messageId": "test_msg_123",
                    "from": "5521999999999",
                    "message": {
                        "content": {
                            "text": "Test message"
                        }
                    }
                }
            ]
        }
        
        parsed = client.parse_incoming_webhook(message_webhook)
        print(f"✅ Message webhook parsed: {parsed}")
        
        # Test status webhook
        status_webhook = {
            "results": [
                {
                    "messageId": "test_msg_123",
                    "status": {
                        "groupName": "DELIVERED",
                        "name": "DELIVERED"
                    }
                }
            ]
        }
        
        parsed = client.parse_incoming_webhook(status_webhook)
        print(f"✅ Status webhook parsed: {parsed}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error parsing webhook: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 InfoBip Integration Test Suite")
    print("=" * 60)
    
    tests = [
        test_infobip_config,
        test_infobip_client,
        test_webhook_parsing
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
            results.append(False)
    
    print("\n📊 Test Results")
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! InfoBip integration is ready.")
        return 0
    else:
        print("⚠️ Some tests failed. Check the configuration above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
