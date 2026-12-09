'''Name: Marie Maruschke Ega
Course: CS230-6
Date: December 6, 2026
Dataset: uber_nyc_pickups_april2014_sample.xlsx
App URL: ---
Description: This is the final project of CS230. 
This Streamlit application explores Uber pickup demand in New York City. 
It investigates when pickup demand is highest, 
whether peak pickup hours differ between Uber bases, 
and how pickup locations change throughout different times of day.
LLM Used: ChatGPT
References: CS230 class examples for Pandas, Streamlit, Matplotlib, and PyDeck.
'''

import pandas as pd
import streamlit as st
import pydeck as pdk
import matplotlib.pyplot as plt

#Read Data
df = pd.read_excel("uber_nyc_pickups_april2014_sample.xlsx")

st.title("NYC Uber Pickup Demand Explorer")
st.write("This app explores where and when Uber pickup demand occurred in a sample of NYC Uber pickups from April 2014.")
st.write("This app is designed for an Uber operations manager who wants to understand when and where pickup demand is highest.")

df["Date/Time"] = pd.to_datetime(df["Date/Time"])
df["Date"] = df["Date/Time"].dt.date
df["Hour"] = df["Date/Time"].dt.hour

#Sidebar Filters
st.sidebar.header("Filters")

#Date Selection
selected_dates = st.sidebar.date_input(
    "Select a date range:",
    value=(df["Date"].min(), df["Date"].max()),
    min_value=df["Date"].min(),
    max_value=df["Date"].max()
)

# [INPUT_CHECK] AUGMENT
# AI originally assumed that the date range always 
# contained two dates. If the user selected only one date,
# selected_dates[1] did not exist and caused an
# IndexError: tuple index out of range.

#Code given by AI:

# filtered_df = df[
#     (df["Date"] >= selected_dates[0]) &
#     (df["Date"] <= selected_dates[1])
# ]

# My augmented version (using try / except): 
# Note: I also added another input check in case the dates are
# entered in the opposite order (this used an if statement). 
# If start_date is later than end_date, the code switches 
# them so the earlier date becomes the start date and the 
# later date becomes the end date.

try:
    start_date = selected_dates[0]
    end_date = selected_dates[1]

except IndexError:
    start_date = selected_dates[0]
    end_date = selected_dates[0]

if start_date > end_date:
    temporary_date = start_date
    start_date = end_date
    end_date = temporary_date

filtered_df = df[
    (df["Date"] >= start_date) &
    (df["Date"] <= end_date)
]

#List of Uber bases
base_options = []

for row in df.itertuples():
    if row.Base not in base_options:
        base_options.append(row.Base)

selected_bases = st.sidebar.multiselect(
    "Select Uber base(s):",
    base_options,
    default=base_options
)

#Filter data by date
if len(selected_bases) > 0:
    filtered_bases = filtered_df[
        filtered_df["Base"] == selected_bases[0]
    ]
    for i in range(1, len(selected_bases)):
        next_base = filtered_df[
            filtered_df["Base"] == selected_bases[i]
        ]
        filtered_bases = pd.concat(
            [filtered_bases, next_base]
        )
    filtered_df = filtered_bases
else:
    filtered_df = filtered_df[
        filtered_df["Base"] == ""
    ]

# [DICT_DRIVEN] AUGMENT
# AI originally created this dictionary with four time 
# periods. 
 
# Code given by AI: 
# times = {
#     "Morning": [5,6,7,8,9,10,11],
#     "Afternoon": [12,13,14,15,16],
#     "Evening": [17,18,19,20,21],
#     "Late Night": [22,23,0,1,2,3,4]
# }

# My augmented version:
# I added "All" because I wanted users to also be able to 
# view every hour of the day on the map. The dictionary
# drives both the radio button choices and which hours
# appear on the map. For instance, times["Morning"] returns
# [5,6,7,8,9,10,11].

#Filter data by time of day 
times = {
    "All": list(range(24)),
    "Morning":[5,6,7,8,9,10,11],
    "Afternoon":[12,13,14,15,16],
    "Evening":[17,18,19,20,21],
    "Late Night":[22,23,0,1,2,3,4]}
time_names = list(times.keys())
selected = st.sidebar.radio("Time of day (Map):", time_names)

# [REUSE_FUNC] IDENTIFY & EXPLAIN
# AI created this reusable function to count the amount
# of pickups by hour. selected_base has a default value of "All",
# so Question 1 can call count_by_hour(filtered_df) without
# specifying a base. Question 2 can reuse the same funtion
# and provide a base code.

# Starting to count at 0, the dictionary creates the hours 
# 0 - 23. The second loop goes through each pickup and adds
# 1 to the correct hour if it belongs to the requested base.

# For instance, if the data contains pickups at hours 9, 9,
# and 11. The count_by_hour(data) would include: 8:2 and 9:1.
# Previously I had a function that only accepted the data as
# a parameter, so Question 2 had to create a separate filtered
# DataFrame for each Uber base before calling the function.
# This version is more reusable because the default parameter
# lets the same function work for all bases or for one specific
# base without creating a separate function.

#Function to count pickups by hour
def count_by_hour(data, selected_base="All"):
    hour_counts = {}
    for hour in range(24):
        hour_counts[hour] = 0
    for row in data.itertuples():
        if selected_base == "All":
            hour_counts[row.Hour] += 1
        elif row.Base == selected_base:
            hour_counts[row.Hour] += 1
    return hour_counts

# [AI_REWRITE] REVISE / REWRITE
# Originally,  AI did not use a function to format the hours.
# The chart displayed the hours as regular numbers such as
# 1, 2, 3, 4, etc. I wanted the chart to be easier to read,
# so the AI then created a format_hour() function to display
# the hours in AM/PM format instead. AI created format_hour() 
# by first deciding the display hour and whether the time was 
# AM or PM, and then combining those values in one return statement.

# Code given by AI:
# def format_hour(hour):
#     if hour == 0:
#         display_hour = 12
#         period = "AM"
#     elif hour < 12:
#         display_hour = hour
#         period = "AM"
#     elif hour == 12:
#         display_hour = 12
#         period = "PM"
#     else:
#         display_hour = hour - 12
#         period = "PM"
#     return str(display_hour) + ":00 " + period
#
# My rewritten version:
# I simplified the function by returning the formatted time
# directly inside each condition. This removes the extra
# display_hour and period variables and makes the function
# shorter while giving the same results. For instance, hour 
# 0 returns "12:00 AM", hour 9 returns "9:00 AM", 
# and hour 17 returns "5:00 PM".

def format_hour(hour):
    if hour == 0:
        return "12:00 AM"
    elif hour < 12:
        return str(hour) + ":00 AM"
    elif hour == 12:
        return "12:00 PM"
    else:
        return str(hour - 12) + ":00 PM"

# [LIST_COMP] REVISE/REWRITE
# AI originally created the hour labels using an empty
# list, a for loop, and append().

#Code given by AI:
#hour_labels = []
#for hour in range(24):
#    hour_labels.append(format_hour(hour))

# My augmented version (using try / except): 
# I rewrote the code using a list comprehension. It goes
# through every hour from 0 to 23, sends each hour to
# format_hour(), and saves the formatted results in one list.
# For example, 0 becomes "12:00 AM" and 13 becomes "1:00 PM".

hour_labels = [
    format_hour(hour)
    for hour in range(24)
]

#Question 1
st.subheader("How does Uber pickup demand vary throughout the day?")

if len(filtered_df) == 0:
    st.warning("No pickups match the selected filters. Please select different options.")
else:
    hour_counts = count_by_hour(filtered_df)

    hours = []
    pickups = []

    for hour in hour_counts:
        hours.append(hour)
        pickups.append(hour_counts[hour])
    
    peak_pickups = max(hour_counts.values())

    peak_hours = []

    for hour in hour_counts:
        if hour_counts[hour] == peak_pickups:
            peak_hours.append(hour)
    
    #Bar Chart
    fig, axes = plt.subplots(figsize=(8, 4))
    
    axes.bar(
        hours,
        pickups,
        color="steelblue"
    )

    axes.set_xlabel("Hour of Day")
    axes.set_ylabel("Number of Pickups")
    axes.set_title("Uber Pickups by Hour of Day")
    axes.set_xticks(range(0, 24))
    
    hour_labels = []

    for hour in range(24):
        hour_labels.append(format_hour(hour))

    axes.set_xticklabels(
        hour_labels,
        rotation=90
    )

    st.pyplot(fig)

# AI originally assumed there would only be one peak hour.
# I augmented the code because two or more hours can have the
# same highest number of pickups. Instead of saving only one hour,
# I created peak_hours as a list and added every hour whose pickup
# count equals peak_pickups.

    if len(peak_hours) == 1:
        st.write(
            "The highest pickup demand occurs at",
            format_hour(peak_hours[0]),
            "with",
            peak_pickups,
            "pickups."
        )
    else:
        st.write(
            "The highest pickup demand occurs at",
            ", ".join(list(map(format_hour,peak_hours))),            
            "with",
            peak_pickups,
            "pickups at each hour."
        )

#Question 2
st.subheader("Does the busiest pickup hour differ between Uber bases?")

base_colors = {
    "B02512": "r",
    "B02598": "g",
    "B02617": "b",
    "B02682": "c",
    "B02764": "m"
}

if len(filtered_df) == 0:
    st.warning("No pickups match the selected filters. Please select different options.")
else:
    fig2, axes2 = plt.subplots(figsize=(8,4))

    #One line for each selected base
    for base in selected_bases:
        base_df = filtered_df[
            filtered_df["Base"] == base
        ]

        if len(base_df) > 0:
            base_hour_counts = count_by_hour(
                filtered_df,
                base
            )
            
            hours = []
            pickups = []
            
            for hour in base_hour_counts:
                hours.append(hour)
                pickups.append(base_hour_counts[hour])

            axes2.plot(
                hours,
                pickups,
                color=base_colors[base],
                marker="o",
                label=base
            )

    axes2.set_title("Hourly Pickup Demand by Uber Base")
    axes2.set_xlabel("Hour of Day")
    axes2.set_ylabel("Number of Pickups")
    axes2.set_xticks(range(0, 24))
    axes2.grid(axis="y")
    axes2.legend(title="Uber Base")

    axes2.set_xticklabels(
    hour_labels,
    rotation=90
    )

    st.pyplot(fig2)

    st.write("Busiest hour for each selected Uber base:")

    for base in selected_bases:
        base_df = filtered_df[
            filtered_df["Base"] == base
        ]

        if len(base_df) > 0:
            base_hour_counts = count_by_hour(
                filtered_df,
                base
            )
            base_peak_pickups = max(base_hour_counts.values())
            
            base_peak_hours = []

            for hour in base_hour_counts:
                if base_hour_counts[hour] == base_peak_pickups:
                    base_peak_hours.append(hour)

            if len(base_peak_hours) == 1:
                st.write(base, 
                "has its highest pickup demand at",
                format_hour(base_peak_hours[0]), 
                "with", 
                base_peak_pickups, 
                "pickups.")

            else:
                st.write(
                base,
                "has its highest pickup demand at",
                ", ".join(list(map(format_hour, base_peak_hours))),
                "with",
                base_peak_pickups,
                "pickups at each hour.")

# [LOOP_VS_PANDAS] IDENTIFY & EXPLAIN
# 
# This loop vs pandas answers the question how many 
# pickups does each Uber base have?
# First, the loop version creates a dictionary and counts
# the number of pickups for each base one row at a time.
# After that the Pandas groups the data by Base and counts the rows.
# The two results are then compared to make sure they match.

    # Loop and dictionary version
    base_counts_loop = {}
    for row in filtered_df.itertuples():
        if row.Base not in base_counts_loop:
            base_counts_loop[row.Base] = 0
        base_counts_loop[row.Base] += 1

    # Pandas version
    base_counts_pandas = (
        filtered_df
        .groupby("Base")
        .size()
        .to_dict()
    )

    #Verification of same results
    if base_counts_loop == base_counts_pandas:
        st.write("The loop and Pandas results match.")
    else:
        st.write("The loop and Pandas results do not match.")

#Question 3
st.subheader("How does the geographic pattern of Uber pickups change across different times of day?")

selected_hours = times[selected]

if selected == "All":
    time_filtered_df = filtered_df

else:
    time_filtered_df = filtered_df[
        filtered_df["Hour"] == selected_hours[0]
    ]

    for i in range(1, len(selected_hours)):
        next_hour = filtered_df[
            filtered_df["Hour"] == selected_hours[i]
        ]

        time_filtered_df = pd.concat(
            [time_filtered_df, next_hour]
        )

if selected == "All":
    st.write("Customized Map with Uber pickups from all hours of the day.")
else:
    st.write(
        "Customized Map with Uber pickups during the",
        selected,
        "time period."
    )

if len(time_filtered_df) == 0:
    st.warning(
        "No pickups match the selected filters. Please select different options."
    )

else: 
    #ViewState represents where map is focused.
    view_state = pdk.ViewState(
        latitude=time_filtered_df["Lat"].mean(),
        longitude=time_filtered_df["Lon"].mean(),
        zoom = 10,
        pitch = 0)

    #Scatterplot layer
    layer1 = pdk.Layer("ScatterplotLayer",
            data = time_filtered_df,
            get_position = "[Lon, Lat]",
            get_radius = 100,
            get_color = [255,0,0],
            pickable = True)

    tool_tip = {
            "html": "Uber Base:<br/> <b>{Base}</b><br/>Hour: <b>{Hour}</b>",
            "style": { 
                "backgroundColor": "steelblue",
                        "color": "white"
            }
    }

    map = pdk.Deck(
        map_style="light",
        initial_view_state=view_state,
        layers=[layer1],
        tooltip= tool_tip
    )

    st.pydeck_chart(map)

st.write(
    "Note: This dataset contains a sample of NYC Uber pickups "
    "from April 2014, so the results represent this sample and "
    "should not be interpreted as current Uber demand."
)
