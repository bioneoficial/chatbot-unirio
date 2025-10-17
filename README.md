# Medical WhatsApp Chatbot API

A Flask-based API for a medical chatbot that integrates with Twilio's WhatsApp API. This application provides a foundation for building a medical assistance chatbot that can be extended with more advanced features like symptom checking, medication information, and first aid guidance.

## Features

- WhatsApp message handling via Twilio
- Simple conversation flow (to be extended with medical ontology)
- Logging and error handling
- Ready for deployment
- Multi-language support (currently Portuguese and English)

## Prerequisites

- Python 3.8+
- Twilio account with WhatsApp Sandbox access
- ngrok (for local development)
- Basic understanding of REST APIs and webhooks

## Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd windsurf-project
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   - Create a new file called `.env` in the project root
   - Add the following variables:
     ```
     # Twilio Credentials
     TWILIO_ACCOUNT_SID=your_account_sid_here
     TWILIO_AUTH_TOKEN=your_auth_token_here
     TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886  # Example Twilio WhatsApp number
     
     # Server Configuration
     PORT=5000
     FLASK_ENV=development
     
     # Logging
     LOG_LEVEL=INFO
     ```
   - Replace the placeholder values with your actual Twilio credentials

5. **Run the application locally**
   ```bash
   python app.py
   ```
   The API will be available at `http://localhost:5000`

## Twilio WhatsApp Sandbox Setup

1. Go to [Twilio Console](https://www.twilio.com/console)
2. Navigate to WhatsApp Sandbox Settings
3. Note your Twilio WhatsApp number (should be something like `whatsapp:+14155238886`)
4. Set the webhook URL to your ngrok URL + `/webhook`
   - Example: `https://your-ngrok-url.ngrok.io/webhook`

## Testing Locally with ngrok

1. Start ngrok to expose your local server
   ```bash
   ngrok http 5000
   ```
2. Update your Twilio WhatsApp Sandbox settings with the ngrok URL
3. Send a WhatsApp message to your Twilio sandbox number
4. Check the application logs for incoming messages and responses

## Deployment

This application can be deployed to various platforms. Here's how to deploy to Heroku:

1. Install the Heroku CLI and login
   ```bash
   heroku login
   ```

2. Create a new Heroku app
   ```bash
   heroku create your-app-name
   ```

3. Set environment variables on Heroku
   ```bash
   heroku config:set TWILIO_ACCOUNT_SID=your_account_sid
   heroku config:set TWILIO_AUTH_TOKEN=your_auth_token
   heroku config:set TWILIO_WHATSAPP_NUMBER=your_twilio_whatsapp_number
   ```

4. Deploy your code
   ```bash
   git push heroku main
   ```

5. Update your Twilio WhatsApp Sandbox webhook URL to point to your Heroku app

## Extending the Bot

To add medical functionality:

1. Modify the `process_message` function in `app.py`
2. Add new message handlers for different intents
3. Integrate with your medical ontology (to be added later)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
   python app.py
   ```

4. **Set Up Ngrok for Local Development**
   ```bash
   ngrok http 5000
   ```

5. **Configure Twilio Webhook**
   - Go to Twilio Console -> Programmable Messaging -> Settings -> WhatsApp Sandbox Settings
   - Set the webhook URL to `https://your-ngrok-url.ngrok.io/webhook`
   - Add `/webhook` at the end of the URL

## API Endpoints

- `GET /` - Health check endpoint
- `POST /webhook` - Twilio webhook for incoming WhatsApp messages

## Environment Variables

- `TWILIO_ACCOUNT_SID` - Your Twilio Account SID
- `TWILIO_AUTH_TOKEN` - Your Twilio Auth Token
- `TWILIO_WHATSAPP_NUMBER` - Your Twilio WhatsApp number (format: whatsapp:+14155238886)
- `FLASK_ENV` - Environment (development/production)
- `PORT` - Port to run the server on (default: 5000)

## Next Steps

1. Replace the placeholder responses in `app.py` with your medical rules and ontology
2. Deploy to a cloud provider (e.g., Heroku, AWS, GCP)
3. Set up proper logging and monitoring
4. Implement authentication and rate limiting for production use
