import random
import pandas as pd

# Number of customers to simulate
customer_count = 20

# Set the random seed for reproducibility. 
random.seed(5)

# 1. DISTRIBUTIONS
arrival = pd.DataFrame({
    "Interarrival Time": [1, 2, 3, 4, 5, 6, 7, 8],
    "Probability":       [0.125] * 8,
})

service = pd.DataFrame({
    "Service Time": [1, 2, 3, 4, 5, 6],
    "Probability":  [0.10, 0.20, 0.30, 0.25, 0.10, 0.05],
})

print("Interarrival distribution:")
print(arrival)
print()
print("Service distribution:")
print(service)
print()


# 2. CUMULATIVE PROBABILITY
arrival["Cumulative"] = arrival["Probability"].cumsum()
service["Cumulative"] = service["Probability"].cumsum()


# 3. SEGMENTS
arrival["Segments"] = (arrival["Cumulative"] * 1000).round()
service["Segments"] = (service["Cumulative"] * 1000).round()

print("Arrival table with Cumulative and Segments:")
print(arrival)
print()
print("Service table with Cumulative and Segments:")
print(service)
print()

#------------------------------------------------------------------------------


# 4. RANDOM VALUE GENERATORS
def get_random_ia_time():
    digits = random.randint(0, 999)
    if digits == 0:
        digits = 1000

    for i in range(arrival.shape[0]):
        previous = 0 if i == 0 else arrival["Segments"].iloc[i - 1]
        current = arrival["Segments"].iloc[i]
        if digits > previous and digits <= current:
            return arrival["Interarrival Time"].iloc[i]


def get_random_service_time():
    digits = random.randint(0, 999)
    if digits == 0:
        digits = 1000

    for i in range(service.shape[0]):
        previous = 0 if i == 0 else service["Segments"].iloc[i - 1]
        current = service["Segments"].iloc[i]
        if digits > previous and digits <= current:
            return service["Service Time"].iloc[i]

# 5. EMPTY SIMULATION TABLE
# One row will be added per customer. The columns are:
table = pd.DataFrame(columns=["Customer", "Interarrival Time",
                              "Arrival Time", "Service Time",
                              "Time Service Begins",
                              "Time Service Ends",
                              "Waiting Time in Queue",
                              "Time Customer in System",
                              "Idle Time of Server"])


# 6. MAIN SIMULATION LOOP
for i in range(customer_count):
    previous_row = table.iloc[i - 1] if i > 0 else None

    # Interarrival time
    ia = None if previous_row is None else get_random_ia_time()

    # Arrival time
    arrival_time = 0 if previous_row is None else ia + previous_row["Arrival Time"]

    # Service time
    service_time = get_random_service_time()

    # Time service begins
    service_begins = arrival_time
    if previous_row is not None and previous_row["Time Service Ends"] > arrival_time:
        service_begins = previous_row["Time Service Ends"]

    # Remaining calculations
    service_ends = service_begins + service_time
    waiting_time = service_begins - arrival_time
    total_time = waiting_time + service_time
    idle_time = 0 if previous_row is None else service_begins - previous_row["Time Service Ends"]

    my_customer = {"Customer": i + 1,
                   "Interarrival Time": ia,
                   "Arrival Time": arrival_time,
                   "Service Time": service_time,
                   "Time Service Begins": service_begins,
                   "Time Service Ends": service_ends,
                   "Waiting Time in Queue": waiting_time,
                   "Time Customer in System": total_time,
                   "Idle Time of Server": idle_time}

    my_customer = pd.DataFrame(my_customer, index=[i])
    table = my_customer if i == 0 else pd.concat([table, my_customer])

# The first interarrival is empty (None), which makes the column
# show as decimals (8.0). Int64 keeps whole numbers and a blank <NA>.
table["Interarrival Time"] = table["Interarrival Time"].astype("Int64")



# 7. SHOW THE TABLE AND SAVE TO EXCEL
print("=" * 60)
print("SIMULATION TABLE")
print("=" * 60)
print(table.to_string())
print()

table.to_excel("result.xlsx")
print("Table saved to result.xlsx")
print()


# 8. PERFORMANCE MEASURES
waiting_time = table["Waiting Time in Queue"]
idle_time = table["Idle Time of Server"]
number_who_wait = waiting_time[waiting_time > 0].count()

print("=" * 60)
print("PERFORMANCE MEASURES")
print("=" * 60)

print("Average waiting time:",
        waiting_time.sum() / customer_count)

print("Probability of waiting:",
        number_who_wait / customer_count)

if number_who_wait > 0:
    print("Average waiting time of those who wait:",
            waiting_time.sum() / number_who_wait)
else:
    print("Average waiting time of those who wait: 0 (nobody waited)")

print("Average time customers spend in system:",
        table["Time Customer in System"].sum() / customer_count)

print("Average service time:",
        table["Service Time"].sum() / customer_count)

print("Average time between arrivals:",
        table["Interarrival Time"].sum() / (customer_count - 1))

print("Average idle time of server:",
        idle_time.sum() / customer_count)

print("Total idle time of server:",
        idle_time.sum())

total_simulation_time = table["Time Service Ends"].iloc[-1]

print("Probability of idle server:",
        idle_time.sum() / total_simulation_time)

print("Total Simulation Time:", total_simulation_time)