import http.server
import socketserver
import json
import urllib.request
from twilio.rest import Client

# --- CONFIG ---
ACCOUNT_SID = "YOUR_SID_HERE"
AUTH_TOKEN = "YOUR_TOKEN_HERE"
TWILIO_NUMBER = "+15755776593"
PORT = 5000

class SafetyServer(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/send_sos':
            content_length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(content_length))
            contacts = data.get('contacts', [])

            try:
                # 1. Get Location
                with urllib.request.urlopen("https://ipwho.is/") as url:
                    loc = json.loads(url.read().decode())
                lat, lon = loc['latitude'], loc['longitude']
                map_url = f"https://www.google.com/maps?q={lat},{lon}"
                
                client = Client(ACCOUNT_SID, AUTH_TOKEN)
                
                for person in contacts:
                    phone = person['phone']
                    # 2. Send SMS
                    client.messages.create(
                        body=f"🚨 EMERGENCY ALERT! I need help. My location: {map_url}",
                        from_=TWILIO_NUMBER, to=phone
                    )
                    # 3. Trigger Voice Call
                    client.calls.create(
                        twiml=f'<Response><Say voice="alice">Emergency! Please check your messages for a location link immediately.</Say></Response>',
                        from_=TWILIO_NUMBER, to=phone
                    )

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"status": "success", "lat": lat, "lon": lon}).encode())
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(str(e).encode())

with socketserver.TCPServer(("", PORT), SafetyServer) as httpd:
    print(f"🚀 Attractive Safety Dashboard running at http://localhost:{PORT}")
    httpd.serve_forever()