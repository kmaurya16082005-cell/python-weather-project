import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime

st.set_page_config(
    page_title="Weather Forecast",
    page_icon="🌤️",
    layout="wide"
)

st.title("🌤️ Weather Forecast Website")
st.write("Live Weather and Data Analysis using Python")

def get_weather(city):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"

    geo_response = requests.get(
        geo_url,
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        },
        timeout=15
    )
    geo_response.raise_for_status()

    places = geo_response.json().get("results", [])

    if not places:
        return None, None

    place = places[0]

    weather_url = "https://api.open-meteo.com/v1/forecast"

    weather_response = requests.get(
        weather_url,
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "temperature_2m,"
                "relative_humidity_2m,"
                "apparent_temperature,"
                "wind_speed_10m,"
                "weather_code"
            ),
            "daily": (
                "weather_code,"
                "temperature_2m_max,"
                "temperature_2m_min"
            ),
            "forecast_days": 5,
            "timezone": "auto"
        },
        timeout=15
    )

    weather_response.raise_for_status()

    return place, weather_response.json()


def weather_condition(code):
    conditions = {
        0: ("Clear Sky", "☀️"),
        1: ("Mainly Clear", "🌤️"),
        2: ("Partly Cloudy", "⛅"),
        3: ("Cloudy", "☁️"),
        45: ("Fog", "🌫️"),
        48: ("Fog", "🌫️"),
        51: ("Light Drizzle", "🌦️"),
        61: ("Rain", "🌧️"),
        63: ("Moderate Rain", "🌧️"),
        65: ("Heavy Rain", "🌧️"),
        71: ("Snow", "❄️"),
        80: ("Rain Showers", "🌦️"),
        95: ("Thunderstorm", "⛈️")
    }

    return conditions.get(code, ("Weather Condition", "🌡️"))


city = st.text_input(
    "Enter City Name",
    placeholder="Example: Mau, Lucknow, Delhi"
)

if st.button("🔍 Search Weather"):
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        try:
            with st.spinner("Fetching live weather data..."):
                place, data = get_weather(city.strip())

            if data is None:
                st.error("City not found. Please check the name.")
            else:
                st.session_state["weather_place"] = place
                st.session_state["weather_data"] = data

        except requests.RequestException as error:
            st.error(f"Weather service error: {error}")
        except Exception as error:
            st.error(f"Something went wrong: {error}")


if st.button("🔄 Refresh Weather"):
    if "weather_place" in st.session_state:
        try:
            with st.spinner("Updating weather..."):
                place, data = get_weather(
                    st.session_state["weather_place"]["name"]
                )
            st.session_state["weather_place"] = place
            st.session_state["weather_data"] = data
        except Exception as error:
            st.error(f"Refresh failed: {error}")
    else:
        st.info("Search a city first.")


if "weather_data" in st.session_state:

    place = st.session_state["weather_place"]
    data = st.session_state["weather_data"]

    current = data["current"]
    daily = data["daily"]

    condition, emoji = weather_condition(
        current["weather_code"]
    )

    st.divider()

    st.subheader(
        f"📍 {place['name']}, {place.get('country', '')}"
    )

    st.caption(
        "Weather observation time: "
        + current["time"]
    )

    st.title(
        f"{emoji} {current['temperature_2m']} °C"
    )

    st.write(f"**Condition:** {condition}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Humidity",
        f"{current['relative_humidity_2m']}%"
    )

    col2.metric(
        "Wind Speed",
        f"{current['wind_speed_10m']} km/h"
    )

    col3.metric(
        "Feels Like",
        f"{current['apparent_temperature']} °C"
    )

    st.divider()

    st.header("📅 5 Days Weather Forecast")

    df = pd.DataFrame({
        "Date": daily["time"],
        "Max Temperature": daily["temperature_2m_max"],
        "Min Temperature": daily["temperature_2m_min"]
    })

    st.dataframe(df, use_container_width=True)

    fig = px.line(
        df,
        x="Date",
        y=["Max Temperature", "Min Temperature"],
        markers=True,
        title="5 Days Temperature Analysis"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📊 Data Science Summary")

    st.write(
        "Average Maximum Temperature:",
        round(df["Max Temperature"].mean(), 2),
        "°C"
    )

    st.write(
        "Average Minimum Temperature:",
        round(df["Min Temperature"].mean(), 2),
        "°C"
    )

    st.write(
        "Highest Temperature:",
        df["Max Temperature"].max(),
        "°C"
    )

    st.write(
        "Lowest Temperature:",
        df["Min Temperature"].min(),
        "°C"
    )

    st.success("Weather data loaded successfully!")
else:
    st.info("Enter a city name and click Search Weather.")
