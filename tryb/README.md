# TRYB

A menu-driven CLI application for managing a tailoring shop. It uses only the
Python standard library and stores records as CSV files.

## Customer App

```bash
python3 main.py
```

## Staff / Backend CLI

Run this in a separate terminal:

```bash
python3 backend.py
```

The backend CLI provides customer management, order management, analytics,
alerts, alterations, and feedback administration.

Demo mode sets every estimated delivery date to today and immediately marks
new orders as `Delivered`, so feedback, alterations, and receipts can be tested
right away. Staff can change an order status in the backend. Tracking stages
are `Received`, `Cutting`, `Stitching`, `Ready`, and `Delivered`, with
`Cancelled` shown separately. The customer app displays progress as a timeline
and percentage.

The `data` folder and CSV files are created automatically on the first run.

## Python Files

| File | Responsibility |
|---|---|
| `A_data.py` | CSV storage, screen formatting, input helpers, and unique IDs |
| `B_customers.py` | Customer records and measurement history |
| `C_orders.py` | Orders, stitching charges, status, billing, and receipts |
| `D_analytics.py` | Reports and analytics |
| `E_services.py` | Alterations, delivery alerts, and feedback |
| `main.py` | Customer-facing CLI menu |
| `backend.py` | Separate staff CLI for accessing and managing all shop data |

Run the application from the project folder. The modules find the data folder
relative to `A_data.py`, so no machine-specific absolute path is required.
