import pydeck as pdk
import pandas as pd
import streamlit.components.v1 as components

def generate_3d_map(latitude, longitude, heritage_sites):
    """
    Generate a 3D map with heritage sites marked.
    """
    df = pd.DataFrame(heritage_sites, columns=["lat", "lon", "name", "description"])

    st = pdk.Deck(
        map_style=None,
        initial_view_state=pdk.ViewState(
            latitude=latitude,
            longitude=longitude,
            zoom=12,
            pitch=50,
        ),
        layers=[
            pdk.Layer(
                "ScatterplotLayer",
                data=df,
                get_position="[lon, lat]",
                get_radius=200,
                get_fill_color=[255, 0, 0],
                pickable=True,
            ),
            pdk.Layer(
                "TextLayer",
                data=df,
                get_position="[lon, lat]",
                get_text="name",
                get_size=16,
                get_color=[0, 0, 0],
            )
        ],
        tooltip={"text": "{name}\n{description}"}
    )
    components.pydeck_chart(st)

def generate_ar_content(site_name):
    """
    Generate and display AR content for a specific heritage site.
    """
    ar_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <script src="https://aframe.io/releases/1.2.0/aframe.min.js"></script>
        <script src="https://jeromeetienne.github.io/AR.js/aframe/build/aframe-ar.js"></script>
    </head>
    <body style='margin: 0; overflow: hidden;'>
        <a-scene embedded arjs>
            <a-marker preset="hiro">
                <a-box position="0 0.5 0" material="color: red;"></a-box>
            </a-marker>
            <a-entity camera></a-entity>
        </a-scene>
        <div style="position: absolute; bottom: 10px; width: 100%; text-align: center; color: white; background-color: rgba(0,0,0,0.5); padding: 10px;">
            <h2>{site_name}</h2>
            <p>Point your camera at a Hiro marker to see the 3D reconstruction of {site_name}.</p>
        </div>
    </body>
    </html>
    """
    components.html(ar_html, height=500)

