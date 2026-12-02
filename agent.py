import yfinance as yf
import anthropic
import json

client = anthropic.Anthropic()
MODEL = "claude-sonnet-5-5"

def get_quote(ticker: str) -> dict:
    """Hakee osakkeen viimeisimmän hinnan"""

    try:
        info = yf.Ticker(ticker).fast_info
        return {
            "ticker": ticker.upper(),
            "last_price": round(info["last_price"], 2),
            "previous_close": round(info["previous_close"], 2),
            "currency": info["currency"],
        }

    except Exception as e:
        return{"error": f"Hinnan haku epäonnistui ({ticker}): {e}"}

def get_history(ticker: str, period: str = "1mo") -> dict:
    """Hakee hintakehityksen valitulta ajanjaksolta."""

    try:
        df = yf.Ticker(ticker).history(period=period)
        if df.empty:
            return {"error": f"Ei dataa tunnukselle {ticker}"}

        start = float(df["Close"].iloc[0])
        end = float(df["Close"].iloc[-1])
        change_pct = (end - start) / start * 100

        return {
            "ticker": ticker.upper(),
            "period": period,
            "start_close": round(start, 2),
            "end_close": round(end, 2),
            "change_percentage": round(change_pct, 2),
            "high": round(float(df["High"].max()), 2),
            "low": round(float(df["Low"].min()), 2)
        }

    except Exception as e:
        return {"return": f"Historian haku epäonnistui ({ticker}): {e}"}


TOOLS = [
        {
            "name":  "get_quote",
            "description":  "Hakee osakkeen viimeisimmän hinnan ja päätöskurssin."
                            "Tunnus esim. NOKIA.HE (Helsinki) tai AAPL (USA).",
            "input_schema":  {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Osakkeen tunnus"},
                },
                "required": ["ticker"],
            },
        },
        {
            "name": "get_history",
            "description": "Hakee osakkeen hintakehityksen ja prosenttimuutoksen "
                            "Valitulta ajanjaksolta",
            "input_schema": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Osakkeen tunnus"},
                "period": {
                    "type": "string",
                    "description": "Ajanjakso: 5d, 1mo, 3mo, 6mo tai 1y",
                },
            },
                "required": ["ticker"],
         },
        },
        
    ]

TOOLS_FUNCTIONS = {
    "get_quote": get_quote,
    "get_history": get_history,
}

def run_agent(messages: list) -> str:
    """Ajaa agentin keskusteluhistorian läpi ja palauttaa vastauksen. Jos agentti tarvitsee työkaluja, ne ajetaan ja tulokset lisätään keskusteluun."""
    
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=1000,
            tools=TOOLS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        #Ei työkalupyyntöjä: vastaus on valmis.

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        #Ajetaan kaikki pyydetyt työkalut
        tool_results= []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[työkalu] {block.name}({block.input})")
                output = TOOLS_FUNCTIONS[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(output),
                })

        messages.append({"role": "user", "content": tool_results})
        
if __name__ == "__main__":
    messages = []
    print("Osakeagentti valmis, Kirjoita 'quit' lopettaaksesi.")

    while True:
        question = input("\nSinä: ").strip()
        if question.lower() in ("quit", "exit"):
            print("Lopetetaan.")
            break
        if not question: 
            continue

        messages.append({"role": "user", "content": question})
        answer = run_agent(messages)
        print("\nAgenti:", answer)
    

    