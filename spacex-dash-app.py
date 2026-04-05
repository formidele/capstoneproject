# Import required libraries
import pandas as pd
import dash
from dash import html
from dash import dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the airline data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df['Payload Mass (kg)'].max()
min_payload = spacex_df['Payload Mass (kg)'].min()

# Create a dash application
app = dash.Dash(__name__)

# Create an app layout
app.layout = html.Div(children=[html.H1('SpaceX Launch Records Dashboard',
                                        style={'textAlign': 'center', 'color': '#503D36',
                                               'font-size': 40}),
                                # TASK 1: Add a dropdown list to enable Launch Site selection
                                # The default select value is for ALL sites
                                dcc.Dropdown(id='site-dropdown',  options=[
                                    {'label': 'All Sites', 'value': 'ALL'},
                                    {'label': 'CCAFS LC-40', 'value': 'CCAFS LC-40'}, 
                                    {'label': 'VAFB SLC-4E', 'value': 'VAFB SLC-4E'},
                                    {'label': 'CCAFS SLC-40', 'value': 'CCAFS SLC-40'},
                                    {'label': 'KSC LC-39A', 'value': 'KSC LC-39A'}],
                                    value = 'ALL', searchable = True),
                                html.Br(),

                                # TASK 2: Add a pie chart to show the total successful launches count for all sites
                                # If a specific launch site was selected, show the Success vs. Failed counts for the site
                                html.Div(dcc.Graph(id='success-pie-chart')),
                                html.Br(),

                                html.P("Payload range (Kg):"),
                                # TASK 3: Add a slider to select payload range
                                dcc.RangeSlider(id='payload-slider', min = 0, max = 10000, step = 1000, value = [min_payload, max_payload]),

                                # TASK 4: Add a scatter chart to show the correlation between payload and launch success
                                html.Div(dcc.Graph(id='success-payload-scatter-chart')),
                                ])

# TASK 2:
# Add a callback function for `site-dropdown` as input, `success-pie-chart` as output
# Function decorator to specify function input and output
@app.callback(
    [Output('success-pie-chart', 'figure'),
     Output('success-payload-scatter-chart', 'figure')],
    [Input('site-dropdown', 'value'),
     Input('payload-slider', 'value')]
)
def update_dashboard(entered_site, given_range):
    low, high = given_range
    filtered_df = spacex_df[
    (spacex_df['Payload Mass (kg)'] >= low) & 
    (spacex_df['Payload Mass (kg)'] <= high)
    ]
    if entered_site == 'ALL':
        est_data = spacex_df.groupby('Launch Site')['class'].sum().reset_index()
        fig = px.pie(est_data, values='class', 
        names='Launch Site', 
        title='Share of successfull launches')
        scatter_fig = px.scatter(filtered_df, x='Payload Mass (kg)', y='class',
            color='Booster Version Category',
            title='Payload vs Success for All Sites')
    else:
        # return the outcomes piechart for a selected site
        site_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        pie_data = site_df['class'].value_counts().reset_index()
        pie_data.columns = ['class', 'count']
        fig = px.pie(pie_data, values='count', names='class',
                     title=f'Success vs Failure for {entered_site}')
        site_df_scatter = filtered_df[filtered_df['Launch Site'] == entered_site]
        scatter_fig = px.scatter(site_df_scatter, x = 'Payload Mass (kg)', y = 'class', color = 'Booster Version Category', title = 'The success of the launches dependent on the payload mass')
    return fig, scatter_fig    

# TASK 4:
# Add a callback function for `site-dropdown` and `payload-slider` as inputs, `success-payload-scatter-chart` as output


# Run the app
if __name__ == '__main__':
    app.run()
