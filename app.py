import streamlit as st 
import pandas as pd 
# import matplotlib.pyplot as plt
import altair as alt 
import os
import re


def load_data():
    # using pandas to load the dataset
    df =pd.read_csv("incidents.csv")

    # add new columns
    incident_list = []
    location_list = []

    for value in df['Title'].astype(str):
        # list comprehension
        parts =[p.strip() for p in re.split(r'[,\.\-]\s*', value) if p.strip()]

        if len(parts) > 1:
            incident_list.append(parts[0])
            location_list.append(parts[-1])
        else:
            incident_list.append(parts[0])
            location_list.append(None)

    # assign newcolumns to Dataframe
    df["Incident"] = incident_list
    df["Location"] = location_list
    df['Year'] = df['End date'].str.split("_",n=1,expand=True)[0]

    return df

def main():
    df = load_data()

    st.title("Nigeria Incidents App 2025")

    # Display data
    st.write(df.head(5))

    # filters
    # create filters
    filters = {   
        "Incident" : df["Incident"].unique(),
        "Location" : df["Location"].unique(),
        "Year" : df["Year"].unique()
    }

    # user selection
    selected_filters = {}

    # generate multi-select widgets dynamically
    for key, options in filters.items():
             selected_filters[key]=st.sidebar.multiselect(key,options)

    # parse the filtered content into the dataframe
    df = df.copy()

    # apply filtered selection to the data

    for key, selected_values in selected_filters.items():
        if selected_values:
            df =df[key].isin(selected_values)

    
    # metrics
    st.subheader("summary section")

    # calculation
    no_of_incidents = df.shape[0]
    no_of_death = df["Number of deaths"] .sum()

    # columns
    col1, col2 = st.columns(2)
    with col1:
        st.metric("No of Incident" , no_of_incidents)

    with col2:
        st.metric("No of Deaths", no_of_death)

    st.subheader("Incidents value counts")
    temp1 = df.Incident.value_counts().reset_index()
    #st.write(temp1)
    st.dataframe(temp1)

    # altair plotting library
    #  bar chart
    #  bar chart for top 10
    temp1 = df["Incident"].value_counts().reset_index()
    temp1.columns = ["Incident", "count"]
    st.dataframe(temp1)

    # Top 10 incidents
    top_incidents = temp1.nlargest(10, 'count')

    chart1 = alt.Chart(top_incidents).mark_bar().encode(
        x=alt.X('count:Q', title="Incident Count"),
        y=alt.Y('Incident:N', sort='-x'),
    ).properties(height=300)

    # disply the chart
    st.altair_chart(chart1)

    st.subheader("Death Value Count")

    # chart on deaths
    temp2 = df.groupby('Location')['Number of deaths']\
    .sum().reset_index()

    temp2 =(temp2.nlargest(10,'Number of deaths')
    .sort_values(by='Number of deaths', ascending=True))


    # st.dataframe(temp2)


    chart2 = alt.Chart(temp2).mark_bar().encode(
        x=alt.X('Number of deaths:Q', title="Deaths"),
        y=alt.Y('Location:N', sort='-x'),
        color=alt.Color("Location:N", legend=None)
    ).properties(height=600)

    st.altair_chart(chart2)


    # View filtered data
    st.subheader("Selected Data Preview")
    st.dataframe(df[["Location", "Incident", "Number of deaths"]])


if __name__ == "__main__":
    main()



