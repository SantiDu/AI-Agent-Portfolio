from datetime import date, timedelta
from geopy.geocoders import Nominatim
from astral import LocationInfo
from astral.sun import sun

def sun_time_today(city_name, rise_or_set):
    """Given a city name in the Netherlands, and either sunrise or sunset, calculate the event time."""
    geolocator = Nominatim(user_agent="sunset_calc")
    location = geolocator.geocode(f"{city_name}, Netherlands")

    if location:
        city = LocationInfo(city_name, "Netherlands", "Europe/Amsterdam",
                            location.latitude, location.longitude)
        s = sun(city.observer, date=date.today() - timedelta(0), tzinfo=city.timezone)
        return str(s[rise_or_set])
    else:
        return "City not found"

def time_diff(sunrise_hour_minute, sunset_hour_minute):
    sunrise_hour, sunrise_minute = [int(i) for i in sunrise_hour_minute.split(":")]
    sunset_hour, sunset_minute = [int(i) for i in sunset_hour_minute.split(":")]
    hour, minute = divmod(60 - sunrise_minute + sunset_minute, 60)
    hour = sunset_hour - (sunrise_hour + 1) + hour
    return f"{hour} hours {minute} minutes"