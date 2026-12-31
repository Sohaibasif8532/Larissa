# Larissa

Larissa is a voice and vision home assistant that learns which appliances you own during a guided walkthrough. As you move from room to room, Larissa uses your phone’s live camera to identify each appliance and talks you through finding its manufacturer’s label. It saves the details you’d otherwise have to look up every time something goes wrong.

Six months later, you hear a clicking sound in the kitchen. You can ask, “Why is my fridge making that noise?” Larissa can use the model it recorded to look up what the manufacturer says about that sound, even if you’ve long since misplaced the manual.

![A cutaway kitchen introduces the guided home tour](media/tour.gif)

### One walk through the kitchen

You show Larissa the fridge. It guides you to the manufacturer’s label and captures the model details. That small step saves you from hunting for the label again when something goes wrong.

![A question about a noisy fridge brings back the example K–42 model and its manual](media/recall.gif)

### “Why is my fridge making that noise?”

The model number narrows the search to guidance for your appliance. In this example, Larissa can look up what the K–42 manual says about normal operating sounds. The model helps identify the right manual. The sound alone can’t establish a diagnosis.

![Illustration of a proposed phone alert about possible warranty coverage](media/warranty.gif)

### Could Larissa follow up first?

With permission and verified warranty dates, Larissa could follow up on the noise you mentioned and suggest checking coverage before you pay for a repair.

## Engineering notes

I worked on Larissa for a US client. The engineering challenge was connecting what the camera sees during a walkthrough to a question asked months later.

- **Capture.** Python and LangGraph coordinate the voice and camera workflow from appliance identification to label capture.
- **Recall.** PostgreSQL stores appliance details. The retrieval pipeline uses pgvector to find relevant knowledge base passages for the answer.
- **Evaluation.** Testing included real devices. An earlier isolated build passed 185 Python tests and included a 100-scenario replay suite. Those figures describe that build only.

The K–42 and its manual are examples created for these illustrations. Client code and household records stay private.

[Sohaib Asif](https://sohaibasif-com.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/bysohaib/) · [GitHub](https://github.com/Sohaibasif8532)
