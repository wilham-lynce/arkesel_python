"""Try the client without spending credit: sandbox messages are free.

Run with ARKESEL_API_KEY set and a real number in international format.
"""

from arkesel_python import ArkeselAPIError, ArkeselClient

client = ArkeselClient()

try:
    print(client.get_balance())
    print(client.send_sms("Test", "Hello from arkesel_python",
                          ["233XXXXXXXXX"], sandbox=True))
except ArkeselAPIError as error:
    print("Arkesel said:", error.status_code, error.message)
