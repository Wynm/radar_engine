import sys
import json
import base64
import time
import hmac
import hashlib

class SimpleAIAgentIAMNode:
    """
    مُحاكاة مبسطة لنواة إدارة الهويات والصلاحيات (IAM) المخصصة للوكلاء الذكيين (AI Agents)
    مبنية باستخدام مكتبات بايثون القياسية فقط (Zero Dependencies).
    """
    def __init__(self, secret_key="super-secret-iam-key"):
        self.secret_key = secret_key.encode('utf-8')
        self.tokens_db = {}

    def issue_token(self, agent_id, scopes):
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": agent_id,
            "scopes": scopes,
            "iat": int(time.time()),
            "exp": int(time.time()) + 3600
        }
        enc_header = base64.urlsafe_b64encode(json.dumps(header).encode()).rstrip(b'=')
        enc_payload = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b'=')
        
        message = enc_header + b'.' + enc_payload
        signature = hmac.new(self.secret_key, message, hashlib.sha256).digest()
        enc_sig = base64.urlsafe_b64encode(signature).rstrip(b'=')
        
        token = (message + b'.' + enc_sig).decode('utf-8')
        self.tokens_db[token] = payload
        return token

    def verify_and_authorize(self, token, required_scope):
        try:
            parts = token.encode('utf-8').split(b'.')
            if len(parts) != 3:
                return False, "Invalid Token Structure"
            
            message = parts[0] + b'.' + parts[1]
            signature = parts[2]
            
            # التحقق من التوقيع
            expected_sig = base64.urlsafe_b64encode(
                hmac.new(self.secret_key, message, hashlib.sha256).digest()
            ).rstrip(b'=')
            
            if not hmac.compare_digest(signature, expected_sig):
                return False, "Invalid Signature"
                
            payload = json.loads(base64.urlsafe_b64decode(parts[1] + b'==').decode())
            
            if payload['exp'] < time.time():
                return False, "Token Expired"
                
            if required_scope not in payload.get('scopes', []):
                return False, "Forbidden: Insufficient Scope"
                
            return True, f"Access Granted to Agent: {payload['sub']}"
        except Exception as e:
            return False, f"Authorization Error: {str(e)}"

def run_self_test():
    print("[-] Starting SimpleAIAgentIAMNode Self-Test...")
    iam = SimpleAIAgentIAMNode(secret_key="production-test-key")
    
    # 1. إصدار رمز توثيق لوكيل ذكي (AI Agent)
    agent_id = "agent-gpt4-executor-01"
    scopes = ["api:read", "api:execute"]
    token = iam.issue_token(agent_id, scopes)
    print(f"[+] Issued Token for {agent_id}: {token[:25]}...")
    
    # 2. اختبار صلاحية صحيحة
    success, msg = iam.verify_and_authorize(token, "api:execute")
    print(f"[*] Test Authorized Request: {msg}")
    assert success == True, "Self-Test Failed on valid authorization!"
    
    # 3. اختبار صلاحية غير مسموحة
    success_fail, msg_fail = iam.verify_and_authorize(token, "admin:delete")
    print(f"[*] Test Unauthorized Request: {msg_fail}")
    assert success_fail == False, "Self-Test Failed on unauthorized scope!"
    
    print("[+] SUCCESS: AI-IAM Node Self-Test completed successfully with 0 external dependencies.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        run_self_test()
    else:
        print("Usage: python script.py --self-test")
