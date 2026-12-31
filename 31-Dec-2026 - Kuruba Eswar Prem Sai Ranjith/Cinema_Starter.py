import pandas as pd
import random

rng = random.Random(42)
genres = ["Comedy", "Drama", "Action", "Thriller", "Family"]
cities = ["Hyderabad", "Pune", "Mumbai", "Delhi", "Chennai",
          "Kochi", "Jaipur", "Kolkata", "Bengaluru", "Surat"]
slots = ["MORNING", "AFTERNOON", "EVENING", "NIGHT"]
capacity = pd.Series({"A": 150, "B": 120, "C": 90, "D": 60})

films = pd.DataFrame({
    "FilmID": [f"F{i:04d}" for i in range(1, 2001)],
    "Title": [f"Film {i:04d}" for i in range(1, 2001)],
    "Genre": rng.choices(genres, k=2000),
    "Minutes": [rng.randint(80, 165) for _ in range(2000)]
})

rows = []
for i in range(10000):
    screen = "ABCD"[(i // 4) % 4]
    rows.append([
        i + 1, f"2026-01-{1 + i // 400:02d}",
        f"F{rng.randint(1, 1800):04d}", cities[(i // 40) % 10],
        screen, slots[i % 4], rng.randint(0, int(capacity[screen])),
        rng.choice([120, 150, 180, 200, 250]),
        rng.choice(["GOOD", "FAIR", "EXCELLENT", None])
    ])

columns = ["ShowID", "Date", "FilmID", "City", "Screen",
           "Slot", "Tickets", "Price", "Rating"]
jan = pd.DataFrame(rows, columns=columns)
print(films.shape, jan.shape)

print(capacity.loc["C"])

print(jan.iloc[-5:])

short_comedies = films[(films["Genre"] == "Comedy") & (films["Minutes"] < 100)]
print(short_comedies.sort_values("Minutes").head(10))

films["Length"] = films["Minutes"].apply(lambda m: "Long" if m >= 120 else "Standard")
print(films.head(10))

types = {name: "string" for name in columns}
types["ShowID"] = "int32"
raw = pd.read_csv("Screenings.csv", dtype=types, na_values=["?", "-"])
print(raw.shape)

print(raw.head())
print(raw.tail())
raw.info()
print(raw.dtypes)

missing_raw = raw.isna().sum()
print(missing_raw)
print(missing_raw.idxmax(), f"({missing_raw.max()})")


print(raw["Screen"].unique())
print(raw["Slot"].unique())
print(raw["Rating"].unique())


dups = raw[raw.duplicated(keep=False)]
print(len(dups))
print(dups.sort_values("ShowID").head(10))

raw_dedup = raw.drop_duplicates()
print(raw_dedup.shape)


shows = pd.concat([jan, raw_dedup], ignore_index=True)
print(shows.shape)
print(shows["ShowID"].is_unique)

shows["City"] = shows["City"].str.strip().str.title()
for col in ["FilmID", "Screen", "Slot", "Rating"]:
    shows[col] = shows[col].str.strip().str.upper()

shows["Slot"] = shows["Slot"].replace({
    "AM": "MORNING",
    "PM": "AFTERNOON",
    "EVE": "EVENING"
})

shows["Rating"] = shows["Rating"].replace("", pd.NA).fillna("UNKNOWN")

print(shows[["Tickets", "Price", "Date"]].isna().sum())

shows["Tickets"] = pd.to_numeric(shows["Tickets"], errors="coerce")
shows["Price"] = pd.to_numeric(shows["Price"], errors="coerce")
shows["Date"] = pd.to_datetime(shows["Date"], errors="coerce")

print(shows[["Tickets", "Price", "Date"]].isna().sum())

clean = shows.dropna(subset=["FilmID", "Date", "Tickets", "Price"]).copy()
print(len(clean))

clean["Tickets"] = clean["Tickets"].astype(int)
clean["Price"] = clean["Price"].astype(int)
print(len(clean), clean[["Tickets", "Price"]].dtypes.to_dict())

clean["Capacity"] = clean["Screen"].map(capacity)
print(len(clean))

clean = clean[
    (clean["Tickets"] >= 0)
    & (clean["Tickets"] <= clean["Capacity"])
    & (clean["Price"] > 0)
]
print(len(clean))

clean = clean.reset_index(drop=True)
print(clean.shape)

left_join = pd.merge(clean, films, on="FilmID", how="left", indicator=True)
unknown_films = left_join[left_join["_merge"] == "left_only"]

print(unknown_films["FilmID"].value_counts())


right_join = pd.merge(clean, films, on="FilmID", how="right", indicator=True)
no_screenings = right_join[right_join["_merge"] == "right_only"]
print(len(no_screenings))
print(no_screenings[["FilmID", "Title"]].to_string(index=False))


outer_join = pd.merge(clean, films, on="FilmID", how="outer", indicator=True)

print(outer_join["_merge"].value_counts())


report = pd.merge(clean, films, on="FilmID", how="inner")
print("report shape:", report.shape)

report["Revenue"] = report["Tickets"] * report["Price"]
report["OccupancyPct"] = (report["Tickets"] / report["Capacity"]) * 100


hyd_evening = report[
    (report["City"] == "Hyderabad")
    & (report["Slot"] == "EVENING")
    & (report["OccupancyPct"] >= 90)
]
print(
    hyd_evening.sort_values("Revenue", ascending=False)
    .head(10)[["ShowID", "Date", "Title", "Tickets", "Price", "OccupancyPct", "Revenue"]]
)


film_summary = (
    report.groupby(["FilmID", "Title"], as_index=False)
    .agg(
        Shows=("ShowID", "count"),
        TotalTickets=("Tickets", "sum"),
        TotalRevenue=("Revenue", "sum")
    )
    .sort_values("TotalRevenue", ascending=False)
)
print(film_summary.head(5))

city_genre = report.groupby(["City", "Genre"], as_index=False).agg(
    TotalRevenue=("Revenue", "sum"),
    AvgOccupancyPct=("OccupancyPct", "mean")
)
city_genre["AvgOccupancyPct"] = city_genre["AvgOccupancyPct"].round(2)
print(city_genre)

report["CityTotalRevenue"] = report.groupby("City")["Revenue"].transform("sum")
print(len(report))
print(report[["ShowID", "City", "Revenue", "CityTotalRevenue"]].head(10))

slot_summary = report.groupby("Slot", as_index=False).agg(
    TotalTickets=("Tickets", "sum"),
    TotalRevenue=("Revenue", "sum")
)
slot_summary["TicketRank"] = slot_summary["TotalTickets"].rank(method="min", ascending=False).astype(int)
slot_summary["RevenueRank"] = slot_summary["TotalRevenue"].rank(method="min", ascending=False).astype(int)
slot_summary = slot_summary.sort_values("TicketRank")
print(slot_summary)

busiest_slot = slot_summary.loc[slot_summary["TicketRank"] == 1, "Slot"].iloc[0]
top_rev_slot = slot_summary.loc[slot_summary["RevenueRank"] == 1, "Slot"].iloc[0]
print(busiest_slot == top_rev_slot)


print(report["Tickets"].sum())
print(report["Revenue"].sum())

pivot = pd.pivot_table(
    report,
    index="City",
    columns="Slot",
    values="Revenue",
    aggfunc="sum",
    fill_value=0
)
print(pivot.shape)
print(pivot)

melted = pivot.reset_index().melt(
    id_vars="City",
    var_name="Slot",
    value_name="Revenue"
)
print(melted.shape)
print(melted.head(10))


total_report = report["Revenue"].sum()
total_pivot = pivot.sum().sum()
total_melted = melted["Revenue"].sum()
print(total_report)
print(total_pivot)
print(total_melted)
print(total_report == total_pivot == total_melted)

report.to_csv("MatchedShows.csv", index=False)
melted.to_csv("CitySlotRevenue.csv", index=False)