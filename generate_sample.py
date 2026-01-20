import requests
import json
import subprocess
import sys
import time
import os

def generate():
    print("Starting API Server...")
    cwd = "d:/AI_STURDY/market_intel_ai"
    env = os.environ.copy()
    env["PYTHONPATH"] = cwd 
    
    proc = subprocess.Popen(
        [sys.executable, "-m", "api.main"], 
        cwd=cwd, 
        env=env
    )
    
    try:
        # Wait for startup
        api_up = False
        for i in range(20):
            try:
                r = requests.get("http://localhost:8080/health")
                if r.status_code == 200:
                    api_up = True
                    break
            except:
                time.sleep(1)
        
        if not api_up:
            print("API failed to start.")
            return

        payload = {
            "industry": "SaaS",
            "from": "2026-01-01",
            "to": "2026-01-15",
            "focus": "AI Tools"
        }
        print("Generating Report for SaaS...")
        r = requests.post("http://localhost:8080/analyze", json=payload, timeout=300)
        
        if r.status_code == 200:
            data = r.json()
            report = data.get("report")
            
            import datetime
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"d:/AI_STURDY/market_intel_ai/sample_output/report_{timestamp}.json"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
                
            print(f"Report saved to {output_path}")
            print("Summary:", report.get("summary"))
        else:
            print(f"Failed: {r.status_code} - {r.text}")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except:
            proc.kill()

if __name__ == "__main__":
    generate()
