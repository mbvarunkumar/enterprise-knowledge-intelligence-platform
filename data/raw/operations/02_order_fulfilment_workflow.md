# Order Fulfilment Workflow
**Document ID:** OPS-002 | **Owner:** Business Operations

## Overview
This workflow describes how a confirmed customer order moves from validation to dispatch and delivery confirmation.

## 1. Order validation
The order management team checks that the order has a valid customer reference, deliverable items, confirmed pricing and an accepted payment or credit status. Incomplete orders are placed on hold with a reason.

## 2. Inventory allocation
The warehouse system checks available inventory. Available stock is reserved against the order. If stock is insufficient, the order is marked as backordered and the customer support team receives an expected replenishment date when available.

## 3. Pick and pack
Warehouse staff pick items using the approved picking list. A second check confirms item code and quantity before packing. Fragile or temperature-sensitive items follow their special handling instructions.

## 4. Dispatch
The dispatch team records the carrier, tracking reference, package count and dispatch timestamp. The customer receives a dispatch notification when the carrier confirms collection.

## 5. Delivery confirmation
The carrier's delivery event is matched to the order. Exceptions such as failed delivery, damaged goods or an incorrect address are routed to the operations exception queue.

## 6. Returns
A return requires a case reference and reason code. Returned goods are inspected before inventory is updated or a refund decision is made.

## Key controls
Do not mark an order as dispatched before carrier collection is confirmed. Do not release a backordered item without a new inventory allocation.
