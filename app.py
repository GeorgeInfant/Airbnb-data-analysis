
import streamlit as st
import pandas as pd
import plotly.express as px
import mysql.connector
from streamlit_option_menu import option_menu

# Page Setup
st.set_page_config(page_title="Airbnb Analysis", page_icon="🏠", layout="wide")

st.image("https://upload.wikimedia.org/wikipedia/commons/6/69/Airbnb_Logo_Belo.svg", width=180)
st.title(":red[Airbnb Data Analysis Dashboard]")

# Navigation
page = option_menu(
    "Airbnb Data Visualization",
    ["Home", "View Details", "Overview", "Explore Insights"],
    icons=["house", "check", "graph-up-arrow", "bar-chart"],
    orientation="horizontal"
)

# Images
home_img = "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4"
price_img = "https://images.unsplash.com/photo-1560518883-ce09059eeffa"
stay_img = "https://images.unsplash.com/photo-1445019980597-93fa8acb246c"

# Load CSV
@st.cache_data
def load_data():
    return pd.read_csv("Airbnb_data.csv")

# Common Filters
def filters(df):
    country = st.sidebar.multiselect("Country", df.Country.dropna().unique())
    prop = st.sidebar.multiselect("Property Type", df.Property_type.dropna().unique())
    room = st.sidebar.multiselect("Room Type", df.Room_type.dropna().unique())

    price = st.slider("Price Range", float(df.Price.min()), float(df.Price.max()),
                      (float(df.Price.min()), float(df.Price.max())))

    if country:
        df = df[df.Country.isin(country)]
    if prop:
        df = df[df.Property_type.isin(prop)]
    if room:
        df = df[df.Room_type.isin(room)]

    return df[df.Price.between(*price)]


# HOME PAGE
if page == "Home":

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("""
        ### Domain: Travel & Tourism
        ### Technologies: Python, MySQL, Pandas, Plotly, Streamlit, Power BI

        ### Project Overview
        - Cleaned and processed Airbnb listing data.
        - Analyzed pricing and availability.
        - Explored geographical and property trends.
        - Created interactive dashboards for business insights.
        """)

    with col2:
        st.image(home_img, use_container_width=True)

    st.divider()
    st.subheader("Discover Airbnb Insights")

    a, b, c = st.columns(3)

    with a:
        st.image(price_img, caption="Pricing Analysis")
    with b:
        st.image(stay_img, caption="Accommodation")
    with c:
        st.image(home_img, caption="Location Trends")

    st.divider()
    st.subheader("Power BI Dashboard")
    st.info("Explore property listings, prices, room types, hosts, reviews and geographical trends.")
    st.write("Add your Power BI dashboard screenshot or published report link here.")

    st.divider()

st.subheader("Let's Connect")
st.write("Thank you for exploring my Airbnb Data Analysis project. Feel free to connect with me on LinkedIn.")

st.link_button(
    "Connect on LinkedIn",
    "https://www.linkedin.com/in/george-infant-7b7766214"
)

st.caption("Airbnb Data Analysis | Python | Pandas | Plotly | Streamlit")
st.divider()

st.subheader("Let's Connect")
st.write("Thank you for exploring my Airbnb Data Analysis project. Feel free to connect with me on LinkedIn.")

st.link_button(
    "Connect on LinkedIn",
    "https://www.linkedin.com/in/george-infant-7b7766214"
)

# VIEW DETAILS PAGE
elif page == "View Details":

    st.subheader("Explore Accommodation by Country")

    try:
        db = mysql.connector.connect(
            host="localhost", user="root",
            password="", database="airbnb_data"
        )

        cursor = db.cursor()
        cursor.execute("SELECT DISTINCT country FROM Airbnb_data")
        countries = [x[0] for x in cursor.fetchall()]

        country = st.selectbox("Select Country", countries)

        detailed = st.checkbox("Filter by Property and Room Type")

        if detailed:
            cursor.execute("SELECT DISTINCT property_type FROM Airbnb_data WHERE country=%s", (country,))
            props = [x[0] for x in cursor.fetchall()]
            prop = st.selectbox("Property Type", props)

            cursor.execute(
                "SELECT DISTINCT room_type FROM Airbnb_data WHERE country=%s AND property_type=%s",
                (country, prop)
            )
            rooms = [x[0] for x in cursor.fetchall()]
            room = st.selectbox("Room Type", rooms)

            cursor.execute(
                """SELECT name, price, longitude, latitude
                FROM Airbnb_data
                WHERE country=%s AND property_type=%s AND room_type=%s""",
                (country, prop, room)
            )
        else:
            cursor.execute(
                "SELECT name, price, longitude, latitude FROM Airbnb_data WHERE country=%s",
                (country,)
            )

        data = cursor.fetchall()
        df = pd.DataFrame(data, columns=["Name", "Price", "Longitude", "Latitude"])

        if not df.empty:
            fig = px.scatter_mapbox(
                df, lat="Latitude", lon="Longitude",
                hover_name="Name", hover_data=["Price"], zoom=4
            )
            fig.update_layout(mapbox_style="open-street-map")
            st.plotly_chart(fig, use_container_width=True)

        cursor.close()
        db.close()

    except mysql.connector.Error as e:
        st.error(f"MySQL Error: {e}")


# OVERVIEW PAGE
elif page == "Overview":

    df = load_data()

    if st.button("View Raw Data"):
        st.dataframe(df)

    df = filters(df)

    col1, col2 = st.columns(2)

    with col1:
        data = df.Property_type.value_counts().head(10).reset_index()
        data.columns = ["Property", "Listings"]
        st.plotly_chart(px.bar(data, x="Listings", y="Property",
                               orientation="h", title="Top 10 Property Types"),
                        use_container_width=True)

        data = df.Host_name.value_counts().head(10).reset_index()
        data.columns = ["Host", "Listings"]
        st.plotly_chart(px.bar(data, x="Listings", y="Host",
                               orientation="h", title="Top 10 Hosts"),
                        use_container_width=True)

    with col2:
        data = df.Room_type.value_counts().reset_index()
        data.columns = ["Room Type", "Listings"]
        st.plotly_chart(px.pie(data, names="Room Type", values="Listings",
                               title="Listings by Room Type"),
                        use_container_width=True)

        data = df.groupby("Room_type").Price.mean().reset_index()
        st.plotly_chart(px.bar(data, x="Room_type", y="Price",
                               title="Average Price by Room Type"),
                        use_container_width=True)

    data = df.groupby("Property_type").agg(
        Average_Price=("Price", "mean"),
        Listings=("Name", "count")
    ).reset_index()

    st.plotly_chart(px.bar(data, x="Property_type",
                           y=["Listings", "Average_Price"],
                           barmode="group", title="Property Analysis"),
                    use_container_width=True)

    data = df.groupby(["Property_type", "Room_type"]).Availability_365.mean().reset_index()
    st.plotly_chart(px.bar(data, x="Availability_365", y="Property_type",
                           color="Room_type", orientation="h",
                           title="Average Availability"),
                    use_container_width=True)

    data = df.groupby("Country").Name.count().reset_index(name="Listings")
    st.plotly_chart(px.choropleth(data, locations="Country",
                                  locationmode="country names",
                                  color="Listings", title="Listings by Country"),
                    use_container_width=True)


# EXPLORE INSIGHTS PAGE
elif page == "Explore Insights":

    st.subheader("Explore Airbnb Insights")

    df = filters(load_data())
    col1, col2 = st.columns(2)

    with col1:
        data = df.groupby("Room_type").Price.mean().reset_index()
        st.plotly_chart(px.bar(data, x="Room_type", y="Price",
                               title="Average Price by Room Type"),
                        use_container_width=True)

        data = df.groupby("Country").Price.mean().reset_index()
        st.plotly_chart(px.scatter_geo(data, locations="Country",
                                       locationmode="country names",
                                       size="Price", color="Price",
                                       title="Average Price by Country"),
                        use_container_width=True)

    with col2:
        st.plotly_chart(px.box(df, x="Room_type", y="Availability_365",
                               color="Room_type",
                               title="Availability by Room Type"),
                        use_container_width=True)

        data = df.groupby("Country").Availability_365.mean().reset_index()
        st.plotly_chart(px.scatter_geo(data, locations="Country",
                                       locationmode="country names",
                                       size="Availability_365",
                                       color="Availability_365",
                                       title="Average Availability by Country"),
                        use_container_width=True)
