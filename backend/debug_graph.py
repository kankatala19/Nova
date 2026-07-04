import asyncio
import pandas as pd
from app.agents.orchestrator import Orchestrator
from app.config import get_settings

async def test():
    df = pd.DataFrame({"col1": [1, 2], "col2": ["A", "B"]})
    orch = Orchestrator()
    try:
        print("Starting analysis...")
        result = await orch.answer(df, "What is in the data?")
        print("Result:", result)
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
