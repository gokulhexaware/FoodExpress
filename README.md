
==============================================================
   FOODEXPRESS  -  FOOD DELIVERY PLATFORM
   Hexaware Python Incremental Capstone Project
==============================================================
 
A console based food delivery system for Urban Bite Technologies.
It connects customers, restaurants and delivery riders, and handles
orders, rider dispatch, restaurant queue limits, payments, reports
and concurrent processing.
 
Built with:   Python 3.13
Database:     Microsoft SQL Server Express (localhost\SQLEXPRESS)
Connectivity: pyodbc with Windows Authentication
Editor:       VS Code
 
 
--------------------------------------------------------------
 WHAT IS INSIDE
--------------------------------------------------------------
 
 Sprint 1   Database design and setup
            ER diagram, 6 tables, keys and constraints,
            sample data (210 orders and 420 order items),
            constraint verification script.
 
 Sprint 2   Python entity classes
            Person (abstract), Customer, Rider, Restaurant,
            MenuItem, Order, OrderItem with business rules,
            inheritance, polymorphism and a console demo.
 
 Sprint 3   Services, exceptions, reports and concurrency
            6 service interfaces (30 methods), 7 custom
            exceptions, ReportGenerator with 6 reports,
            in-memory services, 4 concurrency scenarios.
 
 Sprint 4   Database connectivity and final application
            PropertyUtil, DBConnection, DatabaseContext,
            SQL Server services with transactions, the
            interactive MainModule menu and unit tests.
 
 
--------------------------------------------------------------
 PROJECT STRUCTURE
--------------------------------------------------------------
 
 FoodExpress
 |
 |-- database      01_create_tables.sql
 |                 02_insert_sample_data.sql
 |                 03_verify_constraints.sql
 |
 |-- entity        person, customer, rider, restaurant,
 |                 menu_item, order, order_item, location
 |
 |-- dao           6 interfaces (i_*_service.py)
 |                 6 SQL Server services
 |                 database_context, report_generator,
 |                 dispatch, payment and delivery monitor
 |                 services, in-memory services
 |
 |-- exception     food_express_errors.py
 |
 |-- util          property_util.py, db_connection.py
 |
 |-- main          main_module.py        (the application)
 |                 entity_demo.py        (Sprint 2 demo)
 |                 sprint3_demo.py       (Sprint 3 demo)
 |                 concurrency_demo.py
 |
 |-- tests         unit tests and tests/integration
 |
 |-- docs          diagrams, sprint documents, demo script,
 |                 test evidence, git commands
 |
 |-- db.properties
 |-- requirements.txt
 |-- README.txt
 
 
--------------------------------------------------------------
 DIAGRAMS
--------------------------------------------------------------
 
 docs/diagrams/er_simple.png      simple ER diagram
 docs/diagrams/er_sprint1.png     Sprint 1 ER diagram with columns
 docs/diagrams/class_entities.png entity class diagram
 docs/diagrams/class_services.png service class diagram
 
 
--------------------------------------------------------------
 STEP 1 :  SET UP PYTHON  (PowerShell)
--------------------------------------------------------------
 
    cd FoodExpress
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
 
 If PowerShell blocks the activation, run this once and try again:
 
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
 
 You also need a Microsoft ODBC driver for SQL Server
 (ODBC Driver 17 or 18). To see what is installed:
 
    python -c "import pyodbc; print(pyodbc.drivers())"
 
 
--------------------------------------------------------------
 STEP 2 :  CREATE THE DATABASE
--------------------------------------------------------------
 
 Run the three scripts in this order:
 
    sqlcmd -S localhost\SQLEXPRESS -E -i database\01_create_tables.sql
    sqlcmd -S localhost\SQLEXPRESS -E -i database\02_insert_sample_data.sql
    sqlcmd -S localhost\SQLEXPRESS -E -i database\03_verify_constraints.sql -W
 
 You can also open each file in SSMS and press Execute.
 
 01  creates FoodExpressDB and the 6 tables
 02  loads the sample data (safe to run again to reset data)
 03  tests every constraint, all 24 checks should show PASS
 
 Expected rows after step 02:
 
    Customer 12      Restaurant 10     MenuItem 50
    Rider 12         Order 210         OrderItem 420
 
 
--------------------------------------------------------------
 STEP 3 :  CHECK THE SETTINGS
--------------------------------------------------------------
 
 File: db.properties
 
    hostname=localhost\SQLEXPRESS
    dbname=FoodExpressDB
    username=
    password=
    port=
    driver=
    max_delivery_minutes=60
    idle_minutes=30
 
 Username and password stay empty for Windows Authentication.
 Leave driver empty and the newest installed SQL Server ODBC
 driver is picked automatically. No password is stored in code.
 
 
--------------------------------------------------------------
 STEP 4 :  RUN THE PROJECT
--------------------------------------------------------------
 
 Always run from inside the FoodExpress folder.
 
    python -m main.main_module      the full application
    python -m main.entity_demo      Sprint 2 demo, no database
    python -m main.sprint3_demo     Sprint 3 demo, no database
 
 
--------------------------------------------------------------
 THE MAIN MENU
--------------------------------------------------------------
 
    1   Customer operations
    2   Restaurant operations
    3   Menu item operations
    4   Rider operations
    5   Order operations
    6   Order item operations
    7   Domain operations
    8   Reports
    9   Concurrency demonstrations
    0   Exit
 
 Options 1 to 6 each offer: get by id, get all, add, update
 and delete (30 database methods in total).
 
 Domain operations (7)
    place order, checkout and payment, assign a rider,
    auto assign the nearest rider, mark delivered,
    calculate order total, restaurant queue and capacity,
    update menu price, customer order history, order item
    subtotal, delivery timeout check, change rider status.
 
 Reports (8)
    top selling items, busiest restaurants, average delivery
    time, idle riders, revenue by restaurant, frequent customers.
 
 Concurrency (9)  each prints BEFORE and AFTER timestamps
    parallel rider matching, multi restaurant order fan-out,
    delivery ETA recalculation, restaurant dashboard load.
 
 Wrong input never crashes the program. Every error is shown
 as a clear message and the menu continues.
 
 
--------------------------------------------------------------
 CUSTOM EXCEPTIONS
--------------------------------------------------------------
 
 EmptyOrderError              order with zero items
 RestaurantAtCapacityError    restaurant queue is full
 RiderUnavailableError        rider is not available
 InvalidMenuItemError         item belongs to another restaurant
 OrderNotFoundError           order id does not exist
 PaymentDeclinedError         payment failed at checkout
 DeliveryTimeoutError         order undelivered past the limit
 
 Two helper classes are also present: FoodExpressError (the
 base class) and DataAccessError (wraps database errors).
 
 
--------------------------------------------------------------
 RUN THE TESTS
--------------------------------------------------------------
 
 Unit tests (no database needed):
 
    python -m unittest discover -s tests -t . -v
    python -m pytest tests -v
 
 Integration tests (real SQL Server):
 
    $env:FOODEXPRESS_INTEGRATION = "1"
    python -m unittest tests.integration.test_sqlserver_integration -v
    Remove-Item Env:FOODEXPRESS_INTEGRATION
 
 72 tests in total: 65 unit tests that run offline using
 mocks, and 7 integration tests that are skipped unless the
 variable above is set. They cover TC01 to TC10, every custom
 exception, reports, empty lists, boundary values, commit and
 rollback behaviour and the connection string.
 
 
--------------------------------------------------------------
 TRY THESE QUICK EXAMPLES
--------------------------------------------------------------
 
 Place an order       7 > 1   customer 1, restaurant 1, items 1:2,2:1
 Empty order          7 > 1   leave the items blank
 Restaurant full      7 > 1   customer 1, restaurant 10, items 46:1
 Wrong item           7 > 1   customer 1, restaurant 1, items 46:1
 Payment accepted     card 4111111111111111
 Payment declined     card 1234
 Busy rider           7 > 3   order id, rider 1
 
 
--------------------------------------------------------------
 DESIGN NOTES
--------------------------------------------------------------
 
 - Every SQL statement uses ? parameters, never string joining.
 - Multi step work (place order, assign rider, mark delivered,
   delete order) runs in one transaction. It is fully saved or
   fully rolled back.
 - A rider becomes Busy when an order is assigned and becomes
   Available again when the order is delivered or cancelled.
 - Restaurant queue size is counted from orders with status
   Placed, Confirmed or Assigned.
 - Order statuses: Placed, PendingPayment, Confirmed, Assigned,
   Delivered, Cancelled.
 - Rider statuses: Available, Busy, Offline.
 - The case study tables have no delivered time or available
   since column, so the average delivery time and idle rider
   reports use times recorded while the program is running.
 - Payment is simulated. A card is accepted when it has 16
   digits and does not end in 0000.
 - Extra database checks added: allowed values for rider and
   order status, capacity not negative, total not negative.
 
 
--------------------------------------------------------------
 IF SOMETHING GOES WRONG
--------------------------------------------------------------
 
 Could not connect
    Check that SQL Server (SQLEXPRESS) is running in Services
    and that hostname in db.properties is correct.
 
 Data source name not found
    Install the Microsoft ODBC Driver 17 or 18 for SQL Server.
 
 Invalid object name
    Run the three database scripts again in order.
 
 Import errors
    Run commands from the FoodExpress folder and use
    python -m main.main_module, not python main_module.py.
 
 
--------------------------------------------------------------
 MORE DOCUMENTS  (folder docs)
--------------------------------------------------------------
 
 Sprint1_Database.md       Sprint2_Entities.md
 Sprint3_Services.md       Sprint4_Integration.md
 Requirement_Checklist.md  Test_Evidence.md
 Demo_Script.md            Git_Commands.md
 
 