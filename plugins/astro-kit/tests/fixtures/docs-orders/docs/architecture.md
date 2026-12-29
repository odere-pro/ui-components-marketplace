---
title: Architecture
description: "How an order goes from the file to the total."
---

# Architecture

A reader takes the orders from a file. A second part adds up each order, and a third part prints it.

## Reader

The reader stops at a row with no price. It names the row.

## Total

The total has whole cents, so no rounding changes it.
