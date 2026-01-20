import asyncio
from orchestration.graph import create_graph, AgentState

async def main():
    print("Initializing Graph...")
    app = create_graph()
    
    initial_state = AgentState(
        industry="Test Industry",
        date_range={"from": "2026-01-01", "to": "2026-01-01"},
        focus="test",
        search_results=[],
        extracted_data=[],
        impact_items=[],
        final_report={},
        logs=[]
    )
    
    print("Invoking Graph...")
    try:
        result = await app.ainvoke(initial_state)
        print("Graph Execution Successful!")
        print("Logs:", result.get("logs"))
        
        import json
        report = result.get("final_report")
        print("\n=== FINAL REPORT ===\n")
        print(json.dumps(report, indent=2))
        
        with open("test_output.json", "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
        print("\nReport saved to test_output.json")
    except Exception as e:
        print(f"Graph Execution Failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
