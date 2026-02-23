#!/usr/bin/env python3

import requests
import sys
import json
import time
from datetime import datetime, timezone, timedelta
import subprocess
import os

class IRBGrantAPITester:
    def __init__(self, base_url="https://irb-protocol-builder.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.session_token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []
        
        # Test data storage
        self.protocol_id = None
        self.grant_id = None
        self.custom_grant_id = None

    def log_result(self, test_name, passed, response_data=None, error=None):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
        
        result = {
            "test": test_name,
            "passed": passed,
            "response": response_data,
            "error": error
        }
        self.test_results.append(result)
        print(f"{status} - {test_name}")
        if error:
            print(f"   Error: {error}")

    def setup_test_user(self):
        """Setup test user in MongoDB for authentication testing"""
        print("\n🔧 Setting up test user...")
        try:
            # Generate test user data
            timestamp = int(time.time())
            self.user_id = f"test_user_{timestamp}"
            self.session_token = f"test_session_{timestamp}"
            email = f"test.user.{timestamp}@example.com"
            
            # Create MongoDB commands
            mongo_command = f"""
mongosh --eval "
use('test_database');
db.users.insertOne({{
  user_id: '{self.user_id}',
  email: '{email}',
  name: 'Test User {timestamp}',
  picture: 'https://via.placeholder.com/150',
  created_at: new Date()
}});
db.user_sessions.insertOne({{
  user_id: '{self.user_id}',
  session_token: '{self.session_token}',
  expires_at: new Date(Date.now() + 7*24*60*60*1000),
  created_at: new Date()
}});
print('✅ Test user created');
"
"""
            
            # Execute MongoDB command
            result = subprocess.run(mongo_command, shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Test user created: {self.user_id}")
                print(f"✅ Session token: {self.session_token}")
                return True
            else:
                print(f"❌ Failed to create test user: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error setting up test user: {str(e)}")
            return False

    def cleanup_test_data(self):
        """Clean up test data from MongoDB"""
        print("\n🧹 Cleaning up test data...")
        try:
            mongo_command = f"""
mongosh --eval "
use('test_database');
db.users.deleteMany({{email: /test\.user\./}});
db.user_sessions.deleteMany({{session_token: /test_session/}});
db.credentials.deleteMany({{user_id: /test_user/}});
db.irb_protocols.deleteMany({{user_id: /test_user/}});
db.grants.deleteMany({{user_id: /test_user/}});
db.custom_grants.deleteMany({{user_id: /test_user/}});
print('✅ Test data cleaned');
"
"""
            subprocess.run(mongo_command, shell=True, capture_output=True)
            print("✅ Test data cleaned up")
        except Exception as e:
            print(f"❌ Error cleaning up: {str(e)}")

    def make_request(self, method, endpoint, data=None, auth_required=True):
        """Make HTTP request with proper headers"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if auth_required and self.session_token:
            headers['Authorization'] = f'Bearer {self.session_token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")

            return response
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")

    def test_auth_endpoints(self):
        """Test authentication endpoints"""
        print("\n🔐 Testing Authentication...")
        
        # Test /auth/me endpoint
        try:
            response = self.make_request('GET', 'auth/me')
            if response.status_code == 200:
                user_data = response.json()
                self.log_result("GET /auth/me", True, user_data)
                # Verify user data structure
                if 'user_id' in user_data and user_data['user_id'] == self.user_id:
                    self.log_result("Auth user data validation", True)
                else:
                    self.log_result("Auth user data validation", False, error="Invalid user data structure")
            else:
                self.log_result("GET /auth/me", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /auth/me", False, error=str(e))

        # Test /auth/logout endpoint
        try:
            response = self.make_request('POST', 'auth/logout')
            if response.status_code == 200:
                self.log_result("POST /auth/logout", True, response.json())
            else:
                self.log_result("POST /auth/logout", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("POST /auth/logout", False, error=str(e))

    def test_credentials_endpoints(self):
        """Test physician credentials endpoints"""
        print("\n👩‍⚕️ Testing Credentials...")
        
        # Test creating credentials
        credentials_data = {
            "npi_number": "1234567890",
            "institution": "Test Medical Center",
            "department": "Internal Medicine",
            "specialty": "Cardiology",
            "license_number": "MD123456",
            "license_state": "CA",
            "position_title": "Associate Professor",
            "years_experience": 10
        }
        
        try:
            response = self.make_request('POST', 'credentials', credentials_data)
            if response.status_code == 200:
                cred_result = response.json()
                self.log_result("POST /credentials", True, cred_result)
                # Verify credential data
                if 'credential_id' in cred_result and cred_result['npi_number'] == "1234567890":
                    self.log_result("Credentials data validation", True)
                else:
                    self.log_result("Credentials data validation", False, error="Invalid credentials structure")
            else:
                self.log_result("POST /credentials", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("POST /credentials", False, error=str(e))

        # Test getting credentials
        try:
            response = self.make_request('GET', 'credentials')
            if response.status_code == 200:
                self.log_result("GET /credentials", True, response.json())
            else:
                self.log_result("GET /credentials", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /credentials", False, error=str(e))

    def test_irb_protocol_endpoints(self):
        """Test IRB protocol CRUD operations"""
        print("\n📋 Testing IRB Protocols...")
        
        # Create IRB protocol
        protocol_data = {
            "title": "Test IRB Protocol for API Testing",
            "study_type": "biomedical"
        }
        
        try:
            response = self.make_request('POST', 'irb-protocols', protocol_data)
            if response.status_code == 200:
                protocol_result = response.json()
                self.protocol_id = protocol_result.get('protocol_id')
                self.log_result("POST /irb-protocols", True, protocol_result)
            else:
                self.log_result("POST /irb-protocols", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("POST /irb-protocols", False, error=str(e))

        # Get all protocols
        try:
            response = self.make_request('GET', 'irb-protocols')
            if response.status_code == 200:
                protocols = response.json()
                self.log_result("GET /irb-protocols", True, {"count": len(protocols)})
            else:
                self.log_result("GET /irb-protocols", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /irb-protocols", False, error=str(e))

        # Get single protocol
        if self.protocol_id:
            try:
                response = self.make_request('GET', f'irb-protocols/{self.protocol_id}')
                if response.status_code == 200:
                    self.log_result("GET /irb-protocols/{id}", True, response.json())
                else:
                    self.log_result("GET /irb-protocols/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /irb-protocols/{id}", False, error=str(e))

            # Update protocol
            update_data = {
                "background": "This is a test background section for the IRB protocol.",
                "objectives": "Test objective: Validate API functionality."
            }
            
            try:
                response = self.make_request('PUT', f'irb-protocols/{self.protocol_id}', update_data)
                if response.status_code == 200:
                    self.log_result("PUT /irb-protocols/{id}", True, response.json())
                else:
                    self.log_result("PUT /irb-protocols/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("PUT /irb-protocols/{id}", False, error=str(e))

    def test_grant_endpoints(self):
        """Test grant application CRUD operations"""
        print("\n🏆 Testing Grant Applications...")
        
        # Create grant
        grant_data = {
            "title": "Test Grant Application for API Testing",
            "grant_type": "nih_r01"
        }
        
        try:
            response = self.make_request('POST', 'grants', grant_data)
            if response.status_code == 200:
                grant_result = response.json()
                self.grant_id = grant_result.get('grant_id')
                self.log_result("POST /grants", True, grant_result)
            else:
                self.log_result("POST /grants", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("POST /grants", False, error=str(e))

        # Get all grants
        try:
            response = self.make_request('GET', 'grants')
            if response.status_code == 200:
                grants = response.json()
                self.log_result("GET /grants", True, {"count": len(grants)})
            else:
                self.log_result("GET /grants", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /grants", False, error=str(e))

        # Get single grant
        if self.grant_id:
            try:
                response = self.make_request('GET', f'grants/{self.grant_id}')
                if response.status_code == 200:
                    self.log_result("GET /grants/{id}", True, response.json())
                else:
                    self.log_result("GET /grants/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /grants/{id}", False, error=str(e))

            # Update grant
            update_data = {
                "specific_aims": "Test specific aims for grant application validation.",
                "significance": "This test validates the API functionality for grant management."
            }
            
            try:
                response = self.make_request('PUT', f'grants/{self.grant_id}', update_data)
                if response.status_code == 200:
                    self.log_result("PUT /grants/{id}", True, response.json())
                else:
                    self.log_result("PUT /grants/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("PUT /grants/{id}", False, error=str(e))

    def test_custom_grants_endpoints(self):
        """Test custom grant template endpoints"""
        print("\n📝 Testing Custom Grants...")
        
        # Create custom grant
        custom_grant_data = {
            "name": "Test Foundation Grant",
            "organization": "Test Medical Foundation",
            "deadline": "March 15, 2025",
            "requirements": "This is a test grant for API validation. Requirements include innovative research proposal, detailed budget, and institutional support.",
            "max_budget": "$50,000",
            "eligibility": "Researchers at accredited medical institutions"
        }
        
        try:
            response = self.make_request('POST', 'custom-grants', custom_grant_data)
            if response.status_code == 200:
                custom_result = response.json()
                self.custom_grant_id = custom_result.get('custom_grant_id')
                self.log_result("POST /custom-grants", True, custom_result)
            else:
                self.log_result("POST /custom-grants", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("POST /custom-grants", False, error=str(e))

        # Get all custom grants
        try:
            response = self.make_request('GET', 'custom-grants')
            if response.status_code == 200:
                custom_grants = response.json()
                self.log_result("GET /custom-grants", True, {"count": len(custom_grants)})
            else:
                self.log_result("GET /custom-grants", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /custom-grants", False, error=str(e))

        # Get single custom grant
        if self.custom_grant_id:
            try:
                response = self.make_request('GET', f'custom-grants/{self.custom_grant_id}')
                if response.status_code == 200:
                    self.log_result("GET /custom-grants/{id}", True, response.json())
                else:
                    self.log_result("GET /custom-grants/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /custom-grants/{id}", False, error=str(e))

    def test_ai_generation(self):
        """Test AI content generation"""
        print("\n🤖 Testing AI Generation...")
        
        # Test IRB protocol generation
        if self.protocol_id:
            generation_data = {
                "document_type": "irb",
                "document_id": self.protocol_id,
                "section": "background"
            }
            
            try:
                print("   Generating content (this may take a few seconds)...")
                response = self.make_request('POST', 'generate', generation_data)
                if response.status_code == 200:
                    result = response.json()
                    content_length = len(result.get('content', ''))
                    self.log_result("POST /generate (IRB)", True, {"content_length": content_length})
                else:
                    error_msg = f"Status: {response.status_code}"
                    try:
                        error_detail = response.json().get('detail', '')
                        if error_detail:
                            error_msg += f" - {error_detail}"
                    except:
                        pass
                    self.log_result("POST /generate (IRB)", False, error=error_msg)
            except Exception as e:
                self.log_result("POST /generate (IRB)", False, error=str(e))

        # Test Grant generation
        if self.grant_id:
            generation_data = {
                "document_type": "grant",
                "document_id": self.grant_id,
                "section": "specific_aims"
            }
            
            try:
                print("   Generating grant content (this may take a few seconds)...")
                response = self.make_request('POST', 'generate', generation_data)
                if response.status_code == 200:
                    result = response.json()
                    content_length = len(result.get('content', ''))
                    self.log_result("POST /generate (Grant)", True, {"content_length": content_length})
                else:
                    error_msg = f"Status: {response.status_code}"
                    try:
                        error_detail = response.json().get('detail', '')
                        if error_detail:
                            error_msg += f" - {error_detail}"
                    except:
                        pass
                    self.log_result("POST /generate (Grant)", False, error=error_msg)
            except Exception as e:
                self.log_result("POST /generate (Grant)", False, error=str(e))

    def test_export_endpoints(self):
        """Test document export endpoints"""
        print("\n📄 Testing Document Export...")
        
        # Test IRB export
        if self.protocol_id:
            # Test Word export
            try:
                response = requests.get(f"{self.api_url}/export/irb/{self.protocol_id}/docx", 
                                      headers={'Authorization': f'Bearer {self.session_token}'}, timeout=30)
                if response.status_code == 200 and response.headers.get('content-type', '').startswith('application/vnd.openxmlformats'):
                    self.log_result("GET /export/irb/{id}/docx", True, {"size": len(response.content)})
                else:
                    self.log_result("GET /export/irb/{id}/docx", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /export/irb/{id}/docx", False, error=str(e))

            # Test PDF export
            try:
                response = requests.get(f"{self.api_url}/export/irb/{self.protocol_id}/pdf", 
                                      headers={'Authorization': f'Bearer {self.session_token}'}, timeout=30)
                if response.status_code == 200 and response.headers.get('content-type', '').startswith('application/pdf'):
                    self.log_result("GET /export/irb/{id}/pdf", True, {"size": len(response.content)})
                else:
                    self.log_result("GET /export/irb/{id}/pdf", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /export/irb/{id}/pdf", False, error=str(e))

        # Test Grant export
        if self.grant_id:
            # Test Word export
            try:
                response = requests.get(f"{self.api_url}/export/grant/{self.grant_id}/docx", 
                                      headers={'Authorization': f'Bearer {self.session_token}'}, timeout=30)
                if response.status_code == 200 and response.headers.get('content-type', '').startswith('application/vnd.openxmlformats'):
                    self.log_result("GET /export/grant/{id}/docx", True, {"size": len(response.content)})
                else:
                    self.log_result("GET /export/grant/{id}/docx", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /export/grant/{id}/docx", False, error=str(e))

            # Test PDF export
            try:
                response = requests.get(f"{self.api_url}/export/grant/{self.grant_id}/pdf", 
                                      headers={'Authorization': f'Bearer {self.session_token}'}, timeout=30)
                if response.status_code == 200 and response.headers.get('content-type', '').startswith('application/pdf'):
                    self.log_result("GET /export/grant/{id}/pdf", True, {"size": len(response.content)})
                else:
                    self.log_result("GET /export/grant/{id}/pdf", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("GET /export/grant/{id}/pdf", False, error=str(e))

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        print("\n📊 Testing Dashboard Stats...")
        
        try:
            response = self.make_request('GET', 'dashboard/stats')
            if response.status_code == 200:
                stats = response.json()
                # Verify stats structure
                expected_fields = ['irb_count', 'grant_count', 'custom_grant_count', 'recent_irb', 'recent_grants']
                if all(field in stats for field in expected_fields):
                    self.log_result("GET /dashboard/stats", True, stats)
                else:
                    self.log_result("GET /dashboard/stats", False, error="Missing expected fields in stats")
            else:
                self.log_result("GET /dashboard/stats", False, error=f"Status: {response.status_code}")
        except Exception as e:
            self.log_result("GET /dashboard/stats", False, error=str(e))

    def test_delete_operations(self):
        """Test delete operations (cleanup)"""
        print("\n🗑️  Testing Delete Operations...")
        
        # Delete IRB protocol
        if self.protocol_id:
            try:
                response = self.make_request('DELETE', f'irb-protocols/{self.protocol_id}')
                if response.status_code == 200:
                    self.log_result("DELETE /irb-protocols/{id}", True, response.json())
                else:
                    self.log_result("DELETE /irb-protocols/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("DELETE /irb-protocols/{id}", False, error=str(e))

        # Delete grant
        if self.grant_id:
            try:
                response = self.make_request('DELETE', f'grants/{self.grant_id}')
                if response.status_code == 200:
                    self.log_result("DELETE /grants/{id}", True, response.json())
                else:
                    self.log_result("DELETE /grants/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("DELETE /grants/{id}", False, error=str(e))

        # Delete custom grant
        if self.custom_grant_id:
            try:
                response = self.make_request('DELETE', f'custom-grants/{self.custom_grant_id}')
                if response.status_code == 200:
                    self.log_result("DELETE /custom-grants/{id}", True, response.json())
                else:
                    self.log_result("DELETE /custom-grants/{id}", False, error=f"Status: {response.status_code}")
            except Exception as e:
                self.log_result("DELETE /custom-grants/{id}", False, error=str(e))

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting IRB Protocol & Grant Application API Tests")
        print(f"📡 Testing API at: {self.api_url}")
        
        # Setup test user
        if not self.setup_test_user():
            print("❌ Failed to setup test user, aborting tests")
            return False

        try:
            # Run test suites
            self.test_auth_endpoints()
            self.test_credentials_endpoints()
            self.test_irb_protocol_endpoints()
            self.test_grant_endpoints()
            self.test_custom_grants_endpoints()
            self.test_dashboard_stats()
            self.test_ai_generation()  # Test AI after creating documents
            self.test_export_endpoints()  # Test export after content is generated
            self.test_delete_operations()  # Cleanup
            
        except Exception as e:
            print(f"❌ Test execution error: {str(e)}")
        finally:
            # Always cleanup
            self.cleanup_test_data()

        # Print results
        self.print_summary()
        return self.tests_passed == self.tests_run

    def print_summary(self):
        """Print test results summary"""
        print(f"\n{'='*60}")
        print("📋 TEST RESULTS SUMMARY")
        print(f"{'='*60}")
        print(f"✅ Passed: {self.tests_passed}/{self.tests_run}")
        print(f"❌ Failed: {self.tests_run - self.tests_passed}")
        print(f"📊 Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        # Show failed tests
        failed_tests = [test for test in self.test_results if not test['passed']]
        if failed_tests:
            print(f"\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"   • {test['test']}: {test['error']}")
        
        print(f"{'='*60}")

def main():
    """Main test runner"""
    tester = IRBGrantAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())