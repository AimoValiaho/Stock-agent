import anthropic

client = anthropic.Anthropic()
try:
    r = client.messages.create(
        model="claude-sonnet-5-5", max_tokens=100,
        messages=[{"role": "user", "content": "Hei"}],
    )
    print(r.content[0].text)
except Exception as e:
    print("TYYPPI:", type(e))
    print("VIESTI:", e)
    resp = getattr(e, "response", None)
    if resp is not None:
        print("VASTAUS:", resp.text)