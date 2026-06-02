from twilio.rest import Client


class SMSNotifier:
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        self._client = Client(account_sid, auth_token)
        self._from = from_number

    def send(self, to_numbers: list[str], message: str):
        for number in to_numbers:
            self._client.messages.create(body=message, from_=self._from, to=number)
            print(f"  SMS sent to {number}")
