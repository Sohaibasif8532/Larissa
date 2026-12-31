# Larissa

Larissa is a voice and vision home assistant that learns which appliances you own during a guided walkthrough. As you move from room to room, Larissa uses your phone’s live camera to identify each appliance and talks you through finding its manufacturer’s label. It saves the details you’d otherwise have to look up every time something goes wrong.

Six months later, you hear a clicking sound in the kitchen. You can ask, “Why is my fridge making that noise?” Larissa already has the appliance details from your tour. The example below explores how that saved model number could help find the right passage in a manual.

[Run the Python example](#run-the-python-example) · [Read the workflow](appliances.py) · [Review the tests](test_appliances.py)

![A cutaway kitchen introduces the guided home tour](media/tour.gif)

### One walk through the kitchen

You show Larissa the fridge. It guides you to the manufacturer’s label and captures the model details. That small step saves you from hunting for the label again when something goes wrong.

![A question about a noisy fridge brings back the example K–42 model and its manual](media/recall.gif)

### “Why is my fridge making that noise?”

In this illustration, the K–42 guide mentions a click before ice drops. That gives Larissa a useful follow-up question. Does the sound happen just before ice lands in the tray? A manual can suggest what to check without diagnosing a fault.

![Illustration of a proposed phone alert about possible warranty coverage](media/warranty.gif)

### Could Larissa follow up first?

One planned extension is proactive warranty assistance. With permission and verified warranty dates, Larissa could follow up on the noise you mentioned and suggest checking coverage before you pay for a repair.

## Engineering notes

I worked on Larissa for a US client. The engineering challenge was connecting what the camera sees during a walkthrough to a question asked months later.

- **Capture.** Python and LangGraph coordinate the voice and camera workflow from appliance identification to label capture.
- **Memory.** PostgreSQL stores appliance details for later questions. The project includes pgvector support. Searching manuals with vector retrieval is a planned extension.
- **Evaluation.** The client work included real-device testing. The tests below cover only the independent example.

## Run the Python example

This standalone implementation starts with simulated label text and ends with a cited passage from a tiny sample guide. It uses SQLite and exact matches so you can inspect every decision offline. No camera, API key or third-party packages are required.

From the repository root with Python 3.10 or later, run

```sh
python3 demo.py
python3 -m unittest -v
```

[The demo](demo.py) closes and reopens a temporary database between the walkthrough and the question. Try changing the symptom from `click` to `rattle`. The lookup returns no passage when the guide has no match.

```mermaid
flowchart TD
    A[Sample label] --> B{One valid model?}
    B -->|No| C[Request another scan]
    B -->|Yes| D{Confirmed?}
    D -->|No| E[Wait for confirmation]
    D -->|Yes| F[Check home and appliance slot]
    F -->|New| G[Save model]
    F -->|Same| H[Keep existing record]
    F -->|Different| I[Flag conflict without overwriting]
```

Two fridges can make the same sound for different reasons. [The tests](test_appliances.py) put different models in two homes and verify that each lookup returns only its own guide. The demo assumes the caller supplies the correct home and slot. It does not implement authentication.

The K–42 and its manual are examples created for these illustrations. Client code and household records stay private.

[Sohaib Asif](https://sohaibasif-com.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/bysohaib/) · [GitHub](https://github.com/Sohaibasif8532)
