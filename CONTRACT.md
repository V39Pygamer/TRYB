# SmartTailor shared contract

## CSV storage

All application CSV files live in `data/`. Their headers and order are:

- `customers.csv`: `customer_id,name,phone,address,active`
- `measurements.csv`: `measurement_id,customer_id,clothing_type,chest,waist,shoulder,sleeve,length,measurement_date`
- `orders.csv`: `order_id,customer_id,measurement_id,clothing_type,fabric,requirements,total_amount,order_date,delivery_date,actual_delivery_date,status,tailor_name`
- `payments.csv`: `payment_id,order_id,amount,payment_date,payment_type`

CSV values are strings; keep phone numbers as text and use an empty string for missing values. `storage.initialize_files()` creates only missing files. Rewrites validate complete rows, write a temporary file, and replace the destination only after the write succeeds.

## Storage API

- `read_data(filename)` returns a list of row dictionaries.
- `write_data(filename, records)` replaces a CSV after validating its rows.
- `append_data(filename, record)` appends one validated row.
- `search_order(order_id)` returns a matching row or `None`.
- `search_orders_by_customer(customer_id)` returns matching orders.
- `daily_orders(date)` filters by `order_date`.
- `daily_deliveries(date)` filters by `actual_delivery_date`.

Pass bare CSV filenames to the storage API. Storage does not import customer, order, or analytics modules. The Data menu reads measurement history directly from `measurements.csv`.

## Run and test

Run `python -m unittest discover -s tests` to test storage using temporary files. Run `python main.py`; Data (4) and Exit (5) are available now, and choices 1-3 load `customers.py`, `orders.py`, and `analytics.py` when those modules are added. Choose Back (0) to return to the main menu.

The CSVs in `sample_data/` are synthetic fixtures. Copy them into `data/` manually when you want to try the example session; application startup never seeds or overwrites existing data.
