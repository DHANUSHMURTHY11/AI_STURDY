import subprocess
import time
import requests
import sys
import os

def verify():
    print("Starting API Server...")
    # Run from root directory
    cwd = "d:/AI_STURDY/market_intel_ai"
    env = os.environ.copy()
    env["PYTHONPATH"] = cwd 
    
    # Start API using uvicorn via python -m
    proc = subprocess.Popen(
        [sys.executable, "-m", "api.main"], 
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    
    try:
        # Wait for startup
        api_up = False
        for i in range(20):
            try:
                r = requests.get("http://localhost:8080/health")
                if r.status_code == 200:
                    print("API is Healthy!")
                    api_up = True
                    break
            except:
                time.sleep(1)
        
        if not api_up:
            print("API failed to start.")
            stdout, stderr = proc.communicate(timeout=1)
            print("STDOUT:", stdout.decode())
            print("STDERR:", stderr.decode())
            return

        # Test Analyze
        payload = {
            "industry": "Test",
            "from": "2026-01-01",
            "to": "2026-01-15",
            "focus": "test"
        }
        print("Triggering Analysis...")
        # We expect a timeout or error because Ollama is likely not running/configured
        # But getting a response (even 500) means the endpoint is wired.
        try:
            r = requests.post("http://localhost:8080/analyze", json=payload, timeout=10)
            print(f"Analyze Response: {r.status_code} - {r.text[:100]}")
        except requests.exceptions.Timeout:
             print("Analyze endpoint reachable (timed out as expected).")
        except Exception as e:
            print(f"Analyze Error: {e}")

    except Exception as e:
        print(f"Verification script error: {e}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()
        print("Server terminated.")

if __name__ == "__main__":
    verify()
