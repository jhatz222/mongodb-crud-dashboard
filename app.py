"""Animal shelter dashboard: CSV demo or MongoDB read-only view."""

import os
from collections import Counter

from dash import Dash, Input, Output, dash_table, dcc, html
import plotly.graph_objects as go

from crud import AnimalShelter
from dashboard_data import COLUMNS, filter_animals, load_sample_data, normalize_records, selected_location


def load_records():
    if os.environ.get("MONGODB_URI"):
        shelter = AnimalShelter(
            db=os.environ.get("MONGODB_DATABASE", "animal_shelter"),
            collection=os.environ.get("MONGODB_COLLECTION", "outcomes"),
        )
        try:
            return normalize_records(shelter.read({})), "MongoDB"
        finally:
            shelter.close()
    return normalize_records(load_sample_data()), "Synthetic sample data"


def create_app():
    records, source = load_records()
    app = Dash(__name__, title="Animal Shelter Dashboard")
    app.layout = html.Main([
        html.Header([
            html.P("Animal shelter | Portfolio demo", className="eyebrow"),
            html.H1("Shelter outcomes dashboard"),
            html.P(f"Data source: {source}", className="source"),
        ]),
        html.Section([
            html.Label("Animal type", htmlFor="filter-type"),
            dcc.RadioItems(
                id="filter-type", options=["All", "Dog", "Cat"], value="All",
                inline=True, className="filters",
            ),
            html.P(id="record-count", className="count"),
            dash_table.DataTable(
                id="datatable-id",
                columns=[{"name": field.replace("_", " ").title(), "id": field}
                         for field in COLUMNS],
                data=records, filter_action="native", sort_action="native",
                row_selectable="single", selected_rows=[], page_size=10,
                editable=False,
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "padding": "10px",
                            "fontFamily": "system-ui", "minWidth": "100px"},
                style_header={"backgroundColor": "#e5edef", "fontWeight": "600"},
                style_data_conditional=[{"if": {"row_index": "odd"},
                                         "backgroundColor": "#f4f7f8"}],
            ),
        ], className="panel"),
        html.Div([
            html.Section([html.H2("Breed distribution"), dcc.Graph(id="graph-id")],
                         className="panel"),
            html.Section([html.H2("Selected location"), html.Div(id="map-id")],
                         className="panel"),
        ], className="charts"),
    ])

    @app.callback(
        Output("datatable-id", "data"), Output("datatable-id", "selected_rows"),
        Input("filter-type", "value"),
    )
    def update_dashboard(filter_type):
        return filter_animals(records, filter_type), []

    @app.callback(
        Output("record-count", "children"), Output("graph-id", "figure"),
        Input("datatable-id", "derived_virtual_data"), Input("datatable-id", "data"),
    )
    def update_graphs(view_data, table_data):
        rows = table_data if view_data is None else view_data
        counts = Counter(row.get("breed") or "Unknown" for row in rows)
        figure = go.Figure(go.Pie(labels=list(counts), values=list(counts), hole=0.4))
        figure.update_layout(margin=dict(l=15, r=15, t=20, b=20),
                             template="plotly_white", legend=dict(orientation="h"))
        if not counts:
            figure.add_annotation(text="No records match the filters", showarrow=False)
        return f"{len(rows)} records", figure

    @app.callback(
        Output("map-id", "children"),
        Input("datatable-id", "derived_virtual_data"),
        Input("datatable-id", "derived_virtual_selected_rows"),
        Input("datatable-id", "data"),
    )
    def update_map(view_data, selected_rows, table_data):
        rows = table_data if view_data is None else view_data
        location = selected_location(rows, selected_rows)
        if location is None:
            return html.P("No valid location to display.")
        lat, lon = location
        figure = go.Figure(go.Scattermap(lat=[lat], lon=[lon], mode="markers",
                                         marker={"size": 15, "color": "#167d84"}))
        figure.update_layout(map={"style": "open-street-map",
                                  "center": {"lat": lat, "lon": lon}, "zoom": 11},
                             margin=dict(l=0, r=0, t=0, b=0), height=310)
        return [html.P(f"Latitude {lat:.4f} · Longitude {lon:.4f}"),
                dcc.Graph(figure=figure)]

    return app


if __name__ == "__main__":
    create_app().run(debug=False, host="127.0.0.1", port=8050)
