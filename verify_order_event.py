
import os
import json

from dotenv import load_dotenv
from azure.servicebus import ServiceBusClient

load_dotenv()

CONNECTION_STRING = os.getenv("SERVICE_BUS_CONNECTION_STRING")
TOPIC_NAME = os.getenv("SERVICE_BUS_TOPIC", "order-events")

if not CONNECTION_STRING:
    raise ValueError("Missing Service Bus connection string")

expected_order_id = input("Enter the order ID returned by F2: ").strip()

subscriptions = ["payment", "inventory", "notifications"]

with ServiceBusClient.from_connection_string(
    conn_str=CONNECTION_STRING
) as client:

    for subscription_name in subscriptions:
        print(f"\nChecking {subscription_name} subscription...")

        found = False

        with client.get_subscription_receiver(
            topic_name=TOPIC_NAME,
            subscription_name=subscription_name,
            max_wait_time=10
        ) as receiver:

            messages = receiver.receive_messages(
                max_message_count=20,
                max_wait_time=10
            )

            for message in messages:
                body = b"".join(message.body).decode("utf-8")
                event = json.loads(body)

                if event.get("orderId") == expected_order_id:
                    print("Matching order event found!")
                    print(json.dumps(event, indent=4))

                    receiver.complete_message(message)
                    found = True
                else:
                    # Leave unrelated messages available.
                    receiver.abandon_message(message)

        if found:
            print(f"{subscription_name}: PASSED")
        else:
            print(f"{subscription_name}: ORDER EVENT NOT FOUND")
