import json
import logging
import os

from azure.servicebus import ServiceBusClient, ServiceBusMessage
from dotenv import load_dotenv

# Load local .env settings during development.
# Azure Function App settings take precedence in Azure.
load_dotenv()

logger = logging.getLogger(__name__)


def send_order_event(order):
    """
    Publish an order event to the order-events Service Bus topic.

    Works with:
    - Local Azure Service Bus emulator
    - Azure Service Bus namespace
    """

    connection_string = os.getenv("SERVICE_BUS_CONNECTION_STRING")
    topic_name = os.getenv("SERVICE_BUS_TOPIC", "order-events")

    if not connection_string:
        raise ValueError(
            "SERVICE_BUS_CONNECTION_STRING is not configured."
        )

    order_id = order.get("orderId") or order.get("order_id")

    if not order_id:
        raise ValueError("Order is missing orderId.")

    message_body = json.dumps(order, default=str)

    message = ServiceBusMessage(
        body=message_body,
        content_type="application/json",
        subject="OrderSubmitted",
        message_id=str(order_id)
    )

    try:
        with ServiceBusClient.from_connection_string(
            conn_str=connection_string
        ) as client:

            with client.get_topic_sender(
                topic_name=topic_name
            ) as sender:

                sender.send_messages(message)

        logger.info(
            "Order event published successfully. Order ID: %s",
            order_id
        )

        return {
            "status": "success",
            "orderId": str(order_id),
            "topic": topic_name
        }

    except Exception:
        logger.exception(
            "Failed to publish order event. Order ID: %s",
            order_id
        )
        raise
