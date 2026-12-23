
import os
import json

from dotenv import load_dotenv
from azure.servicebus import ServiceBusClient, ServiceBusMessage

load_dotenv()

CONNECTION_STRING = os.getenv("SERVICE_BUS_CONNECTION_STRING")
TOPIC_NAME = os.getenv("SERVICE_BUS_TOPIC", "order-events")

sample_order = {
    "orderId": "TEST-ORDER-001",
    "customerId": "CUST001",
    "totalAmount": 139.97,
    "status": "Pending"
}

if not CONNECTION_STRING:
    raise ValueError("Missing Service Bus connection string in .env")

try:
    with ServiceBusClient.from_connection_string(
        conn_str=CONNECTION_STRING
    ) as client:

        # Publish one message to the topic.
        with client.get_topic_sender(
            topic_name=TOPIC_NAME
        ) as sender:

            message = ServiceBusMessage(
                json.dumps(sample_order),
                content_type="application/json",
                subject="OrderSubmitted",
                message_id=sample_order["orderId"]
            )

            sender.send_messages(message)
            print("Message successfully published.")

        # Each subscription should receive its own copy.
        for subscription_name in [
            "payment",
            "inventory",
            "notifications"
        ]:
            print(f"\nChecking subscription: {subscription_name}")

            with client.get_subscription_receiver(
                topic_name=TOPIC_NAME,
                subscription_name=subscription_name,
                max_wait_time=5
            ) as receiver:

                messages = receiver.receive_messages(
                    max_message_count=1,
                    max_wait_time=5
                )

                if messages:
                    for received_message in messages:
                        body = b"".join(received_message.body)
                        print("Received:", body.decode("utf-8"))

                        receiver.complete_message(received_message)

                    print(f"{subscription_name}: PASSED")
                else:
                    print(f"{subscription_name}: NO MESSAGE RECEIVED")

except Exception as error:
    print("Service Bus test failed:")
    print(repr(error))
