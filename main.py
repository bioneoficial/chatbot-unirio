from fastapi import FastAPI, Request, Response, Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from twilio.twiml.messaging_response import MessagingResponse
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Medical Chatbot API",
             description="API for handling WhatsApp messages via Twilio for medical assistance")

# Validate required environment variables
REQUIRED_ENV_VARS = [
    "TWILIO_ACCOUNT_SID",
    "TWILIO_AUTH_TOKEN",
    "TWILIO_PHONE_NUMBER"
]

for var in REQUIRED_ENV_VARS:
    if not os.getenv(var):
        raise EnvironmentError(f"Missing required environment variable: {var}")

class WhatsAppMessage(BaseModel):
    Body: str
    From: str

@app.get("/")
async def root():
    return {"message": "Medical Chatbot API is running"}

@app.post("/webhook")
async def webhook(request: Request):
    """
    Webhook endpoint for Twilio to send WhatsApp messages to.
    """
    try:
        form_data = await request.form()
        incoming_msg = form_data.get('Body', '').lower()
        sender = form_data.get('From', '')
        
        # Log the incoming message
        print(f"Incoming message from {sender}: {incoming_msg}")
        
        # Create a Twilio response
        resp = MessagingResponse()
        
        # Simple echo response for now
        # This is where you'll integrate your medical ontology and rules system later
        response_message = ""
        
        if not incoming_msg:
            response_message = "Por favor, envie uma mensagem válida."
        else:
            # This is a simple response - you'll replace this with your medical logic
            response_message = f"Você disse: {incoming_msg}. Esta é uma resposta automática. Em breve, integraremos um sistema de assistência médica aqui."
        
        # Add the message to the Twilio response
        resp.message(response_message)
        
        return Response(content=str(resp), media_type="application/xml")
    
    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
