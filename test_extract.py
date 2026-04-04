import httpx
import asyncio
import json

async def test_extraction():
    url = "http://localhost:8000/extract"
    
    payload = {
        "transcript": "Agent: Hello, calling regarding your overdue bill of $400. Customer: Yeah, sorry I've been busy. I will pay the remaining balance on the 29th of June 2027. Agent: Okay, so just to confirm, you will make the payment? Customer: I said yes! Why do you keep bothering me?",
        "fields": [
            {
                "name": "payment_conformation",
                "description": "(Boolean): In the conversation has the person confirmed that he'll pay the price or not."
            },
            {
                "name": "sentiment",
                "description": "(enum: {happy, sad, angry, confused, frustrated, curious}): from the enum values give the sentiment of the customer in the conversation."
            },
            {
                "name": "payment_confirmation",
                "description": "(date DD/MM/YYYY): details when he will pay his dues"
            }
        ]
    }
    
    print("Testing extraction endpoint...")
    print("---------------------------------")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, timeout=20.0)
            response.raise_for_status()
            
            data = response.json()
            print("✅ TEST SUCCESSFUL! Received output:\\n")
            print(json.dumps(data, indent=4))
            
        except httpx.ConnectError:
            print("❌ Error: Could not connect to the server.")
            print("👉 Please make sure the FastAPI server is running with: python main.py")
        except Exception as e:
            print(f"❌ Error: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(e.response.text)

if __name__ == "__main__":
    asyncio.run(test_extraction())
