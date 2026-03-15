import models.location as loc
from models.customer import Customer
from models.package import Package
from models.route import Route
from datetime import datetime, timedelta

# ===== Package =====

VALID_START_LOCATION = loc.Location.BRISBANE
VALID_END_LOCATION = loc.Location.SYDNEY
VALID_WEIGHT = 100
VALID_CUSTOMER_INFO = Customer(name="Alice Smith", email="alice@example.com")

# ===== Route =====

VALID_STOPS = list((VALID_START_LOCATION, VALID_END_LOCATION, loc.Location.ALICE_SPRINGS))
VALID_DEPARTURE_TIME = datetime.now() + timedelta(days=1)
VALID_PACKAGE = Package(VALID_START_LOCATION, VALID_END_LOCATION, VALID_WEIGHT, VALID_CUSTOMER_INFO)
VALID_PACKAGE_OTHER = Package(VALID_START_LOCATION, VALID_END_LOCATION, 80, VALID_CUSTOMER_INFO)
VALID_ROUTE = Route(VALID_STOPS, VALID_DEPARTURE_TIME)
