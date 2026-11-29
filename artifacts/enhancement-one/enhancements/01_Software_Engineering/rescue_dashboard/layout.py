from dash import dcc, html, dash_table
from .domain import FIELDS


def build_layout(demo):
    return html.Main(
        [
            html.H1("Joshua Kelly | Animal Rescue Dashboard"),
            html.P("Grazioso Salvare rescue candidate selection and comparison"),
            html.P(
                (
                    "DEMO MODE: synthetic test animals, not live shelter records."
                    if demo
                    else "MongoDB mode: configured shelter collection."
                ),
                id="data-mode",
            ),
            dcc.Store(id="shortlist", storage_type="session", data=[]),
            dcc.RadioItems(
                id="rescue",
                value="all",
                options=[
                    {"label": label, "value": key}
                    for key, label in [
                        ("all", "All"),
                        ("water", "Water Rescue"),
                        ("mountain", "Mountain or Wilderness Rescue"),
                        ("disaster", "Disaster or Individual Tracking"),
                        ("reset", "Reset"),
                    ]
                ],
                inline=True,
            ),
            html.Button("Reload data", id="reload", n_clicks=0),
            html.P(id="data-status", role="status"),
            dash_table.DataTable(
                id="animals",
                data=[],
                columns=[
                    {
                        "name": label,
                        "id": key,
                        "selectable": True,
                        "type": (
                            "numeric"
                            if key
                            in (
                                "age_upon_outcome_in_weeks",
                                "location_lat",
                                "location_long",
                            )
                            else "text"
                        ),
                    }
                    for key, label in FIELDS.items()
                ],
                row_selectable="single",
                column_selectable="multi",
                selected_rows=[],
                selected_row_ids=[],
                selected_columns=[],
                page_size=10,
                page_current=0,
                sort_action="native",
                filter_action="native",
                sort_by=[],
                filter_query="",
                style_table={"overflowX": "auto"},
                style_cell={
                    "textAlign": "left",
                    "minWidth": "110px",
                    "maxWidth": "220px",
                    "whiteSpace": "normal",
                },
            ),
            html.Button("Add to comparison", id="add", n_clicks=0),
            html.H2("Comparison shortlist"),
            html.P(
                "Animals remain in your shortlist when filters change. Up to 20 animals per browser session."
            ),
            html.Div(id="comparison", style={"overflowX": "auto"}),
            dcc.Dropdown(
                id="remove-id",
                options=[],
                placeholder="Choose an animal to remove",
                style={"maxWidth": "550px"},
            ),
            html.Button("Remove selected animal", id="remove", n_clicks=0),
            html.Button("Clear shortlist", id="clear", n_clicks=0),
            html.P(id="shortlist-status", role="status"),
            dcc.Graph(id="breed-chart"),
            html.H2("Selected animal location"),
            html.Div(id="animal-map"),
        ],
        style={"fontFamily": "Arial, sans-serif", "margin": "24px"},
    )
