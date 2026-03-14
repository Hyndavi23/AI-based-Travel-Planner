import streamlit as st
import pandas as pd
import googlemaps
from dotenv import load_dotenv
import os
from utils.mistral_api import get_mistral_response
from utils.accessibility_api import get_accessibility_guide
from utils.maps_api import get_nearby_places, get_route
from utils.data_processing import process_user_preferences
from utils.ar_dashboard import generate_3d_map, generate_ar_content

# Load environment variables
load_dotenv()
gmaps = googlemaps.Client(key=os.getenv("GOOGLE_MAPS_API_KEY"))

# Set page config
st.set_page_config(page_title="Smart Tourist Guide", layout="wide")

# Title and description
st.title("🌍 Smart Tourist Guide")
st.write("Personalized travel itineraries for everyone!")

# Sidebar for user input
with st.sidebar:
    st.header("Your Preferences")
    location = st.text_input("Destination City", "Paris")
    interests = st.multiselect(
        "Interests",
        ["History", "Food", "Adventure", "Shopping", "Nature", "Art"],
        default=["History", "Food"]
    )
    budget = st.select_slider("Budget (per day)", ["$", "$$", "$$$"], "$$")
    days = st.slider("Number of Days", 1, 7, 4)

    # Accessibility options
    st.header("Accessibility Needs")
    disability_type = st.selectbox(
        "Select Disability Type (if any)",
        [
            "None",
            "Wheelchair User",
            "Visual Impairment",
            "Hearing Impairment",
            "Mobility Impairment",
            "Cognitive Disability",
            "Other"
        ]
    )
    submit = st.button("Generate Itinerary")

# Main content
if submit:
    st.subheader(f"Your Itinerary for {location} ({days} days)")
    preferences = process_user_preferences(location, interests, budget, days)

    # Get LLM recommendations
    with st.spinner("Generating recommendations..."):
        llm_response = get_mistral_response(preferences)
        st.markdown(llm_response)

    # Get nearby places and route
    with st.spinner("Fetching local attractions..."):
        places = get_nearby_places(location, interests)
        route = get_route(places)

    # Display results
    st.subheader("Recommended Attractions")
    for place in places:
        st.write(f"- {place.get('name', 'Unknown')} ({place.get('rating', 'N/A')}⭐)")

    # Display route on map
    if route:
        st.subheader("Suggested Route")
        route_data = []
        for leg in route[0]['legs']:
            for step in leg['steps']:
                start_loc = step['start_location']
                route_data.append({'lat': start_loc['lat'], 'lon': start_loc['lng']})

        route_df = pd.DataFrame(route_data)
        st.map(route_df)

    # Accessibility guide
    if disability_type != "None":
        st.subheader(f"Accessibility Guide for {disability_type}")
        with st.spinner("Generating accessibility guide..."):
            accessibility_guide = get_accessibility_guide(location, disability_type, preferences, days)
            st.markdown(accessibility_guide)

    # Get latitude and longitude for the destination city
    try:
        geocode_result = gmaps.geocode(location)
        if geocode_result:
            lat = geocode_result[0]['geometry']['location']['lat']
            lng = geocode_result[0]['geometry']['location']['lng']
        else:
            lat, lng = 48.8566, 2.3522  # Default to Paris if geocoding fails
    except Exception as e:
        st.error(f"Error fetching coordinates for {location}: {e}")
        lat, lng = 48.8566, 2.3522  # Default to Paris if there's an error

    # Define heritage sites for the selected location
    if location.lower() == "paris":
        heritage_sites = [
            {"lat": 48.8606, "lon": 2.3376, "name": "Louvre Museum", "description": "One of the world's largest museums."},
            {"lat": 48.8584, "lon": 2.2945, "name": "Eiffel Tower", "description": "Iconic symbol of Paris."},
            {"lat": 48.8530, "lon": 2.3499, "name": "Notre-Dame Cathedral", "description": "Historic Catholic cathedral."},
        ]
    else:
        heritage_sites = [
            {"lat": lat, "lon": lng, "name": f"Popular Site in {location}", "description": f"A must-visit site in {location}."},
        ]

    st.subheader("3D Map of Heritage Sites")
    generate_3d_map(lat, lng, heritage_sites)

    st.subheader("Immersive AR Experience")
    if heritage_sites:
        selected_site = st.selectbox("Select a Heritage Site for AR Experience", [site["name"] for site in heritage_sites])
        if selected_site:
            st.write("Instructions:")
            st.write("1. Download and print a Hiro marker from [AR.js markers](https://jeromeetienne.github.io/AR.js/data/images/HIRO.jpg).")
            st.write("2. Allow camera access when prompted.")
            st.write("3. Point the camera at the Hiro marker to see the 3D content.")
            generate_ar_content(selected_site)
